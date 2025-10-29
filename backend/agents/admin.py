from django.contrib import admin
from .models import Agent, AgentMetadata


@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = ['hostname', 'agent_id', 'os', 'status', 'last_seen', 'department', 'is_online']
    list_filter = ['status', 'os', 'department', 'created_at']
    search_fields = ['hostname', 'agent_id', 'location', 'department']
    readonly_fields = ['agent_id', 'created_at', 'updated_at', 'is_online']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('agent_id', 'hostname', 'os', 'os_version', 'agent_version')
        }),
        ('Status', {
            'fields': ('status', 'last_seen', 'ip_address', 'is_online')
        }),
        ('System Information', {
            'fields': ('cpu_info', 'memory_total', 'disk_total', 'metadata')
        }),
        ('Organization', {
            'fields': ('department', 'location', 'tags')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(AgentMetadata)
class AgentMetadataAdmin(admin.ModelAdmin):
    list_display = ['agent', 'timestamp', 'cpu_usage', 'memory_used', 'disk_used']
    list_filter = ['timestamp', 'agent']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'
