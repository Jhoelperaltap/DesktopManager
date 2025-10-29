-- Additional indexes for performance optimization
-- Remote Desktop Support System

-- Composite indexes for common queries
CREATE INDEX IF NOT EXISTS idx_sessions_agent_status ON sessions(agent_id, status);
CREATE INDEX IF NOT EXISTS idx_sessions_user_status ON sessions(user_id, status);
CREATE INDEX IF NOT EXISTS idx_sessions_started_status ON sessions(started_at DESC, status);

-- Partial indexes for active sessions (most frequently queried)
CREATE INDEX IF NOT EXISTS idx_sessions_active ON sessions(agent_id, started_at DESC) 
WHERE status IN ('pending', 'active');

-- Partial index for online agents
CREATE INDEX IF NOT EXISTS idx_agents_online ON agents(agent_id, last_seen DESC) 
WHERE status = 'online';

-- Index for session events by severity
CREATE INDEX IF NOT EXISTS idx_session_events_severity ON session_events(session_id, severity, ts DESC)
WHERE severity IN ('error', 'critical');

-- Index for connection logs by success
CREATE INDEX IF NOT EXISTS idx_connection_logs_failed ON connection_logs(agent_id, created_at DESC)
WHERE success = false;

-- GIN index for full-text search on agent metadata
CREATE INDEX IF NOT EXISTS idx_agent_metadata_value_gin ON agent_metadata USING GIN (to_tsvector('english', value));

-- Analyze tables for query planner
ANALYZE agents;
ANALYZE sessions;
ANALYZE session_events;
ANALYZE agent_metadata;
ANALYZE connection_logs;

-- Display index information
SELECT 
    schemaname,
    tablename,
    indexname,
    indexdef
FROM pg_indexes
WHERE schemaname = 'public'
ORDER BY tablename, indexname;
