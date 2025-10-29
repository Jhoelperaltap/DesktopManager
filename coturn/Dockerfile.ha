FROM coturn/coturn:latest

# Install additional tools for HA
RUN apk add --no-cache \
    redis \
    curl \
    bash \
    jq

# Copy HA configuration
COPY turnserver-ha.conf /etc/coturn/turnserver.conf

# Copy health check script
COPY healthcheck.sh /usr/local/bin/healthcheck.sh
RUN chmod +x /usr/local/bin/healthcheck.sh

# Create certificates directory
RUN mkdir -p /etc/coturn/certs

# Expose ports
EXPOSE 3478 3479 5349 5350 9641

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
  CMD /usr/local/bin/healthcheck.sh

# Run coturn
CMD ["turnserver", "-c", "/etc/coturn/turnserver.conf", "--log-file=stdout"]
