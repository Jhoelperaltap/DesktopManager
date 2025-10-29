import pytest
import asyncio
from unittest.mock import Mock, patch, MagicMock
from agent import RemoteDesktopAgent


@pytest.mark.asyncio
class TestRemoteDesktopAgent:
    @pytest.fixture
    def agent(self):
        return RemoteDesktopAgent(
            backend_url='http://localhost:8000',
            signalling_url='http://localhost:3000',
            agent_id='test-agent-123'
        )

    async def test_agent_initialization(self, agent):
        assert agent.agent_id == 'test-agent-123'
        assert agent.backend_url == 'http://localhost:8000'
        assert not agent.connected

    @patch('socketio.AsyncClient')
    async def test_connect_to_signalling(self, mock_socket, agent):
        mock_socket.return_value.connect = AsyncMock()
        await agent.connect()
        mock_socket.return_value.connect.assert_called_once()

    async def test_register_agent(self, agent):
        with patch.object(agent.sio, 'emit') as mock_emit:
            await agent.register()
            mock_emit.assert_called_once()
            args = mock_emit.call_args[0]
            assert args[0] == 'register_agent'
            assert 'agent_id' in args[1]

    async def test_heartbeat(self, agent):
        with patch.object(agent.sio, 'emit') as mock_emit:
            await agent.send_heartbeat()
            mock_emit.assert_called_with('heartbeat', {'agent_id': agent.agent_id})


@pytest.mark.asyncio
class TestScreenCapture:
    async def test_capture_screen(self):
        from agent import capture_screen
        with patch('PIL.ImageGrab.grab') as mock_grab:
            mock_grab.return_value = Mock()
            result = capture_screen()
            assert result is not None
            mock_grab.assert_called_once()


class AsyncMock(MagicMock):
    async def __call__(self, *args, **kwargs):
        return super(AsyncMock, self).__call__(*args, **kwargs)
