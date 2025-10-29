import pytest
import asyncio
import socketio
import requests
from time import sleep


@pytest.mark.integration
class TestFullFlow:
    """Test complete viewer → signalling → agent flow"""
    
    @pytest.fixture
    def backend_url(self):
        return 'http://localhost:8001'
    
    @pytest.fixture
    def signalling_url(self):
        return 'http://localhost:3001'
    
    def test_user_authentication(self, backend_url):
        """Test user can authenticate with backend"""
        response = requests.post(
            f'{backend_url}/api/auth/login/',
            json={'username': 'testuser', 'password': 'testpass123'}
        )
        assert response.status_code == 200
        assert 'access' in response.json()
        assert 'refresh' in response.json()
    
    @pytest.mark.asyncio
    async def test_agent_registration(self, signalling_url):
        """Test agent can register with signalling server"""
        sio = socketio.AsyncClient()
        
        try:
            await sio.connect(signalling_url)
            
            registered = asyncio.Event()
            
            @sio.on('agent_registered')
            def on_registered(data):
                assert data['success'] is True
                registered.set()
            
            await sio.emit('register_agent', {
                'agent_id': 'test-agent-integration',
                'hostname': 'test-host',
                'os': 'Linux',
                'cpu_count': 4,
                'ram_total': 8192
            })
            
            await asyncio.wait_for(registered.wait(), timeout=5.0)
            
        finally:
            await sio.disconnect()
    
    @pytest.mark.asyncio
    async def test_webrtc_signaling(self, signalling_url):
        """Test WebRTC offer/answer exchange"""
        agent_sio = socketio.AsyncClient()
        viewer_sio = socketio.AsyncClient()
        
        try:
            await agent_sio.connect(signalling_url)
            await viewer_sio.connect(signalling_url)
            
            # Register agent
            await agent_sio.emit('register_agent', {
                'agent_id': 'test-agent-webrtc',
                'hostname': 'test-host'
            })
            
            await asyncio.sleep(1)
            
            # Viewer sends offer
            offer_received = asyncio.Event()
            
            @agent_sio.on('offer')
            def on_offer(data):
                assert 'offer' in data
                offer_received.set()
            
            await viewer_sio.emit('offer', {
                'agent_id': 'test-agent-webrtc',
                'offer': {
                    'type': 'offer',
                    'sdp': 'v=0\r\no=- 123 456 IN IP4 127.0.0.1\r\n...'
                }
            })
            
            await asyncio.wait_for(offer_received.wait(), timeout=5.0)
            
        finally:
            await agent_sio.disconnect()
            await viewer_sio.disconnect()
