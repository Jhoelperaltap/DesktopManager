-- Seed data for development and testing
-- Remote Desktop Support System

-- Insert sample agents
INSERT INTO agents (agent_id, hostname, os, version, status, last_seen, ip_address) VALUES
    ('550e8400-e29b-41d4-a716-446655440001', 'DESKTOP-PC001', 'Windows 11 Pro', '1.0.0', 'online', NOW(), '192.168.1.101'),
    ('550e8400-e29b-41d4-a716-446655440002', 'LAPTOP-DEV002', 'Windows 10 Pro', '1.0.0', 'online', NOW() - INTERVAL '5 minutes', '192.168.1.102'),
    ('550e8400-e29b-41d4-a716-446655440003', 'WORKSTATION-003', 'Windows 11 Enterprise', '1.0.0', 'offline', NOW() - INTERVAL '2 hours', '192.168.1.103'),
    ('550e8400-e29b-41d4-a716-446655440004', 'SERVER-PROD004', 'Windows Server 2022', '1.0.0', 'online', NOW(), '192.168.1.104'),
    ('550e8400-e29b-41d4-a716-446655440005', 'LAPTOP-SALES005', 'Windows 10 Home', '1.0.0', 'maintenance', NOW() - INTERVAL '1 day', '192.168.1.105')
ON CONFLICT (agent_id) DO NOTHING;

-- Insert agent metadata
INSERT INTO agent_metadata (agent_id, key, value) VALUES
    ('550e8400-e29b-41d4-a716-446655440001', 'department', 'IT'),
    ('550e8400-e29b-41d4-a716-446655440001', 'location', 'Building A - Floor 3'),
    ('550e8400-e29b-41d4-a716-446655440001', 'cpu', 'Intel Core i7-12700K'),
    ('550e8400-e29b-41d4-a716-446655440001', 'ram', '32GB'),
    ('550e8400-e29b-41d4-a716-446655440002', 'department', 'Development'),
    ('550e8400-e29b-41d4-a716-446655440002', 'location', 'Building B - Floor 2'),
    ('550e8400-e29b-41d4-a716-446655440003', 'department', 'Design'),
    ('550e8400-e29b-41d4-a716-446655440004', 'department', 'IT'),
    ('550e8400-e29b-41d4-a716-446655440004', 'location', 'Server Room'),
    ('550e8400-e29b-41d4-a716-446655440005', 'department', 'Sales')
ON CONFLICT (agent_id, key) DO NOTHING;

-- Insert sample sessions (historical data)
INSERT INTO sessions (session_id, agent_id, user_id, status, started_at, ended_at, connection_type, viewer_ip, agent_ip) VALUES
    ('sess-2024-001', '550e8400-e29b-41d4-a716-446655440001', '650e8400-e29b-41d4-a716-446655440001', 'finished', NOW() - INTERVAL '2 hours', NOW() - INTERVAL '1 hour 45 minutes', 'p2p', '192.168.1.50', '192.168.1.101'),
    ('sess-2024-002', '550e8400-e29b-41d4-a716-446655440002', '650e8400-e29b-41d4-a716-446655440001', 'finished', NOW() - INTERVAL '1 hour', NOW() - INTERVAL '30 minutes', 'relay', '192.168.1.50', '192.168.1.102'),
    ('sess-2024-003', '550e8400-e29b-41d4-a716-446655440001', '650e8400-e29b-41d4-a716-446655440002', 'active', NOW() - INTERVAL '15 minutes', NULL, 'p2p', '192.168.1.51', '192.168.1.101')
ON CONFLICT (session_id) DO NOTHING;

-- Insert sample session events
INSERT INTO session_events (session_id, event_type, details, severity) VALUES
    ('sess-2024-001', 'connection_requested', '{"viewer_id": "650e8400-e29b-41d4-a716-446655440001", "agent_id": "550e8400-e29b-41d4-a716-446655440001"}', 'info'),
    ('sess-2024-001', 'offer_sent', '{"from": "viewer"}', 'info'),
    ('sess-2024-001', 'answer_received', '{"from": "agent"}', 'info'),
    ('sess-2024-001', 'connection_established', '{"type": "p2p", "latency_ms": 45}', 'info'),
    ('sess-2024-001', 'session_ended', '{"ended_by": "viewer", "reason": "completed"}', 'info'),
    ('sess-2024-002', 'connection_requested', '{"viewer_id": "650e8400-e29b-41d4-a716-446655440001", "agent_id": "550e8400-e29b-41d4-a716-446655440002"}', 'info'),
    ('sess-2024-002', 'offer_sent', '{"from": "viewer"}', 'info'),
    ('sess-2024-002', 'answer_received', '{"from": "agent"}', 'info'),
    ('sess-2024-002', 'ice_failed', '{"reason": "p2p_blocked"}', 'warning'),
    ('sess-2024-002', 'turn_relay_used', '{"server": "turn.example.com"}', 'info'),
    ('sess-2024-002', 'connection_established', '{"type": "relay", "latency_ms": 120}', 'info'),
    ('sess-2024-002', 'session_ended', '{"ended_by": "viewer", "reason": "completed"}', 'info'),
    ('sess-2024-003', 'connection_requested', '{"viewer_id": "650e8400-e29b-41d4-a716-446655440002", "agent_id": "550e8400-e29b-41d4-a716-446655440001"}', 'info'),
    ('sess-2024-003', 'offer_sent', '{"from": "viewer"}', 'info'),
    ('sess-2024-003', 'answer_received', '{"from": "agent"}', 'info'),
    ('sess-2024-003', 'connection_established', '{"type": "p2p", "latency_ms": 38}', 'info');

-- Insert connection logs
INSERT INTO connection_logs (agent_id, user_id, session_id, event_type, success, ip_address) VALUES
    ('550e8400-e29b-41d4-a716-446655440001', '650e8400-e29b-41d4-a716-446655440001', 'sess-2024-001', 'connection_attempt', true, '192.168.1.50'),
    ('550e8400-e29b-41d4-a716-446655440002', '650e8400-e29b-41d4-a716-446655440001', 'sess-2024-002', 'connection_attempt', true, '192.168.1.50'),
    ('550e8400-e29b-41d4-a716-446655440003', '650e8400-e29b-41d4-a716-446655440001', NULL, 'connection_attempt', false, '192.168.1.50'),
    ('550e8400-e29b-41d4-a716-446655440001', '650e8400-e29b-41d4-a716-446655440002', 'sess-2024-003', 'connection_attempt', true, '192.168.1.51');

-- Display summary
SELECT 'Database seeded successfully!' as message;
SELECT COUNT(*) as agent_count FROM agents;
SELECT COUNT(*) as session_count FROM sessions;
SELECT COUNT(*) as event_count FROM session_events;
