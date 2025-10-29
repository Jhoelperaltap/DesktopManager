"""
Custom authentication backends for SAML, OIDC, and LDAP
"""
import logging
from typing import Optional
from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django_saml2_auth.backends import Saml2Backend
from mozilla_django_oidc.auth import OIDCAuthenticationBackend
from django_auth_ldap.backend import LDAPBackend as BaseLDAPBackend
from .role_mapper import RoleMapper

User = get_user_model()
logger = logging.getLogger(__name__)


class SAMLBackend(Saml2Backend):
    """
    Custom SAML authentication backend with role mapping
    """
    
    def authenticate(self, request, saml_authentication=None):
        """Authenticate user via SAML with role mapping"""
        if not saml_authentication:
            return None
            
        user = super().authenticate(request, saml_authentication)
        
        if user:
            # Map roles from SAML attributes
            saml_attributes = saml_authentication.get('attributes', {})
            groups = saml_attributes.get('groups', [])
            
            role_mapper = RoleMapper()
            role_mapper.map_saml_roles(user, groups)
            
            logger.info(f"SAML authentication successful for user: {user.username}")
        
        return user


class OIDCBackend(OIDCAuthenticationBackend):
    """
    Custom OIDC authentication backend with role mapping
    """
    
    def create_user(self, claims):
        """Create user from OIDC claims"""
        email = claims.get('email')
        username = claims.get('preferred_username', email)
        
        user = User.objects.create_user(
            username=username,
            email=email,
            first_name=claims.get('given_name', ''),
            last_name=claims.get('family_name', ''),
        )
        
        # Map roles from OIDC claims
        groups = claims.get('groups', [])
        role_mapper = RoleMapper()
        role_mapper.map_oidc_roles(user, groups)
        
        logger.info(f"OIDC user created: {user.username}")
        return user
    
    def update_user(self, user, claims):
        """Update user from OIDC claims"""
        user.email = claims.get('email', user.email)
        user.first_name = claims.get('given_name', user.first_name)
        user.last_name = claims.get('family_name', user.last_name)
        user.save()
        
        # Update roles
        groups = claims.get('groups', [])
        role_mapper = RoleMapper()
        role_mapper.map_oidc_roles(user, groups)
        
        return user
    
    def filter_users_by_claims(self, claims):
        """Filter users by OIDC claims"""
        email = claims.get('email')
        if not email:
            return User.objects.none()
        
        return User.objects.filter(email__iexact=email)


class LDAPBackend(BaseLDAPBackend):
    """
    Custom LDAP authentication backend with role mapping
    """
    
    def authenticate_ldap_user(self, ldap_user, password):
        """Authenticate LDAP user with role mapping"""
        user = super().authenticate_ldap_user(ldap_user, password)
        
        if user:
            # Map roles from LDAP groups
            ldap_groups = ldap_user.group_names
            
            role_mapper = RoleMapper()
            role_mapper.map_ldap_roles(user, ldap_groups)
            
            logger.info(f"LDAP authentication successful for user: {user.username}")
        
        return user
    
    def get_or_build_user(self, username, ldap_user):
        """Get or create user from LDAP"""
        user, created = super().get_or_build_user(username, ldap_user)
        
        if created:
            logger.info(f"LDAP user created: {username}")
        
        return user, created
