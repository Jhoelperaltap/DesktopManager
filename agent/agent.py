#!/usr/bin/env python3
"""
Remote Desktop Agent - Client-side component
Captures screen, handles remote control, and communicates with signalling server
"""

import asyncio
import json
import logging
import os
import platform
import sys
import uuid
from dataclasses import dataclass
from typing import Optional

import socketio
import requests
from PIL import ImageGrab
import pyautogui
import psutil

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

from webrtc_handler import WebRTCHandler
from remote_control import RemoteControlHandler
from file_transfer import FileTransferHandler
from security import SecurityHandler
from updater import AutoUpdater

@dataclass
class AgentConfig:
    """Agent configuration"""
    signalling_url: str
    backend_url: str
    agent_id: str
    agent_secret: str
    hostname: str
    os_info: str
    version: str = "1.0.0"
    heartbeat_interval: int = 30
    reconnect_delay: int = 5

class RemoteDesktopAgent:
    """Main agent class for remote desktop functionality"""
    
    def __init__(self, config: AgentConfig):
        self.config = config
        self.sio = socketio.AsyncClient(
            reconnection=True,
            reconnection_delay=config.reconnect_delay,
            logger=logger,
            engineio_logger=logger
        )
        self.jwt_token: Optional[str] = None
        self.connected = False
        
        self.webrtc_handler = WebRTCHandler(
            on_data_channel=self.handle_data_channel_message,
            fps=30,
            monitor=0
        )
        self.remote_control = RemoteControlHandler(
            require_confirmation=True
        )
        self.file_transfer = FileTransferHandler(
            on_progress=self.handle_file_progress
        )
        self.security = SecurityHandler(agent_id=config.agent_id)
        self.updater = AutoUpdater(
            current_version=config.version,
            update_url=os.getenv("UPDATE_URL", "https://updates.example.com"),
            public_key_path=os.getenv("UPDATE_PUBLIC_KEY_PATH")
        )
        
        self.setup_handlers()
        
    def setup_handlers(self):
        """Setup Socket.IO event handlers"""
        
        @self.sio.event
        async def connect():
            logger.info(f"Connected to signalling server: {self.config.signalling_url}")
            self.connected = True
            await self.register_agent()
            asyncio.create_task(self.heartbeat_loop())
            asyncio.create_task(self.updater.auto_update_loop(check_interval=3600))
            
        @self.sio.event
        async def disconnect():
            logger.warning("Disconnected from signalling server")
            self.connected = False
            
        @self.sio.event
        async def connect_error(data):
            logger.error(f"Connection error: {data}")
            
        @self.sio.on('incoming_connection')
        async def on_incoming_connection(data):
            logger.info(f"Incoming connection request from: {data.get('from')}")
            await self.handle_incoming_connection(data)
            
        @self.sio.on('offer')
        async def on_offer(data):
            logger.info(f"Received WebRTC offer from: {data.get('from')}")
            await self.handle_offer(data)
            
        @self.sio.on('ice-candidate')
        async def on_ice_candidate(data):
            logger.info(f"Received ICE candidate from: {data.get('from')}")
            await self.handle_ice_candidate(data)
            
        @self.sio.on('error')
        async def on_error(data):
            logger.error(f"Server error: {data}")
            
        @self.sio.on('file_transfer')
        async def on_file_transfer(data):
            await self.handle_file_transfer(data)
            
        @self.sio.on('end_session')
        async def on_end_session(data):
            await self.handle_end_session(data)
            
    async def authenticate(self) -> bool:
        """Authenticate with backend and get JWT token"""
        try:
            response = requests.post(
                f"{self.config.backend_url}/api/auth/agent-token/",
                json={
                    "agent_id": self.config.agent_id,
                    "agent_secret": self.config.agent_secret,
                    "hostname": self.config.hostname,
                    "os": self.config.os_info,
                    "version": self.config.version
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                self.jwt_token = data.get('token')
                logger.info("Successfully authenticated with backend")
                return True
            else:
                logger.error(f"Authentication failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            return False
            
    async def connect_to_signalling(self):
        """Connect to signalling server with JWT authentication"""
        if not self.jwt_token:
            if not await self.authenticate():
                raise Exception("Failed to authenticate")
                
        try:
            await self.sio.connect(
                self.config.signalling_url,
                auth={'token': self.jwt_token},
                transports=['websocket']
            )
            logger.info("Connected to signalling server")
        except Exception as e:
            logger.error(f"Failed to connect to signalling server: {e}")
            raise
            
    async def register_agent(self):
        """Register agent with signalling server"""
        try:
            await self.sio.emit('message', {
                'type': 'register_agent',
                'agent_id': self.config.agent_id,
                'meta': {
                    'hostname': self.config.hostname,
                    'os': self.config.os_info,
                    'version': self.config.version,
                    'cpu_count': psutil.cpu_count(),
                    'memory_total': psutil.virtual_memory().total
                }
            })
            logger.info("Agent registered successfully")
        except Exception as e:
            logger.error(f"Failed to register agent: {e}")
            
    async def heartbeat_loop(self):
        """Send periodic heartbeats to maintain connection"""
        while self.connected:
            try:
                await self.sio.emit('message', {
                    'type': 'heartbeat',
                    'agent_id': self.config.agent_id,
                    'stats': {
                        'cpu_percent': psutil.cpu_percent(interval=1),
                        'memory_percent': psutil.virtual_memory().percent,
                        'disk_percent': psutil.disk_usage('/').percent
                    }
                })
                logger.debug("Heartbeat sent")
            except Exception as e:
                logger.error(f"Heartbeat error: {e}")
                
            await asyncio.sleep(self.config.heartbeat_interval)
            
    async def handle_incoming_connection(self, data):
        """Handle incoming connection request from viewer"""
        session_id = data.get('session_id')
        from_user = data.get('from')
        
        logger.info(f"Accepting connection from {from_user}, session: {session_id}")
        
        # In production, you might want to show a notification to the user
        # and ask for permission before accepting
        
        # For now, auto-accept
        # WebRTC connection will be established via offer/answer exchange
        
    async def handle_offer(self, data):
        """Handle WebRTC offer from viewer"""
        sdp = data.get('sdp')
        from_user = data.get('from')
        session_id = data.get('session_id')
        
        logger.info(f"Processing offer from {from_user}")
        
        ice_servers = await self.get_ice_servers()
        
        try:
            answer_sdp = await self.webrtc_handler.handle_offer(sdp, ice_servers)
            
            await self.sio.emit('answer', {
                'to': from_user,
                'sdp': answer_sdp,
                'session_id': session_id
            })
            
            logger.info("Sent WebRTC answer")
        except Exception as e:
            logger.error(f"Error handling offer: {e}")
            await self.sio.emit('error', {
                'to': from_user,
                'error': str(e)
            })
        
    async def handle_ice_candidate(self, data):
        """Handle ICE candidate from viewer"""
        candidate = data.get('candidate')
        from_user = data.get('from')
        
        logger.info(f"Received ICE candidate from {from_user}")
        
        try:
            await self.webrtc_handler.add_ice_candidate(candidate)
        except Exception as e:
            logger.error(f"Error adding ICE candidate: {e}")
            
    async def get_ice_servers(self) -> list:
        """Get TURN/STUN server credentials from backend"""
        try:
            response = requests.get(
                f"{self.config.backend_url}/api/accounts/turn-credentials/",
                headers={"Authorization": f"Bearer {self.jwt_token}"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('ice_servers', [])
            else:
                logger.warning("Failed to get TURN credentials, using defaults")
                return [{"urls": "stun:stun.l.google.com:19302"}]
        except Exception as e:
            logger.error(f"Error getting ICE servers: {e}")
            return [{"urls": "stun:stun.l.google.com:19302"}]
            
    async def handle_data_channel_message(self, message: str):
        """Handle messages from WebRTC data channel"""
        try:
            data = json.loads(message)
            msg_type = data.get("type")
            
            if msg_type == "control":
                # Remote control event
                result = await self.remote_control.handle_event(data)
                await self.webrtc_handler.send_data(json.dumps(result))
            elif msg_type == "file_request":
                # File transfer request
                result = await self.file_transfer.send_file(
                    data.get("file_path"),
                    data.get("file_id")
                )
                await self.webrtc_handler.send_data(json.dumps(result))
            else:
                logger.warning(f"Unknown data channel message type: {msg_type}")
        except Exception as e:
            logger.error(f"Error handling data channel message: {e}")
            
    async def handle_file_transfer(self, data):
        """Handle file transfer via Socket.IO"""
        action = data.get("action")
        
        if action == "receive_start":
            result = await self.file_transfer.receive_file(data)
        elif action == "receive_chunk":
            result = await self.file_transfer.receive_chunk(data)
        elif action == "receive_end":
            result = await self.file_transfer.finalize_receive(data.get("file_id"))
        elif action == "send_chunk":
            result = await self.file_transfer.read_chunk(
                data.get("file_id"),
                data.get("chunk_index")
            )
        else:
            result = {"success": False, "error": f"Unknown action: {action}"}
            
        await self.sio.emit('file_transfer_response', result)
        
    async def handle_file_progress(self, progress_data: dict):
        """Handle file transfer progress updates"""
        await self.sio.emit('file_progress', progress_data)
        
    async def handle_end_session(self, data):
        """Handle session end"""
        logger.info("Session ended by viewer")
        
        # Close WebRTC connection
        await self.webrtc_handler.close()
        
        await self.sio.emit('session_ended', {
            'agent_id': self.config.agent_id,
            'session_id': data.get('session_id')
        })
    
    def capture_screen(self):
        """Capture current screen"""
        try:
            screenshot = ImageGrab.grab()
            return screenshot
        except Exception as e:
            logger.error(f"Screen capture error: {e}")
            return None
            
    async def run(self):
        """Main run loop"""
        logger.info(f"Starting Remote Desktop Agent v{self.config.version}")
        logger.info(f"Agent ID: {self.config.agent_id}")
        logger.info(f"Hostname: {self.config.hostname}")
        logger.info(f"OS: {self.config.os_info}")
        
        try:
            await self.connect_to_signalling()
            await self.sio.wait()
        except KeyboardInterrupt:
            logger.info("Shutting down agent...")
        except Exception as e:
            logger.error(f"Agent error: {e}")
        finally:
            await self.sio.disconnect()
            logger.info("Agent stopped")

def load_config() -> AgentConfig:
    """Load agent configuration from environment or config file"""
    agent_id = os.getenv('AGENT_ID') or str(uuid.uuid4())
    
    return AgentConfig(
        signalling_url=os.getenv('SIGNALLING_URL', 'ws://localhost:3000'),
        backend_url=os.getenv('BACKEND_URL', 'http://localhost:8000'),
        agent_id=agent_id,
        agent_secret=os.getenv('AGENT_SECRET', 'change-me-in-production'),
        hostname=platform.node(),
        os_info=f"{platform.system()} {platform.release()}",
        version="1.0.0"
    )

async def main():
    """Main entry point"""
    config = load_config()
    agent = RemoteDesktopAgent(config)
    await agent.run()

if __name__ == '__main__':
    asyncio.run(main())
