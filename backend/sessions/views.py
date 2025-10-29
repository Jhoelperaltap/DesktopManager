from rest_framework import viewsets, status
from rest_framework.decorators import action, throttle_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.throttling import ScopedRateThrottle
from django.utils import timezone
from django.db.models import Q, Count, Avg, Sum
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django_ratelimit.decorators import ratelimit
from agents.models import Agent
from .models import Session, SessionEvent, ConnectionLog
from .serializers import (
    SessionSerializer, SessionListSerializer, SessionEventSerializer,
    ConnectionLogSerializer, SessionCreateSerializer, SessionUpdateSerializer
)
import uuid


class SessionCreateThrottle(ScopedRateThrottle):
    scope = 'session_create'


@method_decorator(ratelimit(key='user', rate='100/m', method='GET'), name='list')
@method_decorator(ratelimit(key='user', rate='10/m', method='POST'), name='create')
class SessionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing remote support sessions.
    
    list: Get all sessions with optional filtering
    retrieve: Get specific session details
    create: Create a new session
    update: Update session information
    destroy: Delete session (admin only)
    """
    queryset = Session.objects.select_related('agent', 'user').all()
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return SessionListSerializer
        elif self.action == 'create':
            return SessionCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return SessionUpdateSerializer
        return SessionSerializer
    
    def get_queryset(self):
        queryset = Session.objects.select_related('agent', 'user').all()
        
        # Filter by status
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Filter by agent
        agent_id = self.request.query_params.get('agent_id')
        if agent_id:
            queryset = queryset.filter(agent__agent_id=agent_id)
        
        # Filter by user
        user_id = self.request.query_params.get('user_id')
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        
        # Filter by date range
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        if start_date:
            queryset = queryset.filter(started_at__gte=start_date)
        if end_date:
            queryset = queryset.filter(started_at__lte=end_date)
        
        # Active sessions only
        active_only = self.request.query_params.get('active')
        if active_only == 'true':
            queryset = queryset.filter(status='active')
        
        return queryset
    
    @throttle_classes([SessionCreateThrottle])
    def create(self, request):
        """
        Create a new session.
        POST /api/sessions/
        Rate limited to 10 requests per minute per user
        """
        serializer = SessionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        agent = get_object_or_404(Agent, agent_id=serializer.validated_data['agent_id'])
        
        # Generate session ID if not provided
        session_id = serializer.validated_data.get('session_id', f"sess-{uuid.uuid4().hex[:12]}")
        
        # Create session
        session = Session.objects.create(
            session_id=session_id,
            agent=agent,
            user=request.user,
            viewer_ip=serializer.validated_data.get('viewer_ip'),
            metadata=serializer.validated_data.get('metadata', {}),
            status='pending'
        )
        
        # Log event
        SessionEvent.objects.create(
            session=session,
            event_type='connection_requested',
            details={'requested_by': request.user.username},
            severity='info'
        )
        
        return Response(
            SessionSerializer(session).data,
            status=status.HTTP_201_CREATED
        )
    
    def update(self, request, pk=None):
        """Update session details"""
        session = self.get_object()
        serializer = SessionUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        for key, value in serializer.validated_data.items():
            setattr(session, key, value)
        
        session.save()
        
        return Response(SessionSerializer(session).data)
    
    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """
        Mark session as active (connection established).
        POST /api/sessions/{session_id}/start/
        """
        session = self.get_object()
        
        if session.status != 'pending':
            return Response(
                {'error': 'Session must be in pending state'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        session.start()
        
        # Log event
        SessionEvent.objects.create(
            session=session,
            event_type='connection_established',
            details={'connected_at': session.connected_at.isoformat()},
            severity='info'
        )
        
        return Response(SessionSerializer(session).data)
    
    @action(detail=True, methods=['post'])
    def end(self, request, pk=None):
        """
        End the session.
        POST /api/sessions/{session_id}/end/
        Body: { "status": "finished" } (optional)
        """
        session = self.get_object()
        
        end_status = request.data.get('status', 'finished')
        if end_status not in ['finished', 'failed', 'cancelled']:
            end_status = 'finished'
        
        session.end(status=end_status)
        
        # Log event
        SessionEvent.objects.create(
            session=session,
            event_type='connection_failed' if end_status == 'failed' else 'info',
            details={
                'ended_at': session.ended_at.isoformat(),
                'duration_seconds': session.duration.total_seconds() if session.duration else 0
            },
            severity='error' if end_status == 'failed' else 'info'
        )
        
        return Response(SessionSerializer(session).data)
    
    @action(detail=True, methods=['get'])
    def events(self, request, pk=None):
        """
        Get events for a session.
        GET /api/sessions/{session_id}/events/
        """
        session = self.get_object()
        events = session.events.all()
        
        # Filter by event type
        event_type = request.query_params.get('event_type')
        if event_type:
            events = events.filter(event_type=event_type)
        
        # Filter by severity
        severity = request.query_params.get('severity')
        if severity:
            events = events.filter(severity=severity)
        
        serializer = SessionEventSerializer(events, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    @ratelimit(key='user', rate='60/m', method='POST', block=True)
    def log_event(self, request, pk=None):
        """
        Log an event for a session.
        POST /api/sessions/{session_id}/log_event/
        Body: { "event_type": "...", "details": {...}, "severity": "info" }
        Rate limited to 60 requests per minute per user
        """
        session = self.get_object()
        
        event = SessionEvent.objects.create(
            session=session,
            event_type=request.data.get('event_type', 'info'),
            details=request.data.get('details', {}),
            severity=request.data.get('severity', 'info')
        )
        
        return Response(SessionEventSerializer(event).data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """
        Get session statistics.
        GET /api/sessions/stats/?days=7
        """
        days = int(request.query_params.get('days', 7))
        threshold = timezone.now() - timezone.timedelta(days=days)
        
        sessions = Session.objects.filter(started_at__gte=threshold)
        
        stats = {
            'total': sessions.count(),
            'active': sessions.filter(status='active').count(),
            'finished': sessions.filter(status='finished').count(),
            'failed': sessions.filter(status='failed').count(),
            'avg_duration_seconds': sessions.filter(
                duration__isnull=False
            ).aggregate(Avg('duration'))['duration__avg'],
            'by_status': dict(
                sessions.values('status').annotate(count=Count('status')).values_list('status', 'count')
            ),
            'by_connection_type': dict(
                sessions.exclude(connection_type='').values('connection_type')
                .annotate(count=Count('connection_type')).values_list('connection_type', 'count')
            )
        }
        
        return Response(stats)
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        """
        Get all active sessions.
        GET /api/sessions/active/
        """
        active_sessions = Session.objects.filter(status='active').select_related('agent', 'user')
        serializer = SessionSerializer(active_sessions, many=True)
        return Response(serializer.data)
