import pytest
from sessions.models import Session, SessionEvent
from agents.models import Agent
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
class TestSessionModel:
    def setup_method(self):
        self.user = User.objects.create_user(username='testuser', password='pass')
        self.agent = Agent.objects.create(
            agent_id='test-agent-123',
            hostname='test-host'
        )

    def test_create_session(self):
        session = Session.objects.create(
            session_id='test-session-123',
            agent=self.agent,
            user=self.user,
            status='active'
        )
        assert session.session_id == 'test-session-123'
        assert session.status == 'active'
        assert session.agent == self.agent
        assert session.user == self.user

    def test_session_event_logging(self):
        session = Session.objects.create(
            session_id='test-session-456',
            agent=self.agent,
            user=self.user
        )
        event = SessionEvent.objects.create(
            session=session,
            event_type='connection_established',
            details={'ip': '192.168.1.1'}
        )
        assert event.session == session
        assert event.event_type == 'connection_established'
