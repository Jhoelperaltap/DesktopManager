# Signalling Server - Remote Desktop Support System

WebRTC signalling server built with Node.js + Socket.IO for orchestrating peer-to-peer connections between viewers and agents.

## Features

- **WebRTC Signalling**: SDP/ICE exchange between viewer ↔ agent
- **JWT Authentication**: Ephemeral tokens with RS256/HS256
- **Session Management**: PostgreSQL-backed session tracking
- **Agent Inventory**: Real-time agent status (online/offline)
- **Redis Pub/Sub**: Scalable event broadcasting
- **Comprehensive Logging**: Winston-based structured logging
- **Health Checks**: `/health` and `/stats` endpoints

## Architecture

\`\`\`
┌─────────┐         WSS          ┌───────────────┐         WSS          ┌───────┐
│ Viewer  │ ◄──────────────────► │   Signalling  │ ◄──────────────────► │ Agent │
│ (React) │   JWT Auth + SDP/ICE │   Server      │   JWT Auth + SDP/ICE │(Python)│
└─────────┘                      │  (Node.js)    │                      └───────┘
                                 └───────┬───────┘
                                         │
                                    ┌────┴────┐
                                    │         │
                                ┌───▼───┐ ┌──▼──┐
                                │ Postgres│ │Redis│
                                └─────────┘ └─────┘
\`\`\`

## Installation

\`\`\`bash
cd signalling
npm install
cp .env.example .env
# Edit .env with your configuration
npm start
\`\`\`

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `PORT` | Server port | `3000` |
| `DATABASE_URL` | PostgreSQL connection string | Required |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379` |
| `JWT_SECRET` | Secret for HS256 (dev) | Required |
| `JWT_PUBLIC_KEY` | Public key for RS256 (prod) | Optional |
| `LOG_LEVEL` | Logging level | `info` |

## API Endpoints

### REST Endpoints

- `GET /health` - Health check
- `GET /stats` - Connection statistics
- `GET /whoami` - Validate JWT token

### WebSocket Events

#### Client → Server

- `register_agent` - Register agent with metadata
- `heartbeat` - Keep-alive ping
- `request_connection` - Viewer requests connection to agent
- `offer` - WebRTC SDP offer
- `answer` - WebRTC SDP answer
- `ice-candidate` - ICE candidate exchange
- `end_session` - Terminate session

#### Server → Client

- `registered` - Agent registration confirmation
- `heartbeat_ack` - Heartbeat acknowledgment
- `incoming_connection` - Notify agent of viewer request
- `connection_requested` - Confirm connection request
- `offer` - Forward SDP offer
- `answer` - Forward SDP answer
- `ice-candidate` - Forward ICE candidate
- `session_ended` - Session termination notification
- `agent_offline` - Requested agent is offline
- `error` - Error message

## Message Format

### register_agent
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

### request_connection
\`\`\`json
{
  "type": "request_connection",
  "agent_id": "uuid",
  "session_id": "optional-session-id"
}
\`\`\`

### offer/answer
\`\`\`json
{
  "type": "offer",
  "to": "agent-uuid",
  "sdp": "v=0\r\no=...",
  "session_id": "sess-123"
}
\`\`\`

### ice-candidate
\`\`\`json
{
  "type": "ice-candidate",
  "to": "peer-id",
  "candidate": {
    "candidate": "candidate:...",
    "sdpMLineIndex": 0,
    "sdpMid": "0"
  }
}
\`\`\`

## Database Schema

See `../scripts/001_create_tables.sql` for complete schema.

## Security

- **TLS/WSS**: Required in production
- **JWT Validation**: All connections authenticated
- **Rate Limiting**: Configurable per endpoint
- **Helmet.js**: Security headers
- **CORS**: Configurable origins

## Development

\`\`\`bash
npm run dev  # Start with nodemon
npm test     # Run tests
\`\`\`

## Production Deployment

See `../docker-compose.yml` for complete deployment configuration.

## License

MIT
