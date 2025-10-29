FROM haproxy:2.8-alpine

# Install additional tools
RUN apk add --no-cache \
    curl \
    bash

# Copy HAProxy configuration
COPY haproxy.cfg /usr/local/etc/haproxy/haproxy.cfg

# Expose ports
EXPOSE 3478 5349 8404 9641

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD curl -f http://localhost:8404/stats || exit 1

# Run HAProxy
CMD ["haproxy", "-f", "/usr/local/etc/haproxy/haproxy.cfg"]
