"""
Authentication and JWT token management views
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle, ScopedRateThrottle
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.conf import settings
from django.views.decorators.cache import cache_page
from django_ratelimit.decorators import ratelimit
from axes.decorators import axes_dispatch
import jwt
import datetime
import pyotp
import qrcode
import io
import base64

from .models import User, MFADevice
from .serializers import UserSerializer


class LoginRateThrottle(ScopedRateThrottle):
    scope = 'login'


class SignallingTokenThrottle(ScopedRateThrottle):
    scope = 'signalling_token'


@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([LoginRateThrottle])  # Added throttling
@axes_dispatch  # Added axes protection
@ratelimit(key='ip', rate='5/m', method='POST', block=True)  # Added rate limiting
def login(request):
    """
    Standard login endpoint with optional MFA
    Protected against brute-force attacks with:
    - DRF throttling (5 requests/minute per scope)
    - Django-axes (5 failures = 30min lockout)
    - Django-ratelimit (5 requests/minute per IP)
    """
    username = request.data.get('username')
    password = request.data.get('password')
    mfa_code = request.data.get('mfa_code')

    if not username or not password:
        return Response(
            {'error': 'Username and password required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    user = authenticate(username=username, password=password)

    if not user:
        return Response(
            {'error': 'Invalid credentials'},
            status=status.HTTP_401_UNAUTHORIZED
        )

    # Check if MFA is enabled
    try:
        mfa_device = MFADevice.objects.get(user=user, is_active=True)
        
        if not mfa_code:
            return Response(
                {'error': 'MFA code required', 'mfa_required': True},
                status=status.HTTP_403_FORBIDDEN
            )

        totp = pyotp.TOTP(mfa_device.secret)
        if not totp.verify(mfa_code, valid_window=1):
            return Response(
                {'error': 'Invalid MFA code'},
                status=status.HTTP_401_UNAUTHORIZED
            )
    except MFADevice.DoesNotExist:
        pass

    # Generate tokens
    refresh = RefreshToken.for_user(user)

    return Response({
        'access': str(refresh.access_token),
        'refresh': str(refresh),
        'user': UserSerializer(user).data
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@throttle_classes([SignallingTokenThrottle])  # Added throttling
@ratelimit(key='user', rate='30/m', method='POST', block=True)  # Added rate limiting
def issue_signalling_token(request):
    """
    Issue ephemeral JWT token for signalling server connection
    Tokens are short-lived (5-15 minutes) and used only for WebSocket auth
    Rate limited to prevent token abuse
    """
    user = request.user
    agent_id = request.data.get('agent_id')
    role = request.data.get('role', 'viewer')

    # Validate role
    if role not in ['viewer', 'agent', 'support']:
        return Response(
            {'error': 'Invalid role'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Build JWT payload
    now = datetime.datetime.utcnow()
    payload = {
        'sub': str(user.id),
        'user_id': str(user.id),
        'username': user.username,
        'role': role,
        'iat': now,
        'exp': now + settings.SIGNALLING_TOKEN_LIFETIME,
        'iss': 'remote-desktop-backend',
        'aud': 'signalling-server'
    }

    # Add agent-specific claims
    if agent_id:
        payload['agent_id'] = agent_id
        payload['role'] = 'agent'

    # Add user permissions/groups
    if user.is_staff:
        payload['is_staff'] = True
    
    payload['permissions'] = list(user.get_all_permissions())

    # Sign token
    algorithm = settings.SIGNALLING_JWT_ALGORITHM
    
    if algorithm == 'RS256' and settings.SIGNALLING_JWT_PRIVATE_KEY:
        # Use RS256 with private key (production)
        signing_key = settings.SIGNALLING_JWT_PRIVATE_KEY.replace('\\n', '\n')
        token = jwt.encode(payload, signing_key, algorithm='RS256')
    else:
        # Use HS256 with secret (development)
        token = jwt.encode(payload, settings.SIGNALLING_JWT_SECRET, algorithm='HS256')

    return Response({
        'token': token,
        'expires_in': int(settings.SIGNALLING_TOKEN_LIFETIME.total_seconds()),
        'token_type': 'Bearer',
        'role': role
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@throttle_classes([SignallingTokenThrottle])  # Added throttling
@ratelimit(key='user', rate='20/m', method='POST', block=True)  # Added rate limiting
def issue_agent_token(request):
    """
    Issue token specifically for agent registration
    Includes agent metadata in claims
    Rate limited to prevent abuse
    """
    user = request.user
    
    # Validate user has permission to register agents
    if not user.has_perm('agents.add_agent'):
        return Response(
            {'error': 'Permission denied'},
            status=status.HTTP_403_FORBIDDEN
        )

    agent_id = request.data.get('agent_id')
    hostname = request.data.get('hostname')
    os_info = request.data.get('os')
    version = request.data.get('version', '1.0.0')

    if not agent_id:
        return Response(
            {'error': 'agent_id required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    now = datetime.datetime.utcnow()
    payload = {
        'sub': agent_id,
        'agent_id': agent_id,
        'user_id': str(user.id),
        'role': 'agent',
        'hostname': hostname,
        'os': os_info,
        'version': version,
        'iat': now,
        'exp': now + settings.SIGNALLING_TOKEN_LIFETIME,
        'iss': 'remote-desktop-backend',
        'aud': 'signalling-server'
    }

    # Sign token
    algorithm = settings.SIGNALLING_JWT_ALGORITHM
    
    if algorithm == 'RS256' and settings.SIGNALLING_JWT_PRIVATE_KEY:
        # Use RS256 with private key (production)
        signing_key = settings.SIGNALLING_JWT_PRIVATE_KEY.replace('\\n', '\n')
        token = jwt.encode(payload, signing_key, algorithm='RS256')
    else:
        token = jwt.encode(payload, settings.SIGNALLING_JWT_SECRET, algorithm='HS256')

    return Response({
        'token': token,
        'agent_id': agent_id,
        'expires_in': int(settings.SIGNALLING_TOKEN_LIFETIME.total_seconds()),
        'token_type': 'Bearer'
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def setup_mfa(request):
    """
    Setup MFA for user account
    """
    user = request.user

    # Check if MFA already exists
    try:
        mfa_device = MFADevice.objects.get(user=user)
        if mfa_device.is_active:
            return Response(
                {'error': 'MFA already enabled'},
                status=status.HTTP_400_BAD_REQUEST
            )
    except MFADevice.DoesNotExist:
        # Generate new secret
        secret = pyotp.random_base32()
        mfa_device = MFADevice.objects.create(
            user=user,
            secret=secret,
            is_active=False
        )

    # Generate QR code
    totp = pyotp.TOTP(mfa_device.secret)
    provisioning_uri = totp.provisioning_uri(
        name=user.username,
        issuer_name='Remote Desktop Support'
    )

    # Create QR code image
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(provisioning_uri)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    qr_code_base64 = base64.b64encode(buffer.getvalue()).decode()

    return Response({
        'secret': mfa_device.secret,
        'qr_code': f'data:image/png;base64,{qr_code_base64}',
        'provisioning_uri': provisioning_uri
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_mfa(request):
    """
    Verify and activate MFA
    """
    user = request.user
    code = request.data.get('code')

    if not code:
        return Response(
            {'error': 'MFA code required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        mfa_device = MFADevice.objects.get(user=user)
    except MFADevice.DoesNotExist:
        return Response(
            {'error': 'MFA not setup'},
            status=status.HTTP_400_BAD_REQUEST
        )

    totp = pyotp.TOTP(mfa_device.secret)
    
    if totp.verify(code, valid_window=1):
        mfa_device.is_active = True
        mfa_device.save()
        
        return Response({
            'success': True,
            'message': 'MFA enabled successfully'
        })
    else:
        return Response(
            {'error': 'Invalid MFA code'},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile(request):
    """
    Get current user profile
    """
    user = request.user
    
    has_mfa = MFADevice.objects.filter(user=user, is_active=True).exists()
    
    return Response({
        'user': UserSerializer(user).data,
        'mfa_enabled': has_mfa,
        'permissions': list(user.get_all_permissions())
    })


@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def ratelimit_error(request, exception=None):
    """
    Custom view for rate limit errors
    """
    return Response({
        'error': 'Rate limit exceeded',
        'detail': 'Too many requests. Please try again later.',
        'retry_after': 60  # seconds
    }, status=status.HTTP_429_TOO_MANY_REQUESTS)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@throttle_classes([SignallingTokenThrottle])
@ratelimit(key='user', rate='30/m', method='POST', block=True)
def get_turn_credentials(request):
    """
    Generate dynamic TURN/STUN credentials using HMAC-based algorithm
    Credentials are short-lived (TTL: 1 hour) for security
    
    Algorithm based on RFC 5389 and coturn REST API specification:
    username = timestamp:username
    password = base64(hmac_sha1(secret, username))
    """
    import hmac
    import hashlib
    import base64
    import time
    
    user = request.user
    
    # Get TURN configuration from settings
    turn_secret = settings.TURN_STATIC_SECRET
    turn_ttl = int(settings.TURN_CREDENTIAL_TTL)  # seconds
    turn_servers = settings.TURN_SERVERS
    
    if not turn_secret:
        return Response(
            {'error': 'TURN server not configured'},
            status=status.HTTP_503_SERVICE_UNAVAILABLE
        )
    
    # Generate timestamp-based username
    timestamp = int(time.time()) + turn_ttl
    username = f"{timestamp}:{user.username}"
    
    # Generate HMAC-SHA1 password
    hmac_obj = hmac.new(
        turn_secret.encode('utf-8'),
        username.encode('utf-8'),
        hashlib.sha1
    )
    password = base64.b64encode(hmac_obj.digest()).decode('utf-8')
    
    # Build ICE servers configuration
    ice_servers = [
        {
            'urls': 'stun:stun.l.google.com:19302'
        }
    ]
    
    # Add TURN servers
    for server in turn_servers:
        ice_servers.append({
            'urls': [
                f"turn:{server['host']}:{server.get('port', 3478)}?transport=udp",
                f"turn:{server['host']}:{server.get('port', 3478)}?transport=tcp",
                f"turns:{server['host']}:{server.get('tls_port', 5349)}?transport=tcp"
            ],
            'username': username,
            'credential': password,
            'credentialType': 'password'
        })
    
    logger.info(f"Generated TURN credentials for user {user.username}", extra={
        'user_id': user.id,
        'username': user.username,
        'ttl': turn_ttl,
        'expires_at': timestamp
    })
    
    return Response({
        'iceServers': ice_servers,
        'ttl': turn_ttl,
        'expires_at': timestamp,
        'username': username
    })
