# Operations Manual

## Daily Operations

### Health Checks

\`\`\`bash
# Check all services
make health

# Check specific service
docker-compose ps signalling
docker-compose logs --tail=100 signalling
\`\`\`

### Monitoring

- **Grafana Dashboard**: https://grafana.example.com
- **Prometheus**: https://prometheus.example.com
- **Logs**: https://kibana.example.com

### Key Metrics to Monitor

1. **System Health**
   - CPU usage < 80%
   - Memory usage < 85%
   - Disk space > 20%

2. **Application Health**
   - WebSocket connections
   - Active sessions
   - Error rates < 1%
   - Response time p95 < 2s

3. **Database Health**
   - Connection pool usage < 80%
   - Query performance
   - Replication lag < 1s

## Incident Response

### Service Down

\`\`\`bash
# Check service status
docker-compose ps

# View logs
docker-compose logs --tail=200 <service>

# Restart service
docker-compose restart <service>

# Full restart if needed
docker-compose down
docker-compose up -d
\`\`\`

### High CPU/Memory

\`\`\`bash
# Identify process
docker stats

# Scale service
docker-compose up -d --scale signalling=3

# Check for memory leaks
docker-compose exec signalling node --expose-gc server.js
\`\`\`

### Database Issues

\`\`\`bash
# Check connections
docker-compose exec db psql -U postgres -c "SELECT count(*) FROM pg_stat_activity;"

# Kill long-running queries
docker-compose exec db psql -U postgres -c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE state = 'active' AND query_start < NOW() - INTERVAL '5 minutes';"

# Vacuum database
docker-compose exec db psql -U postgres -d remote_desktop -c "VACUUM ANALYZE;"
\`\`\`

### WebSocket Connection Issues

\`\`\`bash
# Check signalling server
curl http://localhost:3000/health

# Check JWT tokens
curl -H "Authorization: Bearer <token>" http://localhost:3000/whoami

# Review connection logs
docker-compose logs --tail=500 signalling | grep "connect"
\`\`\`

## Backup and Recovery

### Daily Backups

\`\`\`bash
# Manual backup
./scripts/backup.sh

# Verify backup
ls -lh /backups/

# Test restore (on staging)
./scripts/restore.sh /backups/db_20250129_120000.dump.gz
\`\`\`

### Disaster Recovery

1. **Restore from backup**
   \`\`\`bash
   ./scripts/restore.sh /backups/latest.dump.gz
   \`\`\`

2. **Verify data integrity**
   \`\`\`bash
   docker-compose exec db psql -U postgres -d remote_desktop -c "SELECT COUNT(*) FROM agents;"
   \`\`\`

3. **Restart services**
   \`\`\`bash
   docker-compose restart
   \`\`\`

## Maintenance Windows

### Planned Maintenance

1. **Notify users** 24 hours in advance
2. **Create backup** before changes
3. **Enable maintenance mode**
   \`\`\`bash
   docker-compose exec nginx nginx -s reload
   \`\`\`
4. **Perform updates**
5. **Test functionality**
6. **Disable maintenance mode**

### Database Migrations

\`\`\`bash
# Backup first
./scripts/backup.sh

# Run migrations
docker-compose exec backend python manage.py migrate

# Verify
docker-compose exec backend python manage.py showmigrations
\`\`\`

### Certificate Renewal

\`\`\`bash
# Renew Let's Encrypt certificates
certbot renew

# Reload nginx
docker-compose exec nginx nginx -s reload
\`\`\`

## Security

### Rotate Secrets

\`\`\`bash
# Generate new JWT secret
openssl rand -base64 32

# Update .env file
# Restart services
docker-compose restart
\`\`\`

### Review Access Logs

\`\`\`bash
# Check failed login attempts
docker-compose logs backend | grep "login failed"

# Check suspicious activity
docker-compose logs signalling | grep "unauthorized"
\`\`\`

### Update Dependencies

\`\`\`bash
# Backend
cd backend
pip list --outdated
pip install -U <package>

# Signalling
cd signalling
npm outdated
npm update
\`\`\`

## Scaling

### Horizontal Scaling

\`\`\`bash
# Scale signalling servers
docker-compose up -d --scale signalling=3

# Scale backend workers
docker-compose up -d --scale backend=2
\`\`\`

### Vertical Scaling

Edit `docker-compose.yml`:

\`\`\`yaml
services:
  signalling:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
\`\`\`

## Troubleshooting

### Common Issues

1. **"Connection refused"**
   - Check service is running
   - Verify firewall rules
   - Check network connectivity

2. **"JWT token expired"**
   - Token lifetime is 15 minutes
   - User needs to re-authenticate
   - Check system time sync

3. **"Database connection error"**
   - Verify DATABASE_URL
   - Check PostgreSQL is running
   - Review connection pool settings

4. **"TURN server not working"**
   - Verify external IP configuration
   - Check firewall allows UDP 3478
   - Test with STUN/TURN checker

## Contact

- **On-call Engineer**: +1-XXX-XXX-XXXX
- **Slack Channel**: #remote-desktop-ops
- **Email**: ops@example.com
