# API Reference - Remote Desktop Support System

Complete API documentation for Phase 2.

## Base URLs

- **Backend API**: \`http://localhost:8000/api\`
- **Signalling Server**: \`http://localhost:3000\`
- **WebSocket**: \`ws://localhost:3000/socket.io\`

## Authentication

All API requests require authentication using JWT tokens.

### Headers

\`\`\`
Authorization: Bearer <access_token>
Content-Type: application/json
\`\`\`

## Backend API Endpoints

### Authentication

#### POST /api/auth/login/

Login with username and password.

**Request:**
\`\`\`json
{
  "username": "string",
  "password": "string",
  "mfa_code": "string"  // Optional, required if MFA enabled
}
\`\`\`

**Response (200):**
\`\`\`json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": "uuid",
    "username": "string",
    "email": "string",
    "first_name": "string",
    "last_name": "string"
  }
}
\`\`\`

**Errors:**
- 400: Missing credentials
- 401: Invalid credentials
- 403: MFA code required

---

#### POST /api/auth/token/refresh/

Refresh access token.

**Request:**
\`\`\`json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
\`\`\`

**Response (200):**
\`\`\`json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
\`\`\`

---

#### POST /api/auth/signalling-token/

Issue ephemeral token for signalling server.

**Request:**
\`\`\`json
{
  "role": "viewer",  // or "agent", "support"
  "agent_id": "uuid"  // Optional, for agent role
}
\`\`\`

**Response (200):**
\`\`\`json
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "expires_in": 600,
  "token_type": "Bearer",
  "role": "viewer"
}
\`\`\`

---

#### POST /api/auth/agent-token/

Issue token for agent registration.

**Request:**
\`\`\`json
{
  "agent_id": "uuid",
  "hostname": "string",
  "os": "string",
  "version": "string"
}
\`\`\`

**Response (200):**
\`\`\`json
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "agent_id": "uuid",
  "expires_in": 600,
  "token_type": "Bearer"
}
\`\`\`

---

### MFA Management

#### POST /api/auth/mfa/setup/

Setup MFA for current user.

**Response (200):**
\`\`\`json
{
  "secret": "BASE32SECRET",
  "qr_code": "data:image/png;base64,...",
  "provisioning_uri": "otpauth://totp/..."
}
\`\`\`

---

#### POST /api/auth/mfa/verify/

Verify and activate MFA.

**Request:**
\`\`\`json
{
  "code": "123456"
}
\`\`\`

**Response (200):**
\`\`\`json
{
  "success": true,
  "message": "MFA enabled successfully"
}
\`\`\`

---

#### GET /api/auth/profile/

Get current user profile.

**Response (200):**
\`\`\`json
{
  "user": {
    "id": "uuid",
    "username": "string",
    "email": "string",
    "first_name": "string",
    "last_name": "string",
    "phone": "string",
    "department": "string"
  },
  "mfa_enabled": true,
  "permissions": ["perm1", "perm2"]
}
\`\`\`

---

## Signalling Server API

### REST Endpoints

#### GET /health

Health check endpoint.

**Response (200):**
\`\`\`json
{
  "ok": true,
  "timestamp": "2024-01-15T10:30:00Z",
  "connections": {
    "agents": 45,
    "viewers": 12
  }
}
\`\`\`

---

#### GET /stats

Connection statistics.

**Response (200):**
\`\`\`json
{
  "agents_online": 45,
  "viewers_connected": 12,
  "total_connections": 57,
  "uptime": 86400
}
\`\`\`

---

#### GET /whoami

Validate JWT token.

**Headers:**
\`\`\`
Authorization: Bearer <token>
\`\`\`

**Response (200):**
\`\`\`json
{
  "ok": true,
  "payload": {
    "sub": "uuid",
    "role": "viewer",
    "exp": 1705318200
  }
}
\`\`\`

---

### WebSocket Events

#### Client → Server

##### register_agent

Register agent with metadata.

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

---

##### heartbeat

Keep-alive ping.

\`\`\`json
{
  "type": "heartbeat",
  "agent_id": "uuid"
}
\`\`\`

---

##### request_connection

Viewer requests connection to agent.

\`\`\`json
{
  "type": "request_connection",
  "agent_id": "uuid",
  "session_id": "optional-session-id"
}
\`\`\`

---

##### offer

WebRTC SDP offer.

\`\`\`json
{
  "type": "offer",
  "to": "agent-uuid",
  "sdp": "v=0\r\no=...",
  "session_id": "sess-123"
}
\`\`\`

---

##### answer

WebRTC SDP answer.

\`\`\`json
{
  "type": "answer",
  "to": "viewer-uuid",
  "sdp": "v=0\r\no=...",
  "session_id": "sess-123"
}
\`\`\`

---

##### ice-candidate

ICE candidate exchange.

\`\`\`json
{
  "type": "ice-candidate",
  "to": "peer-uuid",
  "candidate": {
    "candidate": "candidate:...",
    "sdpMLineIndex": 0,
    "sdpMid": "0"
  },
  "session_id": "sess-123"
}
\`\`\`

---

##### end_session

Terminate session.

\`\`\`json
{
  "type": "end_session",
  "session_id": "sess-123"
}
\`\`\`

---

#### Server → Client

##### registered

Agent registration confirmation.

\`\`\`json
{
  "agent_id": "uuid",
  "status": "online"
}
\`\`\`

---

##### heartbeat_ack

Heartbeat acknowledgment.

\`\`\`json
{
  "timestamp": 1705318200000
}
\`\`\`

---

##### incoming_connection

Notify agent of viewer request.

\`\`\`json
{
  "from": "viewer-uuid",
  "session_id": "sess-123",
  "viewer_info": {
    "user_id": "uuid",
    "timestamp": "2024-01-15T10:30:00Z"
  }
}
\`\`\`

---

##### connection_requested

Confirm connection request to viewer.

\`\`\`json
{
  "session_id": "sess-123",
  "agent_id": "uuid",
  "status": "pending"
}
\`\`\`

---

##### agent_offline

Requested agent is offline.

\`\`\`json
{
  "agent_id": "uuid"
}
\`\`\`

---

##### session_ended

Session termination notification.

\`\`\`json
{
  "session_id": "sess-123"
}
\`\`\`

---

##### error

Error message.

\`\`\`json
{
  "error": "Error description"
}
\`\`\`

---

## Error Codes

| Code | Description |
|------|-------------|
| 400 | Bad Request - Invalid parameters |
| 401 | Unauthorized - Invalid or missing token |
| 403 | Forbidden - Insufficient permissions |
| 404 | Not Found - Resource doesn't exist |
| 429 | Too Many Requests - Rate limit exceeded |
| 500 | Internal Server Error |

## Rate Limits

- API endpoints: 10 requests/second
- WebSocket connections: 5 connections/second
- Burst allowance: 20 requests

## Pagination

List endpoints support pagination:

\`\`\`
GET /api/agents/?page=2&page_size=50
\`\`\`

**Response:**
\`\`\`json
{
  "count": 150,
  "next": "http://localhost:8000/api/agents/?page=3",
  "previous": "http://localhost:8000/api/agents/?page=1",
  "results": [...]
}
\`\`\`

## License

MIT
