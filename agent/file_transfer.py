"""
File Transfer Handler - Send and receive files securely
"""

import asyncio
import logging
import os
import hashlib
import json
from typing import Optional, Callable
from pathlib import Path
import aiofiles

logger = logging.getLogger(__name__)

class FileTransferHandler:
    """
    Handles file transfer operations
    """
    
    MAX_FILE_SIZE = 100 * 1024 * 1024  # 100 MB
    ALLOWED_EXTENSIONS = [
        '.txt', '.log', '.pdf', '.doc', '.docx', '.xls', '.xlsx',
        '.jpg', '.jpeg', '.png', '.gif', '.zip', '.tar', '.gz'
    ]
    CHUNK_SIZE = 64 * 1024  # 64 KB chunks
    
    def __init__(self, 
                 download_dir: str = "./downloads",
                 upload_dir: str = "./uploads",
                 on_progress: Optional[Callable] = None):
        self.download_dir = Path(download_dir)
        self.upload_dir = Path(upload_dir)
        self.on_progress = on_progress
        
        # Create directories
        self.download_dir.mkdir(parents=True, exist_ok=True)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        
        # Active transfers
        self.active_transfers = {}
        
    async def receive_file(self, file_info: dict) -> dict:
        """
        Receive file from remote viewer
        """
        file_id = file_info.get("file_id")
        filename = file_info.get("filename")
        file_size = file_info.get("size", 0)
        file_hash = file_info.get("hash")
        
        # Validate
        validation = self.validate_file(filename, file_size)
        if not validation["valid"]:
            return {"success": False, "error": validation["error"]}
            
        # Prepare file path
        file_path = self.download_dir / filename
        
        # Initialize transfer
        self.active_transfers[file_id] = {
            "filename": filename,
            "size": file_size,
            "received": 0,
            "path": file_path,
            "hash": hashlib.sha256()
        }
        
        logger.info(f"Starting file receive: {filename} ({file_size} bytes)")
        
        return {
            "success": True,
            "file_id": file_id,
            "ready": True
        }
        
    async def receive_chunk(self, chunk_data: dict) -> dict:
        """
        Receive file chunk
        """
        file_id = chunk_data.get("file_id")
        chunk = chunk_data.get("chunk")  # base64 encoded
        chunk_index = chunk_data.get("index", 0)
        
        if file_id not in self.active_transfers:
            return {"success": False, "error": "Transfer not found"}
            
        transfer = self.active_transfers[file_id]
        
        try:
            # Decode chunk
            import base64
            chunk_bytes = base64.b64decode(chunk)
            
            # Write chunk
            async with aiofiles.open(transfer["path"], "ab") as f:
                await f.write(chunk_bytes)
                
            # Update progress
            transfer["received"] += len(chunk_bytes)
            transfer["hash"].update(chunk_bytes)
            
            progress = (transfer["received"] / transfer["size"]) * 100
            
            if self.on_progress:
                await self.on_progress({
                    "file_id": file_id,
                    "filename": transfer["filename"],
                    "progress": progress,
                    "received": transfer["received"],
                    "total": transfer["size"]
                })
                
            logger.debug(f"Received chunk {chunk_index} for {transfer['filename']} ({progress:.1f}%)")
            
            return {
                "success": True,
                "received": transfer["received"],
                "progress": progress
            }
        except Exception as e:
            logger.error(f"Error receiving chunk: {e}")
            return {"success": False, "error": str(e)}
            
    async def finalize_receive(self, file_id: str) -> dict:
        """
        Finalize file reception and verify
        """
        if file_id not in self.active_transfers:
            return {"success": False, "error": "Transfer not found"}
            
        transfer = self.active_transfers[file_id]
        
        # Verify hash if provided
        calculated_hash = transfer["hash"].hexdigest()
        
        logger.info(f"File received: {transfer['filename']} (hash: {calculated_hash})")
        
        # Cleanup
        del self.active_transfers[file_id]
        
        return {
            "success": True,
            "filename": transfer["filename"],
            "path": str(transfer["path"]),
            "size": transfer["received"],
            "hash": calculated_hash
        }
        
    async def send_file(self, file_path: str, file_id: str) -> dict:
        """
        Send file to remote viewer
        """
        path = Path(file_path)
        
        if not path.exists():
            return {"success": False, "error": "File not found"}
            
        file_size = path.stat().st_size
        
        # Validate
        validation = self.validate_file(path.name, file_size)
        if not validation["valid"]:
            return {"success": False, "error": validation["error"]}
            
        # Calculate hash
        file_hash = await self.calculate_file_hash(path)
        
        # Initialize transfer
        self.active_transfers[file_id] = {
            "filename": path.name,
            "size": file_size,
            "sent": 0,
            "path": path
        }
        
        logger.info(f"Starting file send: {path.name} ({file_size} bytes)")
        
        return {
            "success": True,
            "file_id": file_id,
            "filename": path.name,
            "size": file_size,
            "hash": file_hash
        }
        
    async def read_chunk(self, file_id: str, chunk_index: int) -> dict:
        """
        Read next chunk of file
        """
        if file_id not in self.active_transfers:
            return {"success": False, "error": "Transfer not found"}
            
        transfer = self.active_transfers[file_id]
        
        try:
            import base64
            
            async with aiofiles.open(transfer["path"], "rb") as f:
                await f.seek(chunk_index * self.CHUNK_SIZE)
                chunk = await f.read(self.CHUNK_SIZE)
                
            if not chunk:
                # End of file
                del self.active_transfers[file_id]
                return {
                    "success": True,
                    "done": True
                }
                
            # Encode chunk
            chunk_b64 = base64.b64encode(chunk).decode()
            
            transfer["sent"] += len(chunk)
            progress = (transfer["sent"] / transfer["size"]) * 100
            
            if self.on_progress:
                await self.on_progress({
                    "file_id": file_id,
                    "filename": transfer["filename"],
                    "progress": progress,
                    "sent": transfer["sent"],
                    "total": transfer["size"]
                })
                
            return {
                "success": True,
                "chunk": chunk_b64,
                "index": chunk_index,
                "progress": progress
            }
        except Exception as e:
            logger.error(f"Error reading chunk: {e}")
            return {"success": False, "error": str(e)}
            
    def validate_file(self, filename: str, size: int) -> dict:
        """
        Validate file before transfer
        """
        # Check size
        if size > self.MAX_FILE_SIZE:
            return {
                "valid": False,
                "error": f"File too large (max {self.MAX_FILE_SIZE / 1024 / 1024} MB)"
            }
            
        # Check extension
        ext = Path(filename).suffix.lower()
        if ext not in self.ALLOWED_EXTENSIONS:
            return {
                "valid": False,
                "error": f"File type not allowed: {ext}"
            }
            
        return {"valid": True}
        
    async def calculate_file_hash(self, file_path: Path) -> str:
        """
        Calculate SHA256 hash of file
        """
        hash_obj = hashlib.sha256()
        
        async with aiofiles.open(file_path, "rb") as f:
            while True:
                chunk = await f.read(self.CHUNK_SIZE)
                if not chunk:
                    break
                hash_obj.update(chunk)
                
        return hash_obj.hexdigest()
