import pytest
from agents.models import Agent
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
class TestAgentModel:
    def test_create_agent(self):
        agent = Agent.objects.create(
            agent_id='test-agent-123',
            hostname='test-host',
            os='Linux',
            cpu_count=4,
            ram_total=8192,
            status='online'
        )
        assert agent.agent_id == 'test-agent-123'
        assert agent.status == 'online'
        assert str(agent) == 'test-host (test-agent-123)'

    def test_agent_status_choices(self):
        agent = Agent.objects.create(
            agent_id='test-agent-456',
            hostname='test-host-2',
            status='offline'
        )
        assert agent.status in ['online', 'offline', 'error']

    def test_agent_last_seen_auto_update(self):
        agent = Agent.objects.create(
            agent_id='test-agent-789',
            hostname='test-host-3'
        )
        assert agent.last_seen is not None
