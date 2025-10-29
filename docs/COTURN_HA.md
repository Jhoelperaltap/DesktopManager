# TURN Server High Availability Setup

## Overview

This document describes the high availability (HA) setup for the TURN/STUN servers using coturn with HAProxy load balancing.

## Architecture

\`\`\`
                    ┌─────────────┐
                    │   HAProxy   │
                    │ Load Balancer│
                    └──────┬──────┘
                           │
          ┌────────────────┼────────────────┐
          │                │                │
    ┌─────▼─────┐    ┌─────▼─────┐    ┌─────▼─────┐
    │  coturn1  │    │  coturn2  │    │  coturn3  │
    │ (Primary) │    │(Secondary)│    │  (Backup) │
    └─────┬─────┘    └─────┬─────┘    └─────┬─────┘
          │                │                │
          └────────────────┼────────────────┘
                           │
                    ┌──────▼──────┐
                    │    Redis    │
                    │ (Shared DB) │
                    └─────────────┘
\`\`\`

## Components

### 1. Multiple coturn Instances

- **coturn1**: Primary instance (ports 3478, 5349, 9641)
- **coturn2**: Secondary instance (ports 3479, 5350, 9642)
- **coturn3**: Backup instance (ports 3480, 5351, 9643)

All instances share state via Redis for:
- User database
- Statistics database
- Session information

### 2. HAProxy Load Balancer

HAProxy distributes traffic across coturn instances using:
- **Algorithm**: Least connections (leastconn)
- **Health checks**: TCP checks every 10 seconds
- **Failover**: Automatic with 3 failed checks
- **Backup server**: coturn3 only used when others fail

### 3. Redis Shared State

Redis provides:
- Shared user database (db 0)
- Shared statistics (db 1)
- Session synchronization
- Credential caching

## Configuration

### Environment Variables

\`\`\`bash
# Static secret for dynamic credentials
TURN_STATIC_SECRET=your-long-random-secret-here

# Realm for TURN authentication
TURN_REALM=remote-desktop.local

# External IPs (set to your public IPs)
COTURN1_EXTERNAL_IP=1.2.3.4
COTURN2_EXTERNAL_IP=1.2.3.5
COTURN3_EXTERNAL_IP=1.2.3.6

# Redis connection
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=your-redis-password
\`\`\`

### Dynamic Credentials

Generate TURN credentials dynamically using the static secret:

\`\`\`python
import hmac
import hashlib
import time
import base64

def generate_turn_credentials(username, secret, ttl=3600):
    timestamp = int(time.time()) + ttl
    username_with_timestamp = f"{timestamp}:{username}"
    
    password = base64.b64encode(
        hmac.new(
            secret.encode(),
            username_with_timestamp.encode(),
            hashlib.sha1
        ).digest()
    ).decode()
    
    return {
        'username': username_with_timestamp,
        'password': password,
        'ttl': ttl
    }

# Usage
creds = generate_turn_credentials('user123', 'your-static-secret')
print(creds)
\`\`\`

## Deployment

### Docker Compose

\`\`\`bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f coturn1 coturn2 coturn3 haproxy

# Restart a specific instance
docker-compose restart coturn1
\`\`\`

### Kubernetes (Optional)

For Kubernetes deployment, see `k8s/coturn-ha/` directory.

## Monitoring

### Prometheus Metrics

Each coturn instance exposes metrics on port 9641:

- `coturn_allocations_total`: Active allocations
- `coturn_traffic_peer_bytes_total`: Bandwidth usage
- `coturn_sessions_total`: Total sessions

HAProxy exposes metrics on port 8404:

- `haproxy_backend_up`: Backend health status
- `haproxy_backend_current_sessions`: Active sessions per backend

### Grafana Dashboards

Import the following dashboards:
- `monitoring/grafana/dashboards/coturn-ha.json`
- `monitoring/grafana/dashboards/haproxy.json`

### Alerts

Prometheus alerts are configured in `monitoring/alerts/coturn.yml`:

- **CoturnInstanceDown**: Instance unreachable for 2+ minutes
- **CoturnHighBandwidth**: Bandwidth > 100 MB/s for 5+ minutes
- **CoturnHighAllocations**: > 80 active allocations
- **AllCoturnInstancesDown**: All instances down (CRITICAL)

## Health Checks

### Manual Health Check

\`\`\`bash
# Check coturn1
docker exec remote-desktop-coturn1 /usr/local/bin/healthcheck.sh

# Check HAProxy stats
curl http://localhost:8404/stats
\`\`\`

### Automated Health Checks

Docker health checks run every 30 seconds:
- Process running
- Port listening
- Metrics endpoint responding
- Redis connection (warning only)

## Failover Testing

### Test Primary Failure

\`\`\`bash
# Stop primary instance
docker-compose stop coturn1

# Traffic should automatically route to coturn2
# Check HAProxy stats
curl http://localhost:8404/stats | grep turn_tcp_backend

# Restart primary
docker-compose start coturn1
\`\`\`

### Test Complete Failure

\`\`\`bash
# Stop all coturn instances
docker-compose stop coturn1 coturn2 coturn3

# Alert should fire: AllCoturnInstancesDown
# Check Prometheus alerts
curl http://localhost:9090/api/v1/alerts

# Restart all
docker-compose start coturn1 coturn2 coturn3
\`\`\`

## Bandwidth Monitoring

### Real-time Bandwidth

\`\`\`bash
# Monitor bandwidth on coturn1
docker exec remote-desktop-coturn1 sh -c 'watch -n 1 "cat /proc/net/dev | grep eth0"'
\`\`\`

### Prometheus Query

```promql
# Total bandwidth across all instances (bytes/sec)
sum(rate(coturn_traffic_peer_bytes_total[5m]))

# Bandwidth per instance
rate(coturn_traffic_peer_bytes_total[5m])

# Top 5 users by bandwidth
topk(5, rate(coturn_traffic_peer_bytes_total[5m]))
