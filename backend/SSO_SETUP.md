# SSO/LDAP Integration Setup Guide

## Overview

This guide covers the setup and configuration of Single Sign-On (SSO) and LDAP authentication for the Remote Desktop Support System.

## Supported Authentication Methods

1. **SAML 2.0** - Enterprise SSO (Okta, Azure AD, OneLogin, etc.)
2. **OIDC (OpenID Connect)** - Modern OAuth 2.0 based authentication
3. **LDAP/Active Directory** - Traditional directory services
4. **OAuth 2.0** - Social and enterprise OAuth providers

---

## 1. SAML Configuration

### Prerequisites
- SAML Identity Provider (IdP) metadata URL or XML file
- SSL/TLS certificate for your domain
- Admin access to your IdP

### Configuration Steps

1. **Update environment variables:**
\`\`\`bash
SAML_ENABLED=true
SAML_METADATA_URL=https://your-idp.com/metadata
SAML_ENTITY_ID=https://yourdomain.com/saml/metadata/
SAML_ACS_URL=https://yourdomain.com/saml/acs/
\`\`\`

2. **Configure IdP:**
   - Add your application in the IdP
   - Set ACS URL: `https://yourdomain.com/saml/acs/`
   - Set Entity ID: `https://yourdomain.com/saml/metadata/`
   - Configure attribute mappings:
     - `email` → Email
     - `username` → Username
     - `firstName` → First Name
     - `lastName` → Last Name
     - `groups` → Groups (for role mapping)

3. **Configure role mapping in `settings.py`:**
\`\`\`python
SSO_ROLE_MAPPINGS = {
    'saml': {
        'IT-Support-L1': ['viewer'],
        'IT-Support-L2': ['support'],
        'IT-Admins': ['admin', 'support', 'viewer'],
    }
}
\`\`\`

4. **Test the integration:**
\`\`\`bash
python manage.py test backend.auth.tests.test_saml
\`\`\`

### Supported IdPs
- **Okta**: Full support with group mapping
- **Azure AD**: Full support with role claims
- **OneLogin**: Full support
- **Google Workspace**: Supported with custom attributes
- **Auth0**: Full support

---

## 2. OIDC Configuration

### Prerequisites
- OIDC Provider (Keycloak, Auth0, Okta, etc.)
- Client ID and Client Secret
- Discovery endpoint or manual endpoint configuration

### Configuration Steps

1. **Update environment variables:**
\`\`\`bash
OIDC_ENABLED=true
OIDC_CLIENT_ID=your-client-id
OIDC_CLIENT_SECRET=your-client-secret
OIDC_AUTHORIZATION_ENDPOINT=https://idp.example.com/authorize
OIDC_TOKEN_ENDPOINT=https://idp.example.com/token
OIDC_USER_ENDPOINT=https://idp.example.com/userinfo
OIDC_JWKS_ENDPOINT=https://idp.example.com/.well-known/jwks.json
\`\`\`

2. **Configure OIDC Provider:**
   - Create a new application/client
   - Set redirect URI: `https://yourdomain.com/oidc/callback/`
   - Enable scopes: `openid`, `email`, `profile`, `groups`
   - Configure group claims in ID token

3. **Configure role mapping:**
\`\`\`python
SSO_ROLE_MAPPINGS = {
    'oidc': {
        'support-tier1': ['viewer'],
        'support-tier2': ['support'],
        'administrators': ['admin', 'support', 'viewer'],
    }
}
\`\`\`

4. **Test the integration:**
\`\`\`bash
curl http://localhost:8000/api/auth/config/
\`\`\`

### Supported Providers
- **Keycloak**: Full support with realm roles
- **Auth0**: Full support
- **Okta**: Full support
- **Azure AD**: Full support with app roles
- **Google**: Basic support (no group claims by default)

---

## 3. LDAP/Active Directory Configuration

### Prerequisites
- LDAP server URL and port
- Bind DN and password
- Base DN for users and groups
- Network access to LDAP server

### Configuration Steps

1. **Update environment variables:**
\`\`\`bash
LDAP_ENABLED=true
LDAP_SERVER_URI=ldap://ldap.example.com:389
LDAP_BIND_DN=cn=admin,dc=example,dc=com
LDAP_BIND_PASSWORD=your-password
LDAP_USER_BASE_DN=ou=users,dc=example,dc=com
LDAP_GROUP_BASE_DN=ou=groups,dc=example,dc=com
\`\`\`

2. **For Active Directory, use:**
\`\`\`bash
LDAP_SERVER_URI=ldap://ad.example.com:389
LDAP_BIND_DN=CN=Service Account,OU=Service Accounts,DC=example,DC=com
LDAP_USER_BASE_DN=OU=Users,DC=example,DC=com
LDAP_GROUP_BASE_DN=OU=Groups,DC=example,DC=com
\`\`\`

3. **Configure role mapping:**
\`\`\`python
SSO_ROLE_MAPPINGS = {
    'ldap': {
        'cn=support-l1,ou=groups,dc=example,dc=com': ['viewer'],
        'cn=support-l2,ou=groups,dc=example,dc=com': ['support'],
        'cn=admins,ou=groups,dc=example,dc=com': ['admin', 'support', 'viewer'],
    }
}
\`\`\`

4. **Test LDAP connection:**
\`\`\`bash
python manage.py shell
>>> from django_auth_ldap.backend import LDAPBackend
>>> backend = LDAPBackend()
>>> user = backend.authenticate(None, username='testuser', password='testpass')
>>> print(user)
\`\`\`

Or use the API endpoint:
\`\`\`bash
curl -X POST http://localhost:8000/api/auth/test-ldap/ \
  -H "Authorization: Bearer YOUR_TOKEN"
\`\`\`

### Active Directory Specific Settings

For AD, you may need to adjust the search filter:
\`\`\`python
AUTH_LDAP_USER_SEARCH = LDAPSearch(
    "DC=example,DC=com",
    ldap.SCOPE_SUBTREE,
    "(sAMAccountName=%(user)s)",  # AD uses sAMAccountName
)
\`\`\`

---

## 4. Role Mapping

### Default Roles

The system has three default roles:
- **viewer**: Can view agents and initiate sessions (read-only)
- **support**: Can control agents and perform support actions
- **admin**: Full administrative access

### Custom Role Mapping

Edit `backend/auth/role_mapper.py` or configure in `settings.py`:

\`\`\`python
SSO_ROLE_MAPPINGS = {
    'saml': {
        'External-Group-Name': ['internal-role-1', 'internal-role-2'],
    },
    'oidc': {
        'oidc-group': ['viewer', 'support'],
    },
    'ldap': {
        'cn=group,ou=groups,dc=example,dc=com': ['admin'],
    }
}
\`\`\`

### Multiple Provider Support

Users can authenticate via any enabled provider. The system will:
1. Check if user exists by email
2. Update user information from the provider
3. Map roles based on provider-specific groups
4. Maintain session across providers

---

## 5. Security Best Practices

### SSL/TLS
- **Always use HTTPS** in production
- Use valid SSL certificates (Let's Encrypt recommended)
- Configure HSTS headers

### Token Security
- Use short-lived tokens (5-15 minutes for signalling)
- Rotate secrets regularly
- Store secrets in environment variables or vault

### SAML Security
- Enable signature verification: `WANT_ASSERTIONS_SIGNED=True`
- Use SHA-256 for signing: `SIGN_ALGORITHM=rsa-sha256`
- Validate certificates

### LDAP Security
- Use LDAPS (LDAP over SSL) in production: `ldaps://`
- Bind with service account (least privilege)
- Enable connection pooling and caching
- Set connection timeout

### Rate Limiting
Configure rate limiting for auth endpoints:
\`\`\`python
REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_RATES': {
        'auth': '5/minute',
        'login': '10/hour',
    }
}
\`\`\`

---

## 6. Troubleshooting

### SAML Issues

**Problem**: "Invalid SAML Response"
- Check clock synchronization between IdP and SP
- Verify certificate validity
- Check ACS URL matches exactly

**Problem**: "No groups in SAML assertion"
- Verify group attribute mapping in IdP
- Check IdP sends groups in assertion
- Review SAML response in browser dev tools

### OIDC Issues

**Problem**: "Invalid token"
- Verify client ID and secret
- Check token expiration
- Validate JWKS endpoint is accessible

**Problem**: "No groups claim"
- Configure groups scope in provider
- Add groups to ID token claims
- Check token payload in JWT debugger

### LDAP Issues

**Problem**: "Can't contact LDAP server"
- Verify network connectivity: `telnet ldap.example.com 389`
- Check firewall rules
- Verify LDAP server is running

**Problem**: "Invalid credentials"
- Test bind DN and password manually
- Check DN format (CN vs UID)
- Verify user exists in base DN

**Problem**: "No groups found"
- Verify group search base DN
- Check group object class
- Test LDAP query manually: `ldapsearch -x -H ldap://server -D "bind-dn" -W -b "base-dn"`

### Debug Mode

Enable debug logging:
\`\`\`python
LOGGING = {
    'loggers': {
        'django_auth_ldap': {
            'level': 'DEBUG',
        },
        'mozilla_django_oidc': {
            'level': 'DEBUG',
        },
    }
}
\`\`\`

---

## 7. Testing

### Unit Tests
\`\`\`bash
python manage.py test backend.auth
\`\`\`

### Integration Tests
\`\`\`bash
# Test SAML flow
python manage.py test backend.auth.tests.test_saml_integration

# Test OIDC flow
python manage.py test backend.auth.tests.test_oidc_integration

# Test LDAP authentication
python manage.py test backend.auth.tests.test_ldap_integration
\`\`\`

### Manual Testing

1. **Test SSO config endpoint:**
\`\`\`bash
curl http://localhost:8000/api/auth/config/
\`\`\`

2. **Test SAML login:**
- Navigate to: `http://localhost:8000/saml/login/`
- Complete IdP authentication
- Verify redirect to application

3. **Test OIDC login:**
- Navigate to: `http://localhost:8000/oidc/authenticate/`
- Complete provider authentication
- Verify user creation and role mapping

4. **Test LDAP authentication:**
\`\`\`bash
curl -X POST http://localhost:8000/api/accounts/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "ldapuser", "password": "password"}'
\`\`\`

---

## 8. Migration from Local Auth

### Gradual Migration

1. Enable SSO alongside local authentication
2. Test with pilot group
3. Migrate users gradually
4. Disable local auth when ready

### User Migration Script

\`\`\`python
# migrate_users.py
from django.contrib.auth import get_user_model
from backend.auth.role_mapper import RoleMapper

User = get_user_model()
mapper = RoleMapper()

for user in User.objects.all():
    # Map existing roles to groups
    if user.is_superuser:
        mapper.map_saml_roles(user, ['IT-Admins'])
    elif user.is_staff:
        mapper.map_saml_roles(user, ['IT-Support-L2'])
    else:
        mapper.map_saml_roles(user, ['IT-Support-L1'])
\`\`\`

---

## 9. Production Checklist

- [ ] SSL/TLS certificates configured
- [ ] Environment variables set in production
- [ ] Role mappings configured and tested
- [ ] IdP/Provider configured with correct URLs
- [ ] Rate limiting enabled
- [ ] Logging configured
- [ ] Backup authentication method available
- [ ] Documentation updated for users
- [ ] Support team trained on SSO
- [ ] Incident response plan updated

---

## Support

For issues or questions:
- Check logs: `/var/log/django/auth.log`
- Review documentation: `/docs/sso`
- Contact: support@example.com
