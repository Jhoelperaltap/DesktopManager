from django.contrib import admin
from .models import Session, SessionEvent, ConnectionLog


class SessionEventInline(admin.TabularInline):
    model = SessionEvent
    extra = 0
    readonly_fields = ['timestamp', 'event_type', 'severity']
    can_delete = False


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = [
        'session_id', 'agent', 'user', 'status',
        'started_at', 'ended_at', 'duration', 'connection_type'
    ]
    list_filter = ['status', 'connection_type', 'started_at']
    search_fields = ['session_id', 'agent__hostname', 'user__username']
    readonly_fields = ['session_id', 'started_at', 'connected_at', 'ended_at', 'duration', 'created_at', 'updated_at']
    inlines = [SessionEventInline]
    
    fieldsets = (
        ('Session Information', {
            'fields': ('session_id', 'agent', 'user', 'status')
        }),
        ('Timestamps', {
            'fields': ('started_at', 'connected_at', 'ended_at', 'duration')
        }),
        ('Connection Details', {
            'fields': ('viewer_ip', 'agent_ip', 'connection_type')
        }),
        ('Quality Metrics', {
            'fields': ('avg_latency', 'packet_loss')
        }),
        ('Additional Information', {
            'fields': ('metadata', 'notes')
        }),
        ('System', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(SessionEvent)
class SessionEventAdmin(admin.ModelAdmin):
    list_display = ['session', 'timestamp', 'event_type', 'severity']
    list_filter = ['event_type', 'severity', 'timestamp']
    search_fields = ['session__session_id']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'


@admin.register(ConnectionLog)
class ConnectionLogAdmin(admin.ModelAdmin):
    list_display = ['session', 'timestamp', 'source_ip', 'connection_type', 'success']
    list_filter = ['success', 'connection_type', 'timestamp']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'
