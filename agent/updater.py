"""
Auto-updater - Check, download, verify and install updates
"""

import asyncio
import logging
import os
import hashlib
import tempfile
from typing import Optional, Dict
from pathlib import Path
import requests
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.exceptions import InvalidSignature

logger = logging.getLogger(__name__)

class AutoUpdater:
    """
    Handles automatic updates for agent
    """
    
    def __init__(self, 
                 current_version: str,
                 update_url: str,
                 public_key_path: Optional[str] = None):
        self.current_version = current_version
        self.update_url = update_url
        self.public_key = self._load_public_key(public_key_path) if public_key_path else None
        
    def _load_public_key(self, key_path: str):
        """Load RSA public key for signature verification"""
        try:
            with open(key_path, "rb") as f:
                return serialization.load_pem_public_key(f.read())
        except Exception as e:
            logger.error(f"Failed to load public key: {e}")
            return None
            
    async def check_for_updates(self) -> Optional[Dict]:
        """
        Check if updates are available
        """
        try:
            response = requests.get(
                f"{self.update_url}/version.json",
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                latest_version = data.get("version")
                
                if self._is_newer_version(latest_version):
                    logger.info(f"Update available: {latest_version}")
                    return data
                else:
                    logger.info("Agent is up to date")
                    return None
            else:
                logger.warning(f"Failed to check updates: {response.status_code}")
                return None
        except Exception as e:
            logger.error(f"Error checking for updates: {e}")
            return None
            
    def _is_newer_version(self, version: str) -> bool:
        """
        Compare versions (simple semantic versioning)
        """
        def version_tuple(v):
            return tuple(map(int, v.split('.')))
            
        try:
            return version_tuple(version) > version_tuple(self.current_version)
        except:
            return False
            
    async def download_update(self, update_info: Dict) -> Optional[Path]:
        """
        Download update package
        """
        download_url = update_info.get("download_url")
        expected_hash = update_info.get("sha256")
        
        if not download_url:
            logger.error("No download URL in update info")
            return None
            
        try:
            logger.info(f"Downloading update from {download_url}")
            
            response = requests.get(download_url, stream=True, timeout=300)
            response.raise_for_status()
            
            # Create temporary file
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".update")
            temp_path = Path(temp_file.name)
            
            # Download with progress
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0
            hash_obj = hashlib.sha256()
            
            with open(temp_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        hash_obj.update(chunk)
                        downloaded += len(chunk)
                        
                        if total_size > 0:
                            progress = (downloaded / total_size) * 100
                            logger.debug(f"Download progress: {progress:.1f}%")
                            
            # Verify hash
            calculated_hash = hash_obj.hexdigest()
            if expected_hash and calculated_hash != expected_hash:
                logger.error(f"Hash mismatch! Expected: {expected_hash}, Got: {calculated_hash}")
                temp_path.unlink()
                return None
                
            logger.info("Update downloaded successfully")
            return temp_path
            
        except Exception as e:
            logger.error(f"Error downloading update: {e}")
            return None
            
    async def verify_signature(self, file_path: Path, signature_b64: str) -> bool:
        """
        Verify digital signature of update
        """
        if not self.public_key:
            logger.warning("No public key available for signature verification")
            return False
            
        try:
            import base64
            
            # Read file
            with open(file_path, 'rb') as f:
                file_data = f.read()
                
            # Decode signature
            signature = base64.b64decode(signature_b64)
            
            # Verify
            self.public_key.verify(
                signature,
                file_data,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            
            logger.info("Signature verification successful")
            return True
            
        except InvalidSignature:
            logger.error("Invalid signature!")
            return False
        except Exception as e:
            logger.error(f"Error verifying signature: {e}")
            return False
            
    async def install_update(self, update_file: Path) -> bool:
        """
        Install update (platform-specific)
        """
        import platform
        import sys
        
        system = platform.system()
        
        try:
            if system == "Windows":
                return await self._install_windows(update_file)
            elif system == "Darwin":  # macOS
                return await self._install_macos(update_file)
            elif system == "Linux":
                return await self._install_linux(update_file)
            else:
                logger.error(f"Unsupported platform: {system}")
                return False
        except Exception as e:
            logger.error(f"Error installing update: {e}")
            return False
            
    async def _install_windows(self, update_file: Path) -> bool:
        """Install update on Windows"""
        import subprocess
        
        # Run installer
        subprocess.Popen([str(update_file), "/SILENT", "/NORESTART"])
        logger.info("Update installer started")
        return True
        
    async def _install_macos(self, update_file: Path) -> bool:
        """Install update on macOS"""
        import subprocess
        
        # Run installer
        subprocess.Popen(["open", str(update_file)])
        logger.info("Update installer started")
        return True
        
    async def _install_linux(self, update_file: Path) -> bool:
        """Install update on Linux"""
        import subprocess
        
        # Determine package type and install
        if update_file.suffix == ".deb":
            subprocess.Popen(["sudo", "dpkg", "-i", str(update_file)])
        elif update_file.suffix == ".rpm":
            subprocess.Popen(["sudo", "rpm", "-U", str(update_file)])
        else:
            logger.error(f"Unknown package type: {update_file.suffix}")
            return False
            
        logger.info("Update installer started")
        return True
        
    async def auto_update_loop(self, check_interval: int = 3600):
        """
        Automatic update check loop
        """
        while True:
            try:
                update_info = await self.check_for_updates()
                
                if update_info:
                    logger.info(f"New version available: {update_info.get('version')}")
                    
                    # Download
                    update_file = await self.download_update(update_info)
                    if not update_file:
                        continue
                        
                    # Verify signature
                    signature = update_info.get("signature")
                    if signature:
                        if not await self.verify_signature(update_file, signature):
                            logger.error("Signature verification failed, aborting update")
                            update_file.unlink()
                            continue
                    else:
                        logger.warning("No signature provided for update")
                        
                    # Install
                    success = await self.install_update(update_file)
                    if success:
                        logger.info("Update installed successfully. Restart required.")
                        # Optionally restart agent here
                        
            except Exception as e:
                logger.error(f"Error in auto-update loop: {e}")
                
            await asyncio.sleep(check_interval)
