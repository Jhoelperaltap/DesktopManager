-- Useful views and functions for the Remote Desktop Support System

-- View: Active sessions with agent details
CREATE OR REPLACE VIEW active_sessions_view AS
SELECT 
    s.session_id,
    s.agent_id,
    s.user_id,
    s.status,
    s.started_at,
    EXTRACT(EPOCH FROM (NOW() - s.started_at))::INTEGER as duration_seconds,
    s.connection_type,
    a.hostname,
    a.os,
    a.ip_address as agent_ip,
    s.viewer_ip
FROM sessions s
JOIN agents a ON s.agent_id = a.agent_id
WHERE s.status IN ('pending', 'active')
ORDER BY s.started_at DESC;

-- View: Agent statistics
CREATE OR REPLACE VIEW agent_stats_view AS
SELECT 
    a.agent_id,
    a.hostname,
    a.os,
    a.status,
    a.last_seen,
    COUNT(DISTINCT s.session_id) as total_sessions,
    COUNT(DISTINCT CASE WHEN s.status = 'finished' THEN s.session_id END) as completed_sessions,
    COUNT(DISTINCT CASE WHEN s.status = 'failed' THEN s.session_id END) as failed_sessions,
    AVG(CASE WHEN s.duration_seconds IS NOT NULL THEN s.duration_seconds END)::INTEGER as avg_session_duration,
    MAX(s.started_at) as last_session_at
FROM agents a
LEFT JOIN sessions s ON a.agent_id = s.agent_id
GROUP BY a.agent_id, a.hostname, a.os, a.status, a.last_seen;

-- View: Session events summary
CREATE OR REPLACE VIEW session_events_summary AS
SELECT 
    s.session_id,
    s.agent_id,
    s.user_id,
    s.status,
    s.started_at,
    s.ended_at,
    COUNT(se.id) as event_count,
    COUNT(CASE WHEN se.severity = 'error' THEN 1 END) as error_count,
    COUNT(CASE WHEN se.severity = 'warning' THEN 1 END) as warning_count,
    jsonb_agg(
        jsonb_build_object(
            'event_type', se.event_type,
            'ts', se.ts,
            'severity', se.severity
        ) ORDER BY se.ts
    ) as events
FROM sessions s
LEFT JOIN session_events se ON s.session_id = se.session_id
GROUP BY s.session_id, s.agent_id, s.user_id, s.status, s.started_at, s.ended_at;

-- Function: Get agent uptime percentage
CREATE OR REPLACE FUNCTION get_agent_uptime(
    p_agent_id UUID,
    p_days INTEGER DEFAULT 7
)
RETURNS NUMERIC AS $$
DECLARE
    v_total_minutes NUMERIC;
    v_online_minutes NUMERIC;
BEGIN
    -- Calculate total minutes in period
    v_total_minutes := p_days * 24 * 60;
    
    -- Calculate online minutes (simplified - assumes continuous online periods)
    SELECT COALESCE(SUM(
        EXTRACT(EPOCH FROM (
            COALESCE(ended_at, NOW()) - started_at
        )) / 60
    ), 0)
    INTO v_online_minutes
    FROM sessions
    WHERE agent_id = p_agent_id
    AND started_at >= NOW() - (p_days || ' days')::INTERVAL
    AND status IN ('active', 'finished');
    
    -- Return percentage
    IF v_total_minutes > 0 THEN
        RETURN ROUND((v_online_minutes / v_total_minutes) * 100, 2);
    ELSE
        RETURN 0;
    END IF;
END;
$$ LANGUAGE plpgsql;

-- Function: Get session statistics for a time period
CREATE OR REPLACE FUNCTION get_session_stats(
    p_start_date TIMESTAMPTZ DEFAULT NOW() - INTERVAL '7 days',
    p_end_date TIMESTAMPTZ DEFAULT NOW()
)
RETURNS TABLE (
    total_sessions BIGINT,
    active_sessions BIGINT,
    completed_sessions BIGINT,
    failed_sessions BIGINT,
    avg_duration_minutes NUMERIC,
    p2p_connections BIGINT,
    relay_connections BIGINT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COUNT(*)::BIGINT as total_sessions,
        COUNT(CASE WHEN status = 'active' THEN 1 END)::BIGINT as active_sessions,
        COUNT(CASE WHEN status = 'finished' THEN 1 END)::BIGINT as completed_sessions,
        COUNT(CASE WHEN status = 'failed' THEN 1 END)::BIGINT as failed_sessions,
        ROUND(AVG(CASE WHEN duration_seconds IS NOT NULL THEN duration_seconds / 60.0 END), 2) as avg_duration_minutes,
        COUNT(CASE WHEN connection_type = 'p2p' THEN 1 END)::BIGINT as p2p_connections,
        COUNT(CASE WHEN connection_type = 'relay' THEN 1 END)::BIGINT as relay_connections
    FROM sessions
    WHERE started_at BETWEEN p_start_date AND p_end_date;
END;
$$ LANGUAGE plpgsql;

-- Function: Clean old session events (for maintenance)
CREATE OR REPLACE FUNCTION cleanup_old_session_events(
    p_days_to_keep INTEGER DEFAULT 90
)
RETURNS INTEGER AS $$
DECLARE
    v_deleted_count INTEGER;
BEGIN
    DELETE FROM session_events
    WHERE ts < NOW() - (p_days_to_keep || ' days')::INTERVAL;
    
    GET DIAGNOSTICS v_deleted_count = ROW_COUNT;
    
    RETURN v_deleted_count;
END;
$$ LANGUAGE plpgsql;

-- Function: Mark stale agents as offline
CREATE OR REPLACE FUNCTION mark_stale_agents_offline(
    p_timeout_minutes INTEGER DEFAULT 5
)
RETURNS INTEGER AS $$
DECLARE
    v_updated_count INTEGER;
BEGIN
    UPDATE agents
    SET status = 'offline'
    WHERE status = 'online'
    AND last_seen < NOW() - (p_timeout_minutes || ' minutes')::INTERVAL;
    
    GET DIAGNOSTICS v_updated_count = ROW_COUNT;
    
    RETURN v_updated_count;
END;
$$ LANGUAGE plpgsql;

-- Comments
COMMENT ON VIEW active_sessions_view IS 'Real-time view of active support sessions';
COMMENT ON VIEW agent_stats_view IS 'Aggregated statistics for each agent';
COMMENT ON VIEW session_events_summary IS 'Session events grouped by session';
COMMENT ON FUNCTION get_agent_uptime IS 'Calculate agent uptime percentage for a given period';
COMMENT ON FUNCTION get_session_stats IS 'Get aggregated session statistics for a time period';
COMMENT ON FUNCTION cleanup_old_session_events IS 'Remove old session events for database maintenance';
COMMENT ON FUNCTION mark_stale_agents_offline IS 'Mark agents as offline if they havent sent heartbeat';
