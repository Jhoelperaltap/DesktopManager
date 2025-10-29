# TURN Dynamic Credentials System

## Overview

This system implements RFC 5389-compliant dynamic TURN credentials using HMAC-SHA1 algorithm. Credentials are short-lived (default 1 hour TTL) and automatically rotated.

## Architecture

\`\`\`
┌─────────┐      ┌─────────┐      ┌─────────┐      ┌─────────┐
│ Viewer  │─────▶│ Django  │─────▶│Signalling│─────▶│ coturn  │
│         │      │ Backend │      │  Server  │      │  (TURN) │
└─────────┘      └─────────┘      └─────────┘      └─────────┘
    │                 │                                   │
    │  1. Request     │                                   │
    │  credentials    │                                   │
    │────────────────▶│                                   │
    │                 │                                   │
    │  2. Generate    │                                   │
    │  HMAC-SHA1      │                                   │
    │  credentials    │                                   │
    │◀────────────────│                                   │
    │                 │                                   │
    │  3. Use credentials in WebRTC                       │
    │─────────────────────────────────────────────────────▶│
    │                 │                                   │
    │  4. Validate    │                                   │
    │  with shared    │                                   │
    │  secret         │                                   │
    │◀─────────────────────────────────────────────────────│
\`\`\`

## Algorithm

### Credential Generation

\`\`\`python
timestamp = current_time + TTL
username = f"{timestamp}:{user_identifier}"
password = base64(hmac_sha1(static_secret, username))
\`\`\`

### coturn Validation

coturn validates credentials using the same algorithm:
1. Extracts timestamp from username
2. Checks if timestamp > current_time (not expired)
3. Computes HMAC-SHA1 with static-auth-secret
4. Compares computed password with provided password

## Configuration

### Django Backend

\`\`\`python
# settings.py
TURN_STATIC_SECRET = 'your-secret-key'  # Must match coturn
TURN_CREDENTIAL_TTL = 3600  # 1 hour
TURN_SERVERS = [
    {'host': 'turn1.example.com', 'port': 3478, 'tls_port': 5349},
    {'host': 'turn2.example.com', 'port': 3478, 'tls_port': 5349},
]
\`\`\`

### coturn

\`\`\`conf
# turnserver.conf
static-auth-secret=your-secret-key  # Must match Django
realm=remote-desktop.local
\`\`\`

### Environment Variables

\`\`\`bash
TURN_STATIC_SECRET=your-super-secret-key
TURN_CREDENTIAL_TTL=3600
COTURN1_HOST=turn1.example.com
COTURN2_HOST=turn2.example.com
\`\`\`

## API Endpoints

### POST /api/accounts/turn-credentials/

Generate dynamic TURN credentials.

**Authentication:** Required (Bearer token)

**Rate Limit:** 30 requests/minute per user

**Request:**
\`\`\`bash
curl -X POST https://api.example.com/api/accounts/turn-credentials/ \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
\`\`\`

**Response:**
\`\`\`json
{
  "iceServers": [
    {
      "urls": "stun:stun.l.google.com:19302"
    },
    {
      "urls": [
        "turn:turn1.example.com:3478?transport=udp",
        "turn:turn1.example.com:3478?transport=tcp",
        "turns:turn1.example.com:5349?transport=tcp"
      ],
      "username": "1704067200:john.doe",
      "credential": "dGVzdHBhc3N3b3Jk",
      "credentialType": "password"
    }
  ],
  "ttl": 3600,
  "expires_at": 1704067200,
  "username": "1704067200:john.doe"
}
\`\`\`

## Client Integration

### JavaScript (WebRTC)

\`\`\`javascript
// 1. Get credentials from backend
const response = await fetch('/api/accounts/turn-credentials/', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${accessToken}`
  }
})

const { iceServers } = await response.json()

// 2. Create RTCPeerConnection with credentials
const pc = new RTCPeerConnection({
  iceServers: iceServers
})
\`\`\`

### Python Agent

\`\`\`python
import requests

# Get credentials
response = requests.post(
    'https://api.example.com/api/accounts/turn-credentials/',
    headers={'Authorization': f'Bearer {token}'}
)

ice_servers = response.json()['iceServers']

# Use with aiortc or similar
pc = RTCPeerConnection(configuration={
    'iceServers': ice_servers
})
\`\`\`

## Security Features

### 1. Short TTL
- Default: 1 hour
- Configurable via `TURN_CREDENTIAL_TTL`
- Prevents credential reuse

### 2. User-Specific Credentials
- Username includes user identifier
- Enables per-user tracking and quotas

### 3. HMAC-SHA1 Integrity
- Credentials cannot be forged without secret
- Secret never transmitted

### 4. Rate Limiting
- 30 requests/minute per user
- Prevents credential harvesting

### 5. Automatic Rotation
- Clients must request new credentials before expiry
- Old credentials automatically invalid

## Monitoring

### Metrics to Track

1. **Credential Generation Rate**
   - Monitor requests to `/turn-credentials/`
   - Alert on unusual spikes

2. **TURN Usage**
   - Track bandwidth per user
   - Monitor concurrent allocations

3. **Expiry Events**
   - Log credential expirations
   - Track renewal patterns

### Prometheus Queries

```promql
# Credential generation rate
rate(http_requests_total{endpoint="/turn-credentials/"}[5m])

# TURN bandwidth usage
rate(coturn_bytes_sent_total[5m])

# Active TURN allocations
coturn_allocations_active
