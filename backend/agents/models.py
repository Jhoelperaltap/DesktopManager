from django.db import models
from django.utils import timezone
import uuid


class Agent(models.Model):
    """
    Represents a remote PC/device that can be connected to for support.
    """
    STATUS_CHOICES = [
        ('online', 'Online'),
        ('offline', 'Offline'),
        ('busy', 'Busy'),
        ('maintenance', 'Maintenance'),
    ]
    
    OS_CHOICES = [
        ('windows', 'Windows'),
        ('macos', 'macOS'),
        ('linux', 'Linux'),
        ('other', 'Other'),
    ]
    
    agent_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text="Unique identifier for the agent"
    )
    hostname = models.CharField(
        max_length=255,
        help_text="Computer hostname"
    )
    os = models.CharField(
        max_length=50,
        choices=OS_CHOICES,
        help_text="Operating system"
    )
    os_version = models.CharField(
        max_length=100,
        blank=True,
        help_text="OS version details"
    )
    agent_version = models.CharField(
        max_length=50,
        default='1.0.0',
        help_text="Agent software version"
    )
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        help_text="Last known IP address"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='offline',
        db_index=True
    )
    last_seen = models.DateTimeField(
        default=timezone.now,
        db_index=True,
        help_text="Last heartbeat timestamp"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Metadata
    cpu_info = models.JSONField(
        default=dict,
        blank=True,
        help_text="CPU information"
    )
    memory_total = models.BigIntegerField(
        null=True,
        blank=True,
        help_text="Total RAM in bytes"
    )
    disk_total = models.BigIntegerField(
        null=True,
        blank=True,
        help_text="Total disk space in bytes"
    )
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional metadata"
    )
    
    # Organization/grouping
    department = models.CharField(
        max_length=100,
        blank=True,
        help_text="Department or team"
    )
    location = models.CharField(
        max_length=200,
        blank=True,
        help_text="Physical location"
    )
    tags = models.JSONField(
        default=list,
        blank=True,
        help_text="Tags for categorization"
    )
    
    class Meta:
        db_table = 'agents'
        ordering = ['-last_seen']
        indexes = [
            models.Index(fields=['status', 'last_seen']),
            models.Index(fields=['hostname']),
            models.Index(fields=['department']),
        ]
    
    def __str__(self):
        return f"{self.hostname} ({self.agent_id})"
    
    @property
    def is_online(self):
        """Check if agent is considered online (heartbeat within last 2 minutes)"""
        if self.status != 'online':
            return False
        threshold = timezone.now() - timezone.timedelta(minutes=2)
        return self.last_seen >= threshold
    
    def update_heartbeat(self, metadata=None):
        """Update last_seen timestamp and optionally metadata"""
        self.last_seen = timezone.now()
        self.status = 'online'
        if metadata:
            self.metadata.update(metadata)
        self.save(update_fields=['last_seen', 'status', 'metadata', 'updated_at'])
    
    def mark_offline(self):
        """Mark agent as offline"""
        self.status = 'offline'
        self.save(update_fields=['status', 'updated_at'])


class AgentMetadata(models.Model):
    """
    Historical metadata snapshots for agents.
    """
    id = models.BigAutoField(primary_key=True)
    agent = models.ForeignKey(
        Agent,
        on_delete=models.CASCADE,
        related_name='metadata_history'
    )
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    
    # System metrics
    cpu_usage = models.FloatField(
        null=True,
        blank=True,
        help_text="CPU usage percentage"
    )
    memory_used = models.BigIntegerField(
        null=True,
        blank=True,
        help_text="Used RAM in bytes"
    )
    disk_used = models.BigIntegerField(
        null=True,
        blank=True,
        help_text="Used disk space in bytes"
    )
    
    # Network
    network_interfaces = models.JSONField(
        default=list,
        blank=True,
        help_text="Network interface details"
    )
    
    # Additional data
    data = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional snapshot data"
    )
    
    class Meta:
        db_table = 'agent_metadata'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['agent', '-timestamp']),
        ]
    
    def __str__(self):
        return f"{self.agent.hostname} - {self.timestamp}"
