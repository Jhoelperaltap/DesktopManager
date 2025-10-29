-- Remote Desktop Support System - Database Schema
-- PostgreSQL 15+

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Agents table: tracks all remote desktop agents
CREATE TABLE IF NOT EXISTS agents (
    id SERIAL PRIMARY KEY,
    agent_id UUID UNIQUE NOT NULL DEFAULT uuid_generate_v4(),
    hostname VARCHAR(255),
    os VARCHAR(100),
    version VARCHAR(50),
    status VARCHAR(20) NOT NULL DEFAULT 'offline' CHECK (status IN ('online', 'offline', 'maintenance')),
    last_seen TIMESTAMPTZ,
    ip_address INET,
    mac_address MACADDR,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Create index for faster lookups
CREATE INDEX idx_agents_agent_id ON agents(agent_id);
CREATE INDEX idx_agents_status ON agents(status);
CREATE INDEX idx_agents_last_seen ON agents(last_seen);

-- Sessions table: tracks support sessions between viewers and agents
CREATE TABLE IF NOT EXISTS sessions (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(100) UNIQUE NOT NULL,
    agent_id UUID NOT NULL,
    user_id UUID NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'active', 'finished', 'failed', 'cancelled')),
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ended_at TIMESTAMPTZ,
    duration_seconds INTEGER,
    viewer_ip INET,
    agent_ip INET,
    connection_type VARCHAR(20) CHECK (connection_type IN ('p2p', 'relay', 'mixed')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    FOREIGN KEY (agent_id) REFERENCES agents(agent_id) ON DELETE CASCADE
);

-- Create indexes for sessions
CREATE INDEX idx_sessions_session_id ON sessions(session_id);
CREATE INDEX idx_sessions_agent_id ON sessions(agent_id);
CREATE INDEX idx_sessions_user_id ON sessions(user_id);
CREATE INDEX idx_sessions_status ON sessions(status);
CREATE INDEX idx_sessions_started_at ON sessions(started_at);

-- Session events table: detailed logs of session activities
CREATE TABLE IF NOT EXISTS session_events (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(100) NOT NULL,
    ts TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    event_type VARCHAR(50) NOT NULL,
    details JSONB,
    severity VARCHAR(20) DEFAULT 'info' CHECK (severity IN ('debug', 'info', 'warning', 'error', 'critical')),
    FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
);

-- Create indexes for session events
CREATE INDEX idx_session_events_session_id ON session_events(session_id);
CREATE INDEX idx_session_events_ts ON session_events(ts);
CREATE INDEX idx_session_events_event_type ON session_events(event_type);
CREATE INDEX idx_session_events_details ON session_events USING GIN (details);

-- Agent metadata table: additional agent information
CREATE TABLE IF NOT EXISTS agent_metadata (
    id SERIAL PRIMARY KEY,
    agent_id UUID NOT NULL,
    key VARCHAR(100) NOT NULL,
    value TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    FOREIGN KEY (agent_id) REFERENCES agents(agent_id) ON DELETE CASCADE,
    UNIQUE(agent_id, key)
);

CREATE INDEX idx_agent_metadata_agent_id ON agent_metadata(agent_id);
CREATE INDEX idx_agent_metadata_key ON agent_metadata(key);

-- Connection logs table: track all connection attempts
CREATE TABLE IF NOT EXISTS connection_logs (
    id SERIAL PRIMARY KEY,
    agent_id UUID,
    user_id UUID,
    session_id VARCHAR(100),
    event_type VARCHAR(50) NOT NULL,
    success BOOLEAN NOT NULL DEFAULT false,
    error_message TEXT,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    FOREIGN KEY (agent_id) REFERENCES agents(agent_id) ON DELETE SET NULL
);

CREATE INDEX idx_connection_logs_agent_id ON connection_logs(agent_id);
CREATE INDEX idx_connection_logs_user_id ON connection_logs(user_id);
CREATE INDEX idx_connection_logs_created_at ON connection_logs(created_at);

-- Trigger to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_agents_updated_at BEFORE UPDATE ON agents
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_agent_metadata_updated_at BEFORE UPDATE ON agent_metadata
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Trigger to calculate session duration
CREATE OR REPLACE FUNCTION calculate_session_duration()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.ended_at IS NOT NULL AND NEW.started_at IS NOT NULL THEN
        NEW.duration_seconds = EXTRACT(EPOCH FROM (NEW.ended_at - NEW.started_at))::INTEGER;
    END IF;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER calculate_session_duration_trigger BEFORE UPDATE ON sessions
    FOR EACH ROW EXECUTE FUNCTION calculate_session_duration();

-- Comments for documentation
COMMENT ON TABLE agents IS 'Remote desktop agents inventory';
COMMENT ON TABLE sessions IS 'Support sessions between viewers and agents';
COMMENT ON TABLE session_events IS 'Detailed event logs for each session';
COMMENT ON TABLE agent_metadata IS 'Additional metadata for agents';
COMMENT ON TABLE connection_logs IS 'Audit log of all connection attempts';

COMMENT ON COLUMN agents.status IS 'Current agent status: online, offline, maintenance';
COMMENT ON COLUMN sessions.status IS 'Session status: pending, active, finished, failed, cancelled';
COMMENT ON COLUMN sessions.connection_type IS 'WebRTC connection type: p2p, relay, or mixed';
COMMENT ON COLUMN session_events.severity IS 'Event severity level for filtering and alerting';
