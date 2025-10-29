from rest_framework import viewsets, status
from rest_framework.decorators import action, throttle_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.throttling import ScopedRateThrottle
from django.utils import timezone
from django.db.models import Q, Count
from django_ratelimit.decorators import ratelimit
from django.utils.decorators import method_decorator
from .models import Agent, AgentMetadata
from .serializers import (
    AgentSerializer, AgentListSerializer, AgentMetadataSerializer,
    AgentHeartbeatSerializer, AgentRegistrationSerializer
)


class AgentHeartbeatThrottle(ScopedRateThrottle):
    scope = 'agent_heartbeat'


@method_decorator(ratelimit(key='user', rate='100/m', method='GET'), name='list')
@method_decorator(ratelimit(key='user', rate='20/m', method='POST'), name='create')
class AgentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing agents (remote PCs).
    
    list: Get all agents with optional filtering
    retrieve: Get specific agent details
    create: Register a new agent
    update: Update agent information
    partial_update: Partially update agent
    destroy: Remove agent from system
    """
    queryset = Agent.objects.all()
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return AgentListSerializer
        elif self.action == 'heartbeat':
            return AgentHeartbeatSerializer
        elif self.action == 'register':
            return AgentRegistrationSerializer
        return AgentSerializer
    
    def get_queryset(self):
        queryset = Agent.objects.all()
        
        # Filter by status
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Filter by online status
        online_only = self.request.query_params.get('online')
        if online_only == 'true':
            threshold = timezone.now() - timezone.timedelta(minutes=2)
            queryset = queryset.filter(
                status='online',
                last_seen__gte=threshold
            )
        
        # Filter by department
        department = self.request.query_params.get('department')
        if department:
            queryset = queryset.filter(department=department)
        
        # Search by hostname
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(hostname__icontains=search) |
                Q(location__icontains=search) |
                Q(department__icontains=search)
            )
        
        return queryset
    
    @action(detail=False, methods=['post'])
    @ratelimit(key='user', rate='20/m', method='POST', block=True)
    def register(self, request):
        """
        Register a new agent or update existing one.
        POST /api/agents/register/
        """
        serializer = AgentRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Check if agent already exists by hostname
        hostname = serializer.validated_data['hostname']
        agent, created = Agent.objects.get_or_create(
            hostname=hostname,
            defaults={
                **serializer.validated_data,
                'status': 'online',
                'last_seen': timezone.now()
            }
        )
        
        if not created:
            # Update existing agent
            for key, value in serializer.validated_data.items():
                setattr(agent, key, value)
            agent.status = 'online'
            agent.last_seen = timezone.now()
            agent.save()
        
        return Response(
            AgentSerializer(agent).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['post'])
    @throttle_classes([AgentHeartbeatThrottle])
    @ratelimit(key='user', rate='120/m', method='POST', block=True)
    def heartbeat(self, request, pk=None):
        """
        Update agent heartbeat and metadata.
        POST /api/agents/{agent_id}/heartbeat/
        Rate limited to 120 requests per minute per user
        """
        agent = self.get_object()
        serializer = AgentHeartbeatSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Update heartbeat
        metadata = serializer.validated_data.get('metadata', {})
        agent.update_heartbeat(metadata)
        
        # Store metadata snapshot if metrics provided
        if any(k in serializer.validated_data for k in ['cpu_usage', 'memory_used', 'disk_used']):
            AgentMetadata.objects.create(
                agent=agent,
                cpu_usage=serializer.validated_data.get('cpu_usage'),
                memory_used=serializer.validated_data.get('memory_used'),
                disk_used=serializer.validated_data.get('disk_used'),
                network_interfaces=serializer.validated_data.get('network_interfaces', []),
                data=metadata
            )
        
        return Response({'status': 'ok', 'last_seen': agent.last_seen})
    
    @action(detail=True, methods=['post'])
    def mark_offline(self, request, pk=None):
        """
        Manually mark agent as offline.
        POST /api/agents/{agent_id}/mark_offline/
        """
        agent = self.get_object()
        agent.mark_offline()
        return Response({'status': 'offline'})
    
    @action(detail=True, methods=['get'])
    def metadata_history(self, request, pk=None):
        """
        Get metadata history for an agent.
        GET /api/agents/{agent_id}/metadata_history/?hours=24
        """
        agent = self.get_object()
        hours = int(request.query_params.get('hours', 24))
        threshold = timezone.now() - timezone.timedelta(hours=hours)
        
        metadata = AgentMetadata.objects.filter(
            agent=agent,
            timestamp__gte=threshold
        )
        
        serializer = AgentMetadataSerializer(metadata, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """
        Get agent statistics.
        GET /api/agents/stats/
        """
        threshold = timezone.now() - timezone.timedelta(minutes=2)
        
        stats = {
            'total': Agent.objects.count(),
            'online': Agent.objects.filter(
                status='online',
                last_seen__gte=threshold
            ).count(),
            'offline': Agent.objects.filter(
                Q(status='offline') | Q(last_seen__lt=threshold)
            ).count(),
            'by_os': dict(
                Agent.objects.values('os').annotate(count=Count('os')).values_list('os', 'count')
            ),
            'by_department': dict(
                Agent.objects.exclude(department='').values('department')
                .annotate(count=Count('department')).values_list('department', 'count')
            )
        }
        
        return Response(stats)
