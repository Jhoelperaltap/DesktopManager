"""
WebRTC Handler - Real WebRTC implementation using aiortc
"""

import asyncio
import logging
from typing import Optional, Callable
from aiortc import RTCPeerConnection, RTCSessionDescription, RTCIceCandidate
from aiortc import VideoStreamTrack, MediaStreamTrack
from aiortc.contrib.media import MediaBlackhole
import av
import mss
import numpy as np
from fractions import Fraction

logger = logging.getLogger(__name__)

class ScreenCaptureTrack(VideoStreamTrack):
    """
    Video track that captures screen content
    """
    kind = "video"
    
    def __init__(self, fps: int = 30, monitor: int = 0):
        super().__init__()
        self.fps = fps
        self.monitor = monitor
        self.sct = mss.mss()
        self._timestamp = 0
        self._start = None
        
    async def recv(self):
        """
        Capture and return next video frame
        """
        pts, time_base = await self.next_timestamp()
        
        # Capture screen
        monitor = self.sct.monitors[self.monitor + 1]  # 0 is all monitors
        screenshot = self.sct.grab(monitor)
        
        # Convert to numpy array
        img = np.array(screenshot)
        
        # Convert BGRA to RGB
        img = img[:, :, [2, 1, 0]]
        
        # Create video frame
        frame = av.VideoFrame.from_ndarray(img, format="rgb24")
        frame.pts = pts
        frame.time_base = time_base
        
        return frame
        
    async def next_timestamp(self):
        """
        Generate next timestamp for frame
        """
        if self._start is None:
            self._start = asyncio.get_event_loop().time()
            
        wait = self._start + (self._timestamp / self.fps) - asyncio.get_event_loop().time()
        if wait > 0:
            await asyncio.sleep(wait)
            
        self._timestamp += 1
        pts = self._timestamp
        time_base = Fraction(1, self.fps)
        
        return pts, time_base


class WebRTCHandler:
    """
    Handles WebRTC peer connection for agent
    """
    
    def __init__(self, 
                 on_data_channel: Optional[Callable] = None,
                 fps: int = 30,
                 monitor: int = 0):
        self.pc: Optional[RTCPeerConnection] = None
        self.on_data_channel = on_data_channel
        self.fps = fps
        self.monitor = monitor
        self.data_channel = None
        self.screen_track: Optional[ScreenCaptureTrack] = None
        
    async def create_peer_connection(self, ice_servers: list) -> RTCPeerConnection:
        """
        Create and configure RTCPeerConnection
        """
        configuration = {
            "iceServers": ice_servers
        }
        
        self.pc = RTCPeerConnection(configuration)
        
        # Setup event handlers
        @self.pc.on("connectionstatechange")
        async def on_connectionstatechange():
            logger.info(f"Connection state: {self.pc.connectionState}")
            if self.pc.connectionState == "failed":
                await self.pc.close()
                
        @self.pc.on("iceconnectionstatechange")
        async def on_iceconnectionstatechange():
            logger.info(f"ICE connection state: {self.pc.iceConnectionState}")
            
        @self.pc.on("icegatheringstatechange")
        async def on_icegatheringstatechange():
            logger.info(f"ICE gathering state: {self.pc.iceGatheringState}")
            
        @self.pc.on("datachannel")
        def on_datachannel(channel):
            logger.info(f"Data channel created: {channel.label}")
            self.data_channel = channel
            
            @channel.on("message")
            def on_message(message):
                if self.on_data_channel:
                    asyncio.create_task(self.on_data_channel(message))
                    
        return self.pc
        
    async def handle_offer(self, offer_sdp: str, ice_servers: list) -> str:
        """
        Handle WebRTC offer and create answer
        """
        # Create peer connection if not exists
        if not self.pc:
            await self.create_peer_connection(ice_servers)
            
        # Set remote description
        offer = RTCSessionDescription(sdp=offer_sdp, type="offer")
        await self.pc.setRemoteDescription(offer)
        
        # Add screen capture track
        self.screen_track = ScreenCaptureTrack(fps=self.fps, monitor=self.monitor)
        self.pc.addTrack(self.screen_track)
        
        # Create answer
        answer = await self.pc.createAnswer()
        await self.pc.setLocalDescription(answer)
        
        logger.info("Created WebRTC answer")
        return self.pc.localDescription.sdp
        
    async def add_ice_candidate(self, candidate_dict: dict):
        """
        Add ICE candidate to peer connection
        """
        if not self.pc:
            logger.warning("Cannot add ICE candidate: no peer connection")
            return
            
        try:
            candidate = RTCIceCandidate(
                sdpMid=candidate_dict.get("sdpMid"),
                sdpMLineIndex=candidate_dict.get("sdpMLineIndex"),
                candidate=candidate_dict.get("candidate")
            )
            await self.pc.addIceCandidate(candidate)
            logger.debug("Added ICE candidate")
        except Exception as e:
            logger.error(f"Error adding ICE candidate: {e}")
            
    async def send_data(self, data: str):
        """
        Send data through data channel
        """
        if self.data_channel and self.data_channel.readyState == "open":
            self.data_channel.send(data)
        else:
            logger.warning("Data channel not ready")
            
    async def close(self):
        """
        Close peer connection
        """
        if self.pc:
            await self.pc.close()
            self.pc = None
            logger.info("Closed peer connection")
            
    @property
    def connection_state(self) -> Optional[str]:
        """Get current connection state"""
        return self.pc.connectionState if self.pc else None
