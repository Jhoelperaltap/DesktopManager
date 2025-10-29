from django.db import models
from django.conf import settings
from django.utils import timezone
from agents.models import Agent
import uuid


class Session(models.Model):
    """
    Represents a remote support session between a technician and an agent.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('active', 'Active'),
        ('finished', 'Finished'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]
    
    session_id = models.CharField(
        max_length=100,
        unique=True,
        db_index=True,
        help_text="Unique session identifier"
    )
    agent = models.ForeignKey(
        Agent,
        on_delete=models.CASCADE,
        related_name='sessions',
        help_text="Remote agent being connected to"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='sessions',
        help_text="Technician/viewer who initiated the session"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        db_index=True
    )
    
    # Timestamps
    started_at = models.DateTimeField(
        default=timezone.now,
        db_index=True,
        help_text="When session was initiated"
    )
    connected_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When WebRTC connection was established"
    )
    ended_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When session ended"
    )
    duration = models.DurationField(
        null=True,
        blank=True,
        help_text="Total session duration"
    )
    
    # Connection details
    viewer_ip = models.GenericIPAddressField(
        null=True,
        blank=True,
        help_text="Viewer's IP address"
    )
    agent_ip = models.GenericIPAddressField(
        null=True,
        blank=True,
        help_text="Agent's IP address"
    )
    connection_type = models.CharField(
        max_length=20,
        blank=True,
        help_text="P2P, TURN, or STUN"
    )
    
    # Session metadata
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional session metadata"
    )
    notes = models.TextField(
        blank=True,
        help_text="Session notes or comments"
    )
    
    # Quality metrics
    avg_latency = models.IntegerField(
        null=True,
        blank=True,
        help_text="Average latency in ms"
    )
    packet_loss = models.FloatField(
        null=True,
        blank=True,
        help_text="Packet loss percentage"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'sessions'
        ordering = ['-started_at']
        indexes = [
            models.Index(fields=['status', '-started_at']),
            models.Index(fields=['agent', '-started_at']),
            models.Index(fields=['user', '-started_at']),
        ]
    
    def __str__(self):
        return f"Session {self.session_id} - {self.agent.hostname}"
    
    def start(self):
        """Mark session as active"""
        self.status = 'active'
        self.connected_at = timezone.now()
        self.save(update_fields=['status', 'connected_at', 'updated_at'])
    
    def end(self, status='finished'):
        """End the session"""
        self.status = status
        self.ended_at = timezone.now()
        if self.connected_at:
            self.duration = self.ended_at - self.connected_at
        self.save(update_fields=['status', 'ended_at', 'duration', 'updated_at'])
    
    @property
    def is_active(self):
        return self.status == 'active'


class SessionEvent(models.Model):
    """
    Logs events that occur during a session.
    """
    EVENT_TYPES = [
        ('connection_requested', 'Connection Requested'),
        ('connection_established', 'Connection Established'),
        ('connection_failed', 'Connection Failed'),
        ('ice_candidate', 'ICE Candidate'),
        ('offer_sent', 'Offer Sent'),
        ('answer_received', 'Answer Received'),
        ('data_channel_open', 'Data Channel Open'),
        ('screen_share_started', 'Screen Share Started'),
        ('screen_share_stopped', 'Screen Share Stopped'),
        ('file_transfer', 'File Transfer'),
        ('chat_message', 'Chat Message'),
        ('error', 'Error'),
        ('warning', 'Warning'),
        ('info', 'Info'),
    ]
    
    id = models.BigAutoField(primary_key=True)
    session = models.ForeignKey(
        Session,
        on_delete=models.CASCADE,
        related_name='events'
    )
    timestamp = models.DateTimeField(
        auto_now_add=True,
        db_index=True
    )
    event_type = models.CharField(
        max_length=50,
        choices=EVENT_TYPES,
        db_index=True
    )
    details = models.JSONField(
        default=dict,
        blank=True,
        help_text="Event details and metadata"
    )
    severity = models.CharField(
        max_length=20,
        default='info',
        choices=[
            ('debug', 'Debug'),
            ('info', 'Info'),
            ('warning', 'Warning'),
            ('error', 'Error'),
            ('critical', 'Critical'),
        ]
    )
    
    class Meta:
        db_table = 'session_events'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['session', '-timestamp']),
            models.Index(fields=['event_type', '-timestamp']),
        ]
    
    def __str__(self):
        return f"{self.event_type} - {self.timestamp}"


class ConnectionLog(models.Model):
    """
    Detailed connection logs for auditing and troubleshooting.
    """
    id = models.BigAutoField(primary_key=True)
    session = models.ForeignKey(
        Session,
        on_delete=models.CASCADE,
        related_name='connection_logs',
        null=True,
        blank=True
    )
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    
    # Connection details
    source_ip = models.GenericIPAddressField()
    destination_ip = models.GenericIPAddressField(null=True, blank=True)
    connection_type = models.CharField(max_length=50)
    
    # WebRTC details
    ice_candidates = models.JSONField(default=list, blank=True)
    sdp_offer = models.TextField(blank=True)
    sdp_answer = models.TextField(blank=True)
    
    # Status
    success = models.BooleanField(default=False)
    error_message = models.TextField(blank=True)
    
    # Metadata
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'connection_logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['-timestamp']),
            models.Index(fields=['session', '-timestamp']),
        ]
