"""
OIDC authentication helpers
"""
import logging
import hashlib
from mozilla_django_oidc.views import OIDCAuthenticationCallbackView as BaseCallbackView

logger = logging.getLogger(__name__)


def generate_username(email):
    """
    Generate username from email for OIDC users
    """
    # Use email prefix or hash for uniqueness
    username = email.split('@')[0]
    
    # Ensure uniqueness by appending hash if needed
    from django.contrib.auth import get_user_model
    User = get_user_model()
    
    if User.objects.filter(username=username).exists():
        hash_suffix = hashlib.md5(email.encode()).hexdigest()[:6]
        username = f"{username}_{hash_suffix}"
    
    return username


class OIDCAuthenticationCallbackView(BaseCallbackView):
    """
    Custom OIDC callback view with additional logging and error handling
    """
    
    def login_success(self):
        """Handle successful login"""
        logger.info(f"OIDC login successful for user: {self.request.user.username}")
        return super().login_success()
    
    def login_failure(self):
        """Handle login failure"""
        logger.error("OIDC login failed")
        return super().login_failure()
