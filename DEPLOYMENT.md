# Deployment Guide - Remote Desktop Support System

Complete guide for deploying the system using Docker.

## Prerequisites

- Docker 20.10+
- Docker Compose 2.0+
- 4GB RAM minimum
- 20GB disk space

## Quick Start

### 1. Clone and Configure

\`\`\`bash
git clone <repository-url>
cd remote-desktop-system
cp .env.example .env
# Edit .env with your configuration
\`\`\`

### 2. Build and Start

\`\`\`bash
make build
make up
\`\`\`

### 3. Initialize Database

\`\`\`bash
# Run migrations
make migrate

# Seed sample data (optional)
make seed
\`\`\`

### 4. Verify

\`\`\`bash
# Check service status
make ps

# View logs
make logs

# Test endpoints
curl http://localhost:3000/health
curl http://localhost:8000/api/health/
\`\`\`

## Services

| Service | Port | Description |
|---------|------|-------------|
| Signalling | 3000 | WebSocket signalling server |
| Backend | 8000 | Django REST API |
| PostgreSQL | 5432 | Database |
| Redis | 6379 | Cache and pub/sub |
| coturn | 3478/5349 | TURN/STUN server |
| Nginx | 80/443 | Reverse proxy |

## Production Deployment

### 1. Security Configuration

\`\`\`bash
# Generate strong secrets
openssl rand -base64 32  # For JWT_SECRET
openssl rand -base64 32  # For DJANGO_SECRET_KEY

# Generate RSA keys for RS256
openssl genrsa -out private_key.pem 4096
openssl rsa -in private_key.pem -pubout -out public_key.pem

# Convert to single-line for .env
awk 'NF {sub(/\r/, ""); printf "%s\\n",$0;}' private_key.pem
\`\`\`

### 2. Update .env

\`\`\`env
NODE_ENV=production
DEBUG=False
JWT_ALGORITHM=RS256
JWT_PRIVATE_KEY="-----BEGIN RSA PRIVATE KEY-----\n...\n-----END RSA PRIVATE KEY-----"
JWT_PUBLIC_KEY="-----BEGIN PUBLIC KEY-----\n...\n-----END PUBLIC KEY-----"
\`\`\`

### 3. SSL/TLS Certificates

\`\`\`bash
# Using Let's Encrypt
certbot certonly --standalone -d your-domain.com

# Copy certificates
cp /etc/letsencrypt/live/your-domain.com/fullchain.pem nginx/ssl/
cp /etc/letsencrypt/live/your-domain.com/privkey.pem nginx/ssl/

# Update nginx.conf to enable HTTPS
\`\`\`

### 4. Configure coturn

Edit \`coturn/turnserver.conf\`:

\`\`\`conf
external-ip=YOUR_PUBLIC_IP
cert=/etc/letsencrypt/live/yourdomain/fullchain.pem
pkey=/etc/letsencrypt/live/yourdomain/privkey.pem
\`\`\`

### 5. Deploy

\`\`\`bash
docker-compose up -d
\`\`\`

## Development Mode

\`\`\`bash
# Start with hot-reload
make dev

# Or manually
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up
\`\`\`

## Monitoring

### View Logs

\`\`\`bash
# All services
make logs

# Specific service
docker-compose logs -f signalling
docker-compose logs -f backend
\`\`\`

### Database Access

\`\`\`bash
make shell-db

# Or manually
docker-compose exec db psql -U postgres -d remote_desktop
\`\`\`

### Service Shell

\`\`\`bash
make shell-signalling
make shell-backend
\`\`\`

## Backup and Restore

### Backup Database

\`\`\`bash
docker-compose exec db pg_dump -U postgres remote_desktop > backup.sql
\`\`\`

### Restore Database

\`\`\`bash
docker-compose exec -T db psql -U postgres remote_desktop < backup.sql
\`\`\`

## Scaling

### Horizontal Scaling

\`\`\`bash
# Scale signalling servers
docker-compose up -d --scale signalling=3

# Requires Redis adapter for Socket.IO
\`\`\`

### Resource Limits

Edit \`docker-compose.yml\`:

\`\`\`yaml
deploy:
  resources:
    limits:
      cpus: '2'
      memory: 2G
    reservations:
      cpus: '1'
      memory: 1G
\`\`\`

## Troubleshooting

### Service Won't Start

\`\`\`bash
# Check logs
docker-compose logs <service-name>

# Check health
docker-compose ps
\`\`\`

### Database Connection Issues

\`\`\`bash
# Verify database is ready
docker-compose exec db pg_isready -U postgres

# Check connection from backend
docker-compose exec backend python manage.py dbshell
\`\`\`

### WebSocket Connection Fails

1. Check firewall allows port 3000
2. Verify JWT token is valid
3. Check CORS configuration
4. Review signalling logs

## Maintenance

### Update Services

\`\`\`bash
# Pull latest images
docker-compose pull

# Rebuild and restart
make build
make restart
\`\`\`

### Clean Old Data

\`\`\`bash
# Clean old session events (90 days)
docker-compose exec db psql -U postgres -d remote_desktop -c "SELECT cleanup_old_session_events(90);"

# Mark stale agents offline
docker-compose exec db psql -U postgres -d remote_desktop -c "SELECT mark_stale_agents_offline(5);"
\`\`\`

## License

MIT
