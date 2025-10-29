from rest_framework import serializers
from .models import Session, SessionEvent, ConnectionLog
from agents.serializers import AgentListSerializer


class SessionEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = SessionEvent
        fields = ['id', 'timestamp', 'event_type', 'details', 'severity']
        read_only_fields = ['id', 'timestamp']


class ConnectionLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConnectionLog
        fields = [
            'id', 'timestamp', 'source_ip', 'destination_ip',
            'connection_type', 'success', 'error_message', 'metadata'
        ]
        read_only_fields = ['id', 'timestamp']


class SessionSerializer(serializers.ModelSerializer):
    agent_details = AgentListSerializer(source='agent', read_only=True)
    user_username = serializers.CharField(source='user.username', read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    duration_seconds = serializers.SerializerMethodField()
    
    class Meta:
        model = Session
        fields = [
            'session_id', 'agent', 'agent_details', 'user', 'user_username',
            'status', 'started_at', 'connected_at', 'ended_at', 'duration',
            'duration_seconds', 'viewer_ip', 'agent_ip', 'connection_type',
            'metadata', 'notes', 'avg_latency', 'packet_loss',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'session_id', 'started_at', 'connected_at', 'ended_at',
            'duration', 'created_at', 'updated_at'
        ]
    
    def get_duration_seconds(self, obj):
        if obj.duration:
            return obj.duration.total_seconds()
        return None


class SessionListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list views"""
    agent_hostname = serializers.CharField(source='agent.hostname', read_only=True)
    user_username = serializers.CharField(source='user.username', read_only=True)
    duration_seconds = serializers.SerializerMethodField()
    
    class Meta:
        model = Session
        fields = [
            'session_id', 'agent', 'agent_hostname', 'user', 'user_username',
            'status', 'started_at', 'ended_at', 'duration_seconds'
        ]
    
    def get_duration_seconds(self, obj):
        if obj.duration:
            return obj.duration.total_seconds()
        return None


class SessionCreateSerializer(serializers.Serializer):
    """Serializer for creating a new session"""
    agent_id = serializers.UUIDField()
    session_id = serializers.CharField(max_length=100, required=False)
    viewer_ip = serializers.IPAddressField(required=False)
    metadata = serializers.JSONField(required=False)


class SessionUpdateSerializer(serializers.Serializer):
    """Serializer for updating session details"""
    status = serializers.ChoiceField(choices=Session.STATUS_CHOICES, required=False)
    connection_type = serializers.CharField(max_length=20, required=False)
    agent_ip = serializers.IPAddressField(required=False)
    avg_latency = serializers.IntegerField(required=False)
    packet_loss = serializers.FloatField(required=False)
    notes = serializers.CharField(required=False, allow_blank=True)
    metadata = serializers.JSONField(required=False)
