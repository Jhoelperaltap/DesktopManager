# Monitoring and Observability Guide

## Overview

This document describes the complete monitoring and observability stack for the Remote Desktop system.

## Architecture

\`\`\`
┌─────────────────────────────────────────────────────────────┐
│                     Monitoring Stack                         │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ Signalling│  │ Backend  │  │  Agent   │  │  coturn  │   │
│  │  Server  │  │  Django  │  │  Python  │  │  TURN    │   │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘   │
│       │             │              │             │          │
│       ├─────────────┴──────────────┴─────────────┤          │
│       │                                           │          │
│  ┌────▼────────┐  ┌──────────────┐  ┌───────────▼──────┐  │
│  │ Prometheus  │  │   Promtail   │  │     Jaeger       │  │
│  │  (Metrics)  │  │ (Log Collect)│  │    (Tracing)     │  │
│  └────┬────────┘  └──────┬───────┘  └───────┬──────────┘  │
│       │                  │                   │              │
│       │             ┌────▼─────┐            │              │
│       │             │   Loki   │            │              │
│       │             │  (Logs)  │            │              │
│       │             └────┬─────┘            │              │
│       │                  │                  │              │
│  ┌────▼──────────────────▼──────────────────▼──────────┐  │
│  │                    Grafana                           │  │
│  │         (Visualization & Dashboards)                 │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
└──────────────────────────────────────────────────────────────┘
\`\`\`

## Components

### 1. Prometheus (Metrics)

**Purpose:** Time-series database for metrics collection

**Port:** 9090

**Configuration:** `monitoring/prometheus.yml`

**Metrics Collected:**
- System metrics (CPU, memory, disk, network)
- Application metrics (HTTP requests, response times, errors)
- Business metrics (sessions, agents, connections)
- coturn metrics (bandwidth, allocations, errors)

**Retention:** 30 days

**Access:** http://localhost:9090

### 2. Grafana (Visualization)

**Purpose:** Dashboards and visualization platform

**Port:** 3001

**Configuration:** `monitoring/grafana/`

**Dashboards:**
1. **System Overview** - Infrastructure metrics
2. **Application Metrics** - API performance
3. **Remote Sessions** - Business metrics
4. **Agents Status** - Agent monitoring

**Default Credentials:**
- Username: `admin`
- Password: `admin` (change in production!)

**Access:** http://localhost:3001

### 3. Loki (Log Aggregation)

**Purpose:** Log aggregation and querying

**Port:** 3100

**Configuration:** `monitoring/loki/loki-config.yaml`

**Features:**
- Centralized log storage
- Label-based indexing
- 31-day retention
- Compression and compaction

**Access:** http://localhost:3100

### 4. Promtail (Log Collection)

**Purpose:** Log shipper for Loki

**Configuration:** `monitoring/promtail/promtail-config.yaml`

**Collects logs from:**
- Signalling server (`/var/log/signalling/*.log`)
- Backend Django (`/var/log/django/*.log`)
- coturn (`/var/log/coturn*/*.log`)
- Docker containers

**Features:**
- JSON parsing
- Label extraction
- Timestamp parsing
- Multi-line support

### 5. Jaeger (Distributed Tracing)

**Purpose:** Distributed tracing and performance analysis

**Ports:**
- UI: 16686
- Collector: 14268
- Agent: 6831 (UDP)

**Features:**
- Request tracing across services
- Performance bottleneck identification
- Dependency analysis
- Service map visualization

**Access:** http://localhost:16686

## Setup

### 1. Start Monitoring Stack

\`\`\`bash
# Start all services including monitoring
docker-compose up -d

# Verify services are running
docker-compose ps

# Check logs
docker-compose logs -f grafana prometheus loki jaeger
\`\`\`

### 2. Access Grafana

1. Open http://localhost:3001
2. Login with admin/admin
3. Change password on first login
4. Dashboards are pre-provisioned

### 3. Configure Data Sources

Data sources are automatically provisioned:
- Prometheus: http://prometheus:9090
- Loki: http://loki:3100
- Jaeger: http://jaeger:16686

### 4. Import Dashboards

Dashboards are automatically loaded from `monitoring/grafana/dashboards/`:
- system-dashboard.json
- application-dashboard.json
- sessions-dashboard.json
- agents-dashboard.json

## Usage

### Viewing Metrics

1. **System Metrics:**
   - Go to "System Overview" dashboard
   - View CPU, memory, disk, network usage
   - Set time range (last 1h, 6h, 24h, 7d)

2. **Application Metrics:**
   - Go to "Application Metrics" dashboard
   - View request rate, response time, error rate
   - Filter by service (signalling, backend)

3. **Session Metrics:**
   - Go to "Remote Sessions" dashboard
   - View active sessions, total sessions, duration
   - Monitor success rate

4. **Agent Metrics:**
   - Go to "Agents Status" dashboard
   - View online/offline agents
   - Monitor agent health and performance

### Querying Logs

1. **In Grafana:**
   - Go to Explore
   - Select "Loki" data source
   - Use LogQL queries:
     ```logql
     {job="signalling"} |= "error"
     {job="backend"} |= "session"
     {job="coturn"} |~ "allocation.*failed"
     \`\`\`

2. **Common Queries:**
   ```logql
   # All errors in last hour
   {job=~".+"} |= "error" | json

   # Signalling connection events
   {job="signalling"} |= "connection"

   # Backend authentication failures
   {job="backend"} |= "authentication" |= "failed"

   # coturn allocation errors
   {job="coturn"} |~ "allocation.*error"
   \`\`\`

### Distributed Tracing

1. **View Traces:**
   - Open http://localhost:16686
   - Select service (signalling-server, backend-api)
   - Search by operation, tags, or duration

2. **Analyze Performance:**
   - Click on a trace to see span details
   - Identify slow operations
   - View service dependencies

3. **Common Operations:**
   - `websocket_connection` - WebSocket lifecycle
   - `http_request` - HTTP API calls
   - `database_query` - Database operations
   - `redis_operation` - Redis operations

## Alerts

### Prometheus Alerts

Configured in `monitoring/alerts/`:

**System Alerts:**
- High CPU usage (>80%)
- High memory usage (>85%)
- Low disk space (<10%)
- High network errors

**Application Alerts:**
- High error rate (>5%)
- High response time (p95 >1s)
- Service down
- Database connection failures

**Business Alerts:**
- No active sessions for 1h
- High session failure rate (>10%)
- Agent offline for >5min

### Alert Notifications

Configure in Grafana:
1. Go to Alerting → Notification channels
2. Add channel (Email, Slack, PagerDuty, etc.)
3. Test notification
4. Link to alert rules

## Maintenance

### Log Retention

**Loki:**
- Retention: 31 days
- Automatic cleanup via compactor
- Configure in `loki-config.yaml`

**Prometheus:**
- Retention: 30 days
- Configure with `--storage.tsdb.retention.time`

### Backup

\`\`\`bash
# Backup Prometheus data
docker run --rm -v prometheus_data:/data -v $(pwd):/backup \
  alpine tar czf /backup/prometheus-backup.tar.gz /data

# Backup Grafana dashboards
docker run --rm -v grafana_data:/data -v $(pwd):/backup \
  alpine tar czf /backup/grafana-backup.tar.gz /data

# Backup Loki data
docker run --rm -v loki_data:/data -v $(pwd):/backup \
  alpine tar czf /backup/loki-backup.tar.gz /data
\`\`\`

### Restore

\`\`\`bash
# Restore Prometheus
docker run --rm -v prometheus_data:/data -v $(pwd):/backup \
  alpine sh -c "cd /data && tar xzf /backup/prometheus-backup.tar.gz --strip 1"

# Restore Grafana
docker run --rm -v grafana_data:/data -v $(pwd):/backup \
  alpine sh -c "cd /data && tar xzf /backup/grafana-backup.tar.gz --strip 1"

# Restore Loki
docker run --rm -v loki_data:/data -v $(pwd):/backup \
  alpine sh -c "cd /data && tar xzf /backup/loki-backup.tar.gz --strip 1"
\`\`\`

## Troubleshooting

### Prometheus Not Scraping

1. Check target status: http://localhost:9090/targets
2. Verify service is exposing metrics
3. Check network connectivity
4. Review prometheus logs:
   \`\`\`bash
   docker-compose logs prometheus
   \`\`\`

### Grafana Dashboard Not Loading

1. Check data source connection
2. Verify Prometheus is running
3. Check query syntax
4. Review Grafana logs:
   \`\`\`bash
   docker-compose logs grafana
   \`\`\`

### Loki Not Receiving Logs

1. Check Promtail status:
   \`\`\`bash
   docker-compose logs promtail
   \`\`\`
2. Verify log file paths
3. Check Loki ingestion:
   \`\`\`bash
   curl http://localhost:3100/ready
   \`\`\`

### Jaeger Not Showing Traces

1. Verify tracing is enabled in services
2. Check Jaeger collector:
   \`\`\`bash
   docker-compose logs jaeger
   \`\`\`
3. Verify agent can reach collector
4. Check sampling rate (should be >0)

## Performance Tuning

### Prometheus

\`\`\`yaml
# Increase retention
--storage.tsdb.retention.time=90d

# Increase memory
--storage.tsdb.max-block-duration=2h
\`\`\`

### Loki

\`\`\`yaml
# Increase ingestion rate
limits_config:
  ingestion_rate_mb: 20
  ingestion_burst_size_mb: 40
\`\`\`

### Grafana

\`\`\`ini
# Increase query timeout
[dataproxy]
timeout = 300
\`\`\`

## Best Practices

1. **Set up alerts** for critical metrics
2. **Review dashboards** regularly
3. **Monitor retention** and disk usage
4. **Backup data** regularly
5. **Use labels** effectively in logs
6. **Sample traces** appropriately (not 100%)
7. **Document custom metrics** and their meaning
8. **Set up notification channels** for alerts
9. **Test alert rules** before production
10. **Monitor the monitoring** (meta-monitoring)

## Production Checklist

- [ ] Change Grafana admin password
- [ ] Configure alert notifications
- [ ] Set up external storage for long-term retention
- [ ] Enable authentication for Prometheus
- [ ] Configure TLS for all services
- [ ] Set up backup automation
- [ ] Document custom dashboards
- [ ] Test disaster recovery procedures
- [ ] Monitor disk usage
- [ ] Set up log rotation

## References

- [Prometheus Documentation](https://prometheus.io/docs/)
- [Grafana Documentation](https://grafana.com/docs/)
- [Loki Documentation](https://grafana.com/docs/loki/)
- [Jaeger Documentation](https://www.jaegertracing.io/docs/)
- [Promtail Documentation](https://grafana.com/docs/loki/latest/clients/promtail/)
