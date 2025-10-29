"""
Social auth pipeline for role mapping
"""
import logging
from .role_mapper import RoleMapper

logger = logging.getLogger(__name__)


def map_roles(backend, user, response, *args, **kwargs):
    """
    Social auth pipeline step to map roles from OAuth provider
    """
    if not user:
        return
    
    # Get groups from response
    groups = response.get('groups', [])
    
    if not groups:
        logger.warning(f"No groups in OAuth response for user: {user.username}")
        return
    
    # Map roles based on backend type
    role_mapper = RoleMapper()
    
    if 'saml' in backend.name.lower():
        role_mapper.map_saml_roles(user, groups)
    elif 'oidc' in backend.name.lower():
        role_mapper.map_oidc_roles(user, groups)
    else:
        logger.warning(f"Unknown backend type for role mapping: {backend.name}")
    
    return {'user': user}
