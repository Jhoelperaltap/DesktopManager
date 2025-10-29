#!/bin/bash
# Health check script for coturn HA

set -e

# Check if turnserver process is running
if ! pgrep -x "turnserver" > /dev/null; then
    echo "ERROR: turnserver process not running"
    exit 1
fi

# Check if TURN port is listening
if ! nc -z localhost 3478; then
    echo "ERROR: TURN port 3478 not listening"
    exit 1
fi

# Check Prometheus metrics endpoint
if ! curl -sf http://localhost:9641/metrics > /dev/null; then
    echo "ERROR: Prometheus metrics endpoint not responding"
    exit 1
fi

# Check Redis connection (if configured)
if [ -n "$REDIS_HOST" ]; then
    if ! redis-cli -h "$REDIS_HOST" -p "${REDIS_PORT:-6379}" -a "${REDIS_PASSWORD:-redis}" ping > /dev/null 2>&1; then
        echo "WARNING: Redis connection failed"
        # Don't fail health check for Redis, just warn
    fi
fi

echo "OK: coturn is healthy"
exit 0
