"""
SAML authentication helpers and callbacks
"""
import logging
from django.contrib.auth import get_user_model

User = get_user_model()
logger = logging.getLogger(__name__)


def create_user(user_data):
    """
    Callback to create user from SAML attributes
    """
    username = user_data.get('username')
    email = user_data.get('email')
    first_name = user_data.get('first_name', '')
    last_name = user_data.get('last_name', '')
    
    user, created = User.objects.get_or_create(
        username=username,
        defaults={
            'email': email,
            'first_name': first_name,
            'last_name': last_name,
        }
    )
    
    if created:
        logger.info(f"Created new user from SAML: {username}")
    else:
        # Update existing user
        user.email = email
        user.first_name = first_name
        user.last_name = last_name
        user.save()
        logger.info(f"Updated existing user from SAML: {username}")
    
    return user


def before_login(user, saml_attributes):
    """
    Callback before user login to perform additional checks
    """
    # Check if user is active
    if not user.is_active:
        logger.warning(f"Inactive user attempted SAML login: {user.username}")
        raise Exception("User account is inactive")
    
    # Log successful authentication
    logger.info(f"SAML pre-login checks passed for user: {user.username}")
    
    return user
