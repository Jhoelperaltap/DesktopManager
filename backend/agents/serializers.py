from rest_framework import serializers
from .models import Agent, AgentMetadata


class AgentMetadataSerializer(serializers.ModelSerializer):
    class Meta:
        model = AgentMetadata
        fields = [
            'id', 'timestamp', 'cpu_usage', 'memory_used', 
            'disk_used', 'network_interfaces', 'data'
        ]
        read_only_fields = ['id', 'timestamp']


class AgentSerializer(serializers.ModelSerializer):
    is_online = serializers.BooleanField(read_only=True)
    uptime = serializers.SerializerMethodField()
    
    class Meta:
        model = Agent
        fields = [
            'agent_id', 'hostname', 'os', 'os_version', 'agent_version',
            'ip_address', 'status', 'last_seen', 'created_at', 'updated_at',
            'cpu_info', 'memory_total', 'disk_total', 'metadata',
            'department', 'location', 'tags', 'is_online', 'uptime'
        ]
        read_only_fields = ['agent_id', 'created_at', 'updated_at', 'last_seen']
    
    def get_uptime(self, obj):
        """Calculate uptime if online"""
        if not obj.is_online:
            return None
        # This would need to be tracked separately in production
        return None


class AgentListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list views"""
    is_online = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Agent
        fields = [
            'agent_id', 'hostname', 'os', 'status', 
            'last_seen', 'department', 'location', 'is_online'
        ]


class AgentHeartbeatSerializer(serializers.Serializer):
    """Serializer for heartbeat updates"""
    agent_id = serializers.UUIDField()
    metadata = serializers.JSONField(required=False)
    cpu_usage = serializers.FloatField(required=False)
    memory_used = serializers.IntegerField(required=False)
    disk_used = serializers.IntegerField(required=False)
    network_interfaces = serializers.JSONField(required=False)


class AgentRegistrationSerializer(serializers.Serializer):
    """Serializer for agent registration"""
    hostname = serializers.CharField(max_length=255)
    os = serializers.ChoiceField(choices=Agent.OS_CHOICES)
    os_version = serializers.CharField(max_length=100, required=False)
    agent_version = serializers.CharField(max_length=50, default='1.0.0')
    ip_address = serializers.IPAddressField(required=False)
    cpu_info = serializers.JSONField(required=False)
    memory_total = serializers.IntegerField(required=False)
    disk_total = serializers.IntegerField(required=False)
    department = serializers.CharField(max_length=100, required=False, allow_blank=True)
    location = serializers.CharField(max_length=200, required=False, allow_blank=True)
    tags = serializers.ListField(child=serializers.CharField(), required=False)
