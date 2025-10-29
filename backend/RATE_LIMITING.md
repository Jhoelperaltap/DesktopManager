# Rate Limiting Configuration

## Overview

The Remote Desktop Support System implements multiple layers of rate limiting to protect against abuse, brute-force attacks, and DoS attempts.

## Layers of Protection

### 1. Django REST Framework Throttling

DRF provides built-in throttling classes that limit requests per user or IP.

**Configuration** (`settings.py`):
\`\`\`python
REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
        'rest_framework.throttling.ScopedRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/hour',
        'user': '1000/hour',
        'login': '5/minute',
        'signalling_token': '30/minute',
        'agent_heartbeat': '120/minute',
        'session_create': '10/minute',
    }
}
\`\`\`

**Scoped Throttles**:
- `login`: 5 requests/minute - Protects login endpoint
- `signalling_token`: 30 requests/minute - Limits token generation
- `agent_heartbeat`: 120 requests/minute - Allows frequent heartbeats
- `session_create`: 10 requests/minute - Limits session creation

### 2. Django-Ratelimit

Provides decorator-based rate limiting with flexible key functions.

**Usage**:
\`\`\`python
from django_ratelimit.decorators import ratelimit

@ratelimit(key='ip', rate='5/m', method='POST', block=True)
def login(request):
    # Login logic
    pass
\`\`\`

**Key Functions**:
- `ip`: Rate limit by IP address
- `user`: Rate limit by authenticated user
- `user_or_ip`: Rate limit by user if authenticated, otherwise IP
- `header:x-real-ip`: Rate limit by custom header

**Common Rates**:
- `5/m`: 5 requests per minute
- `30/m`: 30 requests per minute
- `100/h`: 100 requests per hour
- `1000/d`: 1000 requests per day

### 3. Django-Axes (Brute-force Protection)

Tracks failed login attempts and locks out users/IPs after threshold.

**Configuration** (`settings.py`):
\`\`\`python
AXES_ENABLED = True
AXES_FAILURE_LIMIT = 5  # Lock after 5 failed attempts
AXES_COOLOFF_TIME = timedelta(minutes=30)  # Lock duration
AXES_LOCK_OUT_BY_COMBINATION_USER_AND_IP = True
AXES_RESET_ON_SUCCESS = True
\`\`\`

**Features**:
- Tracks failed login attempts
- Locks out after 5 failures
- 30-minute cooloff period
- Combines username + IP for lockout
- Resets counter on successful login
- Whitelist support for trusted IPs

### 4. Nginx Rate Limiting

First line of defense at the reverse proxy level.

**Configuration** (`nginx.conf`):
\`\`\`nginx
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;
limit_req_zone $binary_remote_addr zone=ws_limit:10m rate=5r/s;

location /api/ {
    limit_req zone=api_limit burst=20 nodelay;
    # ...
}

location /ws/ {
    limit_req zone=ws_limit burst=10 nodelay;
    # ...
}
\`\`\`

## Protected Endpoints

### Critical Endpoints (Strictest Limits)

| Endpoint | DRF Throttle | Ratelimit | Axes | Nginx |
|----------|--------------|-----------|------|-------|
| `/api/auth/login/` | 5/min | 5/min (IP) | ✅ | 10/s |
| `/api/auth/register/` | 5/min | 3/min (IP) | ❌ | 10/s |
| `/api/auth/mfa/verify/` | 10/min | 10/min (user) | ❌ | 10/s |

### Token Endpoints (Moderate Limits)

| Endpoint | DRF Throttle | Ratelimit | Nginx |
|----------|--------------|-----------|-------|
| `/api/auth/signalling-token/` | 30/min | 30/min (user) | 10/s |
| `/api/auth/agent-token/` | 20/min | 20/min (user) | 10/s |

### Agent Endpoints (High Limits)

| Endpoint | DRF Throttle | Ratelimit | Nginx |
|----------|--------------|-----------|-------|
| `/api/agents/{id}/heartbeat/` | 120/min | 120/min (user) | 5/s |
| `/api/agents/` | 1000/hour | - | 10/s |

### Session Endpoints (Moderate Limits)

| Endpoint | DRF Throttle | Ratelimit | Nginx |
|----------|--------------|-----------|-------|
| `/api/sessions/` (POST) | 10/min | 10/min (user) | 10/s |
| `/api/sessions/` (GET) | 1000/hour | - | 10/s |
| `/api/sessions/{id}/end/` | 100/hour | - | 10/s |

## Response Codes

### 429 Too Many Requests

Returned when rate limit is exceeded.

**DRF Response**:
\`\`\`json
{
  "detail": "Request was throttled. Expected available in 42 seconds."
}
\`\`\`

**Custom Response** (from `ratelimit_error` view):
\`\`\`json
{
  "error": "Rate limit exceeded",
  "detail": "Too many requests. Please try again later.",
  "retry_after": 60
}
\`\`\`

### 403 Forbidden (Axes Lockout)

Returned when account is locked due to failed login attempts.

\`\`\`json
{
  "error": "Account locked",
  "detail": "Too many failed login attempts. Please try again in 30 minutes."
}
\`\`\`

## Monitoring

### Check Rate Limit Status

**Redis Keys** (DRF Throttling):
\`\`\`bash
redis-cli KEYS "throttle_*"
\`\`\`

**Axes Lockouts**:
\`\`\`python
from axes.models import AccessAttempt
AccessAttempt.objects.filter(failures_since_start__gte=5)
\`\`\`

### Metrics to Monitor

1. **Rate limit hits per endpoint**
   - Track 429 responses
   - Alert on unusual spikes

2. **Axes lockouts**
   - Monitor locked accounts
   - Alert on brute-force patterns

3. **Failed login attempts**
   - Track failed authentications
   - Detect credential stuffing

4. **Token generation rate**
   - Monitor signalling token requests
   - Detect token abuse

## Whitelisting

### Whitelist Trusted IPs

**Axes** (`settings.py`):
\`\`\`python
AXES_NEVER_LOCKOUT_WHITELIST = [
    '10.0.0.0/8',      # Internal network
    '192.168.1.100',   # Admin workstation
]
\`\`\`

**Nginx**:
\`\`\`nginx
geo $limit {
    default 1;
    10.0.0.0/8 0;
    192.168.1.100 0;
}

map $limit $limit_key {
    0 "";
    1 $binary_remote_addr;
}

limit_req_zone $limit_key zone=api_limit:10m rate=10r/s;
\`\`\`

## Bypass for Testing

### Disable Rate Limiting (Development Only)

**DRF** (`settings.py`):
\`\`\`python
if DEBUG:
    REST_FRAMEWORK['DEFAULT_THROTTLE_CLASSES'] = []
\`\`\`

**Ratelimit**:
\`\`\`python
RATELIMIT_ENABLE = not DEBUG
\`\`\`

**Axes**:
\`\`\`python
AXES_ENABLED = not DEBUG
\`\`\`

## Best Practices

1. **Layer defenses**: Use multiple rate limiting mechanisms
2. **Monitor actively**: Track rate limit hits and lockouts
3. **Adjust limits**: Tune based on legitimate usage patterns
4. **Whitelist carefully**: Only whitelist truly trusted sources
5. **Log everything**: Keep detailed logs of rate limit events
6. **Alert on anomalies**: Set up alerts for unusual patterns
7. **Test thoroughly**: Verify rate limits don't block legitimate users

## Troubleshooting

### User Locked Out (Axes)

**Check lockout status**:
\`\`\`python
from axes.models import AccessAttempt
attempts = AccessAttempt.objects.filter(username='user@example.com')
\`\`\`

**Manually unlock**:
\`\`\`python
from axes.utils import reset
reset(username='user@example.com')
\`\`\`

**Or via management command**:
\`\`\`bash
python manage.py axes_reset
\`\`\`

### Rate Limit Too Strict

**Temporarily increase limit**:
\`\`\`python
# In settings.py
REST_FRAMEWORK['DEFAULT_THROTTLE_RATES']['login'] = '10/minute'
\`\`\`

**Or disable for specific user**:
\`\`\`python
# Custom throttle class
class CustomLoginThrottle(LoginRateThrottle):
    def allow_request(self, request, view):
        if request.user.is_staff:
            return True
        return super().allow_request(request, view)
\`\`\`

### Clear Rate Limit Cache

**Redis**:
\`\`\`bash
redis-cli FLUSHDB
\`\`\`

**Or specific keys**:
\`\`\`bash
redis-cli DEL "throttle_anon_/api/auth/login/"
\`\`\`

## Security Considerations

1. **Don't expose rate limit details**: Avoid revealing exact limits to attackers
2. **Use CAPTCHA for repeated failures**: Add CAPTCHA after 3 failed attempts
3. **Implement account recovery**: Provide secure way to unlock accounts
4. **Monitor for distributed attacks**: Track patterns across multiple IPs
5. **Rate limit by multiple keys**: Combine IP, user, and session
6. **Implement exponential backoff**: Increase lockout time for repeated violations

## References

- [Django REST Framework Throttling](https://www.django-rest-framework.org/api-guide/throttling/)
- [Django-Ratelimit Documentation](https://django-ratelimit.readthedocs.io/)
- [Django-Axes Documentation](https://django-axes.readthedocs.io/)
- [Nginx Rate Limiting](https://www.nginx.com/blog/rate-limiting-nginx/)
