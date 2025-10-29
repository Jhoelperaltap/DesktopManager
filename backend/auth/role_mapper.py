"""
Role mapping from external identity providers to internal roles
"""
import logging
from typing import List
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.conf import settings

User = get_user_model()
logger = logging.getLogger(__name__)


class RoleMapper:
    """
    Maps external groups/roles to internal Django groups and permissions
    """
    
    # Default role mappings (can be overridden in settings)
    DEFAULT_ROLE_MAPPINGS = {
        'saml': {
            'IT-Support-L1': ['viewer'],
            'IT-Support-L2': ['support'],
            'IT-Admins': ['admin', 'support', 'viewer'],
            'IT-Managers': ['admin', 'support', 'viewer'],
        },
        'oidc': {
            'support-tier1': ['viewer'],
            'support-tier2': ['support'],
            'administrators': ['admin', 'support', 'viewer'],
        },
        'ldap': {
            'cn=support-l1,ou=groups,dc=example,dc=com': ['viewer'],
            'cn=support-l2,ou=groups,dc=example,dc=com': ['support'],
            'cn=admins,ou=groups,dc=example,dc=com': ['admin', 'support', 'viewer'],
        }
    }
    
    def __init__(self):
        self.role_mappings = getattr(
            settings, 
            'SSO_ROLE_MAPPINGS', 
            self.DEFAULT_ROLE_MAPPINGS
        )
    
    def map_saml_roles(self, user: User, saml_groups: List[str]) -> None:
        """Map SAML groups to Django groups"""
        self._map_roles(user, saml_groups, 'saml')
    
    def map_oidc_roles(self, user: User, oidc_groups: List[str]) -> None:
        """Map OIDC groups to Django groups"""
        self._map_roles(user, oidc_groups, 'oidc')
    
    def map_ldap_roles(self, user: User, ldap_groups: List[str]) -> None:
        """Map LDAP groups to Django groups"""
        self._map_roles(user, ldap_groups, 'ldap')
    
    def _map_roles(self, user: User, external_groups: List[str], provider: str) -> None:
        """
        Internal method to map external groups to Django groups
        """
        if not external_groups:
            logger.warning(f"No groups provided for user {user.username} from {provider}")
            return
        
        mappings = self.role_mappings.get(provider, {})
        django_groups = set()
        
        # Find matching groups
        for external_group in external_groups:
            if external_group in mappings:
                django_groups.update(mappings[external_group])
        
        if not django_groups:
            logger.warning(
                f"No role mappings found for user {user.username} "
                f"with groups {external_groups} from {provider}"
            )
            # Assign default viewer role
            django_groups.add('viewer')
        
        # Clear existing groups and assign new ones
        user.groups.clear()
        
        for group_name in django_groups:
            group, created = Group.objects.get_or_create(name=group_name)
            user.groups.add(group)
            
            if created:
                logger.info(f"Created new group: {group_name}")
        
        # Set staff/superuser flags based on groups
        user.is_staff = 'admin' in django_groups or 'support' in django_groups
        user.is_superuser = 'admin' in django_groups
        user.save()
        
        logger.info(
            f"Mapped roles for user {user.username} from {provider}: "
            f"{external_groups} -> {django_groups}"
        )
