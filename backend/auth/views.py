"""
SSO authentication views and endpoints
"""
import logging
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.conf import settings
from django.contrib.auth import get_user_model

User = get_user_model()
logger = logging.getLogger(__name__)


@api_view(['GET'])
@permission_classes([AllowAny])
def sso_config(request):
    """
    Return SSO configuration for frontend
    """
    config = {
        'saml_enabled': bool(settings.SAML2_AUTH.get('METADATA_AUTO_CONF_URL')),
        'oidc_enabled': bool(settings.OIDC_RP_CLIENT_ID),
        'ldap_enabled': bool(settings.AUTH_LDAP_SERVER_URI),
        'saml_login_url': '/saml/login/' if settings.SAML2_AUTH.get('METADATA_AUTO_CONF_URL') else None,
        'oidc_login_url': '/oidc/authenticate/' if settings.OIDC_RP_CLIENT_ID else None,
    }
    
    return Response(config)


@api_view(['POST'])
@permission_classes([AllowAny])
def test_ldap_connection(request):
    """
    Test LDAP connection (admin only in production)
    """
    if not settings.DEBUG and not request.user.is_superuser:
        return Response(
            {'error': 'Unauthorized'}, 
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        import ldap
        from django_auth_ldap.config import LDAPSearch
        
        # Test connection
        conn = ldap.initialize(settings.AUTH_LDAP_SERVER_URI)
        conn.simple_bind_s(
            settings.AUTH_LDAP_BIND_DN,
            settings.AUTH_LDAP_BIND_PASSWORD
        )
        
        # Test search
        search_base = settings.AUTH_LDAP_USER_SEARCH.base_dn
        conn.search_s(search_base, ldap.SCOPE_BASE)
        
        conn.unbind_s()
        
        return Response({
            'status': 'success',
            'message': 'LDAP connection successful'
        })
        
    except Exception as e:
        logger.error(f"LDAP connection test failed: {str(e)}")
        return Response({
            'status': 'error',
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
