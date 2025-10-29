# Remote Desktop Support System - Phase 2

Professional WebRTC-based remote desktop support system for managing ~100 PCs with secure signalling, authentication, and session tracking.

## Architecture Overview

\`\`\`
┌─────────────┐         WSS/HTTPS        ┌──────────────────┐         WSS          ┌──────────┐
│   Viewer    │ ◄────────────────────────► │   Signalling     │ ◄──────────────────► │  Agent   │
│  (React)    │   JWT Auth + WebRTC      │   Server         │   JWT Auth + SDP/ICE │ (Python) │
│             │                           │  (Node.js)       │                      │          │
└─────────────┘                           └────────┬─────────┘                      └──────────┘
                                                   │
                                          ┌────────┴────────┐
                                          │                 │
                                     ┌────▼────┐      ┌────▼────┐
                                     │ Django  │      │  coturn │
                                     │ Backend │      │  TURN   │
                                     └────┬────┘      └─────────┘
                                          │
                                    ┌─────┴──────┐
                                    │            │
                                ┌───▼───┐   ┌────▼────┐
                                │ Postgres│   │  Redis  │
                                └─────────┘   └─────────┘
\`\`\`

## Features

- **WebRTC Signalling**: Real-time SDP/ICE exchange for peer connections
- **JWT Authentication**: Ephemeral tokens (5-15 min) with RS256/HS256
- **Session Management**: PostgreSQL-backed tracking with detailed event logs
- **Agent Inventory**: Real-time status monitoring (online/offline)
- **TURN/STUN Support**: NAT traversal with coturn
- **Multi-Factor Auth**: TOTP-based 2FA for enhanced security
- **Scalable Architecture**: Redis pub/sub for horizontal scaling
- **Comprehensive Logging**: Winston + Django logging with severity levels

## Quick Start

### Prerequisites

- Docker 20.10+
- Docker Compose 2.0+
- 4GB RAM minimum
- 20GB disk space

### Installation

\`\`\`bash
# Clone repository
git clone <repository-url>
cd remote-desktop-system

# Configure environment
cp .env.example .env
# Edit .env with your values

# Build and start services
make build
make up

# Initialize database
make migrate
make seed  # Optional: add sample data

# Verify deployment
curl http://localhost:3000/health
curl http://localhost:8000/api/health/
\`\`\`

## Project Structure

\`\`\`
remote-desktop-system/
├── signalling/              # Node.js signalling server
│   ├── server.js           # Main server implementation
│   ├── package.json        # Dependencies
│   └── Dockerfile          # Container configuration
├── backend/                # Django REST API
│   ├── config/             # Django settings
│   ├── accounts/           # Authentication & JWT
│   ├── agents/             # Agent management
│   ├── sessions/           # Session tracking
│   └── Dockerfile          # Container configuration
├── scripts/                # Database SQL scripts
│   ├── 001_create_tables.sql
│   ├── 002_seed_data.sql
│   ├── 003_views_and_functions.sql
│   └── 004_indexes_optimization.sql
├── coturn/                 # TURN/STUN server
│   ├── turnserver.conf     # coturn configuration
│   └── Dockerfile          # Container configuration
├── nginx/                  # Reverse proxy
│   └── nginx.conf          # Nginx configuration
├── docker-compose.yml      # Production orchestration
├── docker-compose.dev.yml  # Development overrides
├── Makefile               # Convenience commands
└── README.md              # This file
\`\`\`

## Services

| Service | Port | Description |
|---------|------|-------------|
| Signalling | 3000 | WebSocket signalling server |
| Backend | 8000 | Django REST API |
| PostgreSQL | 5432 | Primary database |
| Redis | 6379 | Cache and pub/sub |
| coturn | 3478/5349 | TURN/STUN server |
| Nginx | 80/443 | Reverse proxy |

## API Documentation

### Authentication Endpoints

#### Login
\`\`\`http
POST /api/auth/login/
Content-Type: application/json

{
  "username": "user",
  "password": "pass",
  "mfa_code": "123456"  // Optional if MFA enabled
}

Response:
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": { ... }
}
\`\`\`

#### Issue Signalling Token
\`\`\`http
POST /api/auth/signalling-token/
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "role": "viewer"  // or "agent"
}

Response:
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "expires_in": 600,
  "token_type": "Bearer",
  "role": "viewer"
}
\`\`\`

### WebSocket Protocol

#### Connection
\`\`\`javascript
const socket = io('ws://localhost:3000', {
  auth: {
    token: 'eyJ0eXAiOiJKV1QiLCJhbGc...'
  }
});
\`\`\`

#### Messages

**Register Agent**
\`\`\`json
{
  "type": "register_agent",
  "agent_id": "uuid",
  "meta": {
    "hostname": "PC-001",
    "os": "Windows 11",
    "version": "1.0.0"
  }
}
\`\`\`

**Request Connection**
\`\`\`json
{
  "type": "request_connection",
  "agent_id": "uuid",
  "session_id": "optional"
}
\`\`\`

**WebRTC Offer**
\`\`\`json
{
  "type": "offer",
  "to": "agent-uuid",
  "sdp": "v=0\r\no=...",
  "session_id": "sess-123"
}
\`\`\`

**WebRTC Answer**
\`\`\`json
{
  "type": "answer",
  "to": "viewer-uuid",
  "sdp": "v=0\r\no=...",
  "session_id": "sess-123"
}
\`\`\`

**ICE Candidate**
\`\`\`json
{
  "type": "ice-candidate",
  "to": "peer-uuid",
  "candidate": {
    "candidate": "candidate:...",
    "sdpMLineIndex": 0,
    "sdpMid": "0"
  }
}
\`\`\`

## Development

### Local Development

\`\`\`bash
# Start in development mode (with hot-reload)
make dev

# View logs
make logs

# Run tests
make test

# Access database
make shell-db

# Access service shells
make shell-signalling
make shell-backend
\`\`\`

### Testing

#### Unit Tests

\`\`\`bash
# Signalling server tests
cd signalling
npm test

# Backend tests
cd backend
python manage.py test
\`\`\`

#### Integration Tests

See [TESTING.md](./TESTING.md) for comprehensive testing guide.

## Production Deployment

### Security Checklist

- [ ] Use RS256 with RSA key pair for JWT
- [ ] Store private keys in vault/HSM
- [ ] Enable HTTPS/TLS with valid certificates
- [ ] Configure CORS properly
- [ ] Enable MFA for all users
- [ ] Set strong SECRET_KEY values
- [ ] Use environment variables for secrets
- [ ] Enable rate limiting
- [ ] Configure secure session cookies
- [ ] Restrict database access
- [ ] Enable firewall rules
- [ ] Set up monitoring and alerting

### Deployment Steps

See [DEPLOYMENT.md](./DEPLOYMENT.md) for detailed deployment guide.

## Monitoring

### Health Checks

\`\`\`bash
# Signalling server
curl http://localhost:3000/health

# Backend API
curl http://localhost:8000/api/health/

# Database
docker-compose exec db pg_isready -U postgres
\`\`\`

### Metrics

\`\`\`bash
# Connection statistics
curl http://localhost:3000/stats

# Database statistics
docker-compose exec db psql -U postgres -d remote_desktop -c "SELECT * FROM get_session_stats(NOW() - INTERVAL '7 days', NOW());"
\`\`\`

## Troubleshooting

### Common Issues

**WebSocket Connection Fails**
- Verify JWT token is valid and not expired
- Check CORS configuration in backend
- Ensure firewall allows port 3000
- Review signalling server logs

**Database Connection Error**
- Verify PostgreSQL is running: \`docker-compose ps\`
- Check DATABASE_URL environment variable
- Ensure database migrations are applied

**TURN Server Not Working**
- Verify coturn is running: \`docker-compose ps coturn\`
- Check external IP configuration in turnserver.conf
- Test with STUN/TURN test tools

See [TROUBLESHOOTING.md](./TROUBLESHOOTING.md) for more details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see [LICENSE](./LICENSE) for details.

## Support

For issues and questions:
- GitHub Issues: <repository-url>/issues
- Documentation: <docs-url>
- Email: support@example.com
