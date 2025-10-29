# Database Scripts - Remote Desktop Support System

SQL scripts for PostgreSQL database setup, seeding, and maintenance.

## Execution Order

Run scripts in numerical order:

1. **001_create_tables.sql** - Create all tables, indexes, and triggers
2. **002_seed_data.sql** - Insert sample data for development/testing
3. **003_views_and_functions.sql** - Create views and utility functions
4. **004_indexes_optimization.sql** - Additional performance indexes

## Running Scripts

### Using psql

\`\`\`bash
# Connect to database
psql -U postgres -d remote_desktop

# Run scripts
\i scripts/001_create_tables.sql
\i scripts/002_seed_data.sql
\i scripts/003_views_and_functions.sql
\i scripts/004_indexes_optimization.sql
\`\`\`

### Using Docker

\`\`\`bash
# Copy scripts to container
docker cp scripts/ postgres-container:/tmp/

# Execute scripts
docker exec -i postgres-container psql -U postgres -d remote_desktop < /tmp/scripts/001_create_tables.sql
\`\`\`

### All at once

\`\`\`bash
cat scripts/*.sql | psql -U postgres -d remote_desktop
\`\`\`

## Database Schema

### Tables

- **agents** - Remote desktop agent inventory
- **sessions** - Support session tracking
- **session_events** - Detailed session event logs
- **agent_metadata** - Additional agent information
- **connection_logs** - Connection attempt audit log

### Views

- **active_sessions_view** - Real-time active sessions
- **agent_stats_view** - Agent statistics and metrics
- **session_events_summary** - Session events grouped by session

### Functions

- **get_agent_uptime(agent_id, days)** - Calculate uptime percentage
- **get_session_stats(start_date, end_date)** - Session statistics
- **cleanup_old_session_events(days_to_keep)** - Maintenance cleanup
- **mark_stale_agents_offline(timeout_minutes)** - Mark inactive agents

## Maintenance

### Clean old events (keep last 90 days)

\`\`\`sql
SELECT cleanup_old_session_events(90);
\`\`\`

### Mark stale agents offline (5 min timeout)

\`\`\`sql
SELECT mark_stale_agents_offline(5);
\`\`\`

### Get session statistics

\`\`\`sql
SELECT * FROM get_session_stats(NOW() - INTERVAL '7 days', NOW());
\`\`\`

### Check agent uptime

\`\`\`sql
SELECT get_agent_uptime('550e8400-e29b-41d4-a716-446655440001', 7);
\`\`\`

## Backup and Restore

### Backup

\`\`\`bash
pg_dump -U postgres remote_desktop > backup.sql
\`\`\`

### Restore

\`\`\`bash
psql -U postgres remote_desktop < backup.sql
\`\`\`

## Performance Monitoring

### Check table sizes

\`\`\`sql
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
\`\`\`

### Check index usage

\`\`\`sql
SELECT 
    schemaname,
    tablename,
    indexname,
    idx_scan as index_scans,
    idx_tup_read as tuples_read,
    idx_tup_fetch as tuples_fetched
FROM pg_stat_user_indexes
ORDER BY idx_scan DESC;
\`\`\`

## License

MIT
