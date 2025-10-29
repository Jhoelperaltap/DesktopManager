"""
Security Handler - Credential storage, validation, and permissions
"""

import logging
import keyring
import json
from typing import Optional, Dict, Any
from cryptography.fernet import Fernet
import os

logger = logging.getLogger(__name__)

class SecurityHandler:
    """
    Handles security operations for agent
    """
    
    SERVICE_NAME = "RemoteDesktopAgent"
    
    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.encryption_key = self._get_or_create_encryption_key()
        self.fernet = Fernet(self.encryption_key)
        
    def _get_or_create_encryption_key(self) -> bytes:
        """
        Get or create encryption key from secure storage
        """
        try:
            key = keyring.get_password(self.SERVICE_NAME, "encryption_key")
            if key:
                return key.encode()
            else:
                # Generate new key
                key = Fernet.generate_key()
                keyring.set_password(self.SERVICE_NAME, "encryption_key", key.decode())
                return key
        except Exception as e:
            logger.warning(f"Could not use keyring: {e}. Using environment variable.")
            # Fallback to environment variable
            key = os.getenv("AGENT_ENCRYPTION_KEY")
            if not key:
                key = Fernet.generate_key().decode()
                logger.warning("Generated temporary encryption key. Set AGENT_ENCRYPTION_KEY for persistence.")
            return key.encode()
            
    def store_credential(self, key: str, value: str) -> bool:
        """
        Store credential securely
        """
        try:
            keyring.set_password(self.SERVICE_NAME, f"{self.agent_id}_{key}", value)
            logger.info(f"Stored credential: {key}")
            return True
        except Exception as e:
            logger.error(f"Failed to store credential {key}: {e}")
            return False
            
    def get_credential(self, key: str) -> Optional[str]:
        """
        Retrieve credential securely
        """
        try:
            value = keyring.get_password(self.SERVICE_NAME, f"{self.agent_id}_{key}")
            return value
        except Exception as e:
            logger.error(f"Failed to retrieve credential {key}: {e}")
            return None
            
    def delete_credential(self, key: str) -> bool:
        """
        Delete credential
        """
        try:
            keyring.delete_password(self.SERVICE_NAME, f"{self.agent_id}_{key}")
            logger.info(f"Deleted credential: {key}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete credential {key}: {e}")
            return False
            
    def encrypt_data(self, data: str) -> str:
        """
        Encrypt data
        """
        return self.fernet.encrypt(data.encode()).decode()
        
    def decrypt_data(self, encrypted_data: str) -> str:
        """
        Decrypt data
        """
        return self.fernet.decrypt(encrypted_data.encode()).decode()
        
    def validate_action(self, action: str, user_role: str) -> bool:
        """
        Validate if user has permission for action
        """
        # Define permission matrix
        permissions = {
            "admin": ["*"],  # All actions
            "support": [
                "view_screen", "control_mouse", "control_keyboard",
                "transfer_file", "execute_command"
            ],
            "viewer": ["view_screen"]
        }
        
        user_permissions = permissions.get(user_role, [])
        
        if "*" in user_permissions:
            return True
            
        return action in user_permissions
        
    def requires_confirmation(self, action: str) -> bool:
        """
        Check if action requires user confirmation
        """
        sensitive_actions = [
            "execute_command",
            "transfer_file",
            "install_update",
            "change_settings"
        ]
        
        return action in sensitive_actions
