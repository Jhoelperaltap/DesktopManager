# Testing Guide - Remote Desktop Support System

Comprehensive testing guide for Phase 2 implementation.

## Test Strategy

### Test Pyramid

\`\`\`
        ┌─────────────┐
        │   E2E Tests │  (10%)
        └─────────────┘
      ┌───────────────────┐
      │ Integration Tests │  (30%)
      └───────────────────┘
    ┌───────────────────────┐
    │     Unit Tests        │  (60%)
    └───────────────────────┘
\`\`\`

## Unit Tests

### Signalling Server Tests

#### JWT Validation

\`\`\`javascript
// signalling/tests/auth.test.js
const { verifyToken } = require('../server');

describe('JWT Authentication', () => {
  test('should reject invalid token', () => {
    const result = verifyToken('invalid-token');
    expect(result).toBeNull();
  });

  test('should reject expired token', () => {
    const expiredToken = 'eyJ0eXAiOiJKV1QiLCJhbGc...';
    const result = verifyToken(expiredToken);
    expect(result).toBeNull();
  });

  test('should accept valid token', () => {
    const validToken = generateTestToken({ sub: 'user-123', role: 'viewer' });
    const result = verifyToken(validToken);
    expect(result).toBeTruthy();
    expect(result.sub).toBe('user-123');
  });
});
\`\`\`

#### Message Routing

\`\`\`javascript
// signalling/tests/routing.test.js
describe('Message Routing', () => {
  test('should forward offer to agent', (done) => {
    const viewerSocket = createMockSocket('viewer-123');
    const agentSocket = createMockSocket('agent-456');
    
    agentSocket.on('offer', (data) => {
      expect(data.from).toBe('viewer-123');
      expect(data.sdp).toBeTruthy();
      done();
    });

    viewerSocket.emit('offer', {
      to: 'agent-456',
      sdp: 'v=0\r\no=...'
    });
  });

  test('should forward answer to viewer', (done) => {
    // Similar test for answer routing
  });
});
\`\`\`

### Backend Tests

#### Token Issuance

\`\`\`python
# backend/accounts/tests.py
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
import jwt

User = get_user_model()

class SignallingTokenTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)

    def test_issue_viewer_token(self):
        response = self.client.post('/api/auth/signalling-token/', {
            'role': 'viewer'
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('token', response.data)
        
        # Verify token claims
        token = response.data['token']
        payload = jwt.decode(token, options={"verify_signature": False})
        self.assertEqual(payload['role'], 'viewer')
        self.assertEqual(payload['user_id'], str(self.user.id))

    def test_issue_agent_token(self):
        response = self.client.post('/api/auth/agent-token/', {
            'agent_id': 'test-agent-123',
            'hostname': 'TEST-PC',
            'os': 'Windows 11'
        })
        
        self.assertEqual(response.status_code, 200)
        payload = jwt.decode(response.data['token'], options={"verify_signature": False})
        self.assertEqual(payload['role'], 'agent')
        self.assertEqual(payload['agent_id'], 'test-agent-123')
\`\`\`

#### MFA Tests

\`\`\`python
class MFATests(TestCase):
    def test_setup_mfa(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post('/api/auth/mfa/setup/')
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('secret', response.data)
        self.assertIn('qr_code', response.data)

    def test_verify_mfa(self):
        # Setup MFA first
        setup_response = self.client.post('/api/auth/mfa/setup/')
        secret = setup_response.data['secret']
        
        # Generate valid TOTP code
        totp = pyotp.TOTP(secret)
        code = totp.now()
        
        # Verify
        verify_response = self.client.post('/api/auth/mfa/verify/', {
            'code': code
        })
        
        self.assertEqual(verify_response.status_code, 200)
        self.assertTrue(verify_response.data['success'])
\`\`\`

## Integration Tests

### WebSocket Connection Flow

\`\`\`javascript
// tests/integration/connection.test.js
const io = require('socket.io-client');

describe('WebSocket Connection Flow', () => {
  let viewerSocket, agentSocket;

  beforeAll(async () => {
    // Get tokens from backend
    const viewerToken = await getSignallingToken('viewer');
    const agentToken = await getAgentToken('agent-123');

    // Connect sockets
    viewerSocket = io('http://localhost:3000', {
      auth: { token: viewerToken }
    });

    agentSocket = io('http://localhost:3000', {
      auth: { token: agentToken }
    });

    await Promise.all([
      waitForConnection(viewerSocket),
      waitForConnection(agentSocket)
    ]);
  });

  test('should establish WebRTC connection', (done) => {
    const sessionId = 'test-session-' + Date.now();

    // Agent listens for incoming connection
    agentSocket.on('incoming_connection', (data) => {
      expect(data.session_id).toBe(sessionId);
      
      // Agent sends answer
      agentSocket.emit('answer', {
        to: 'viewer-id',
        sdp: 'v=0\r\no=...',
        session_id: sessionId
      });
    });

    // Viewer receives answer
    viewerSocket.on('answer', (data) => {
      expect(data.session_id).toBe(sessionId);
      done();
    });

    // Viewer requests connection
    viewerSocket.emit('request_connection', {
      agent_id: 'agent-123',
      session_id: sessionId
    });
  });

  afterAll(() => {
    viewerSocket.close();
    agentSocket.close();
  });
});
\`\`\`

### Database Integration

\`\`\`javascript
// tests/integration/database.test.js
describe('Database Integration', () => {
  test('should create session record', async () => {
    const sessionId = 'test-session-' + Date.now();
    
    // Trigger session creation via WebSocket
    await createSession(sessionId, 'agent-123', 'viewer-456');

    // Verify in database
    const result = await pool.query(
      'SELECT * FROM sessions WHERE session_id = $1',
      [sessionId]
    );

    expect(result.rows.length).toBe(1);
    expect(result.rows[0].status).toBe('pending');
  });

  test('should log session events', async () => {
    const sessionId = 'test-session-' + Date.now();
    
    await createSession(sessionId, 'agent-123', 'viewer-456');
    await sendOffer(sessionId);
    await sendAnswer(sessionId);

    // Check events
    const result = await pool.query(
      'SELECT * FROM session_events WHERE session_id = $1 ORDER BY ts',
      [sessionId]
    );

    expect(result.rows.length).toBeGreaterThan(0);
    expect(result.rows[0].event_type).toBe('connection_requested');
  });
});
\`\`\`

## End-to-End Tests

### Complete Session Flow

\`\`\`javascript
// tests/e2e/session-flow.test.js
describe('Complete Session Flow', () => {
  test('should complete full support session', async () => {
    // 1. Login as support user
    const loginResponse = await fetch('http://localhost:8000/api/auth/login/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        username: 'support',
        password: 'password123'
      })
    });
    const { access } = await loginResponse.json();

    // 2. Get signalling token
    const tokenResponse = await fetch('http://localhost:8000/api/auth/signalling-token/', {
      method: 'POST',
      headers: {
        'Authorization': \`Bearer \${access}\`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ role: 'viewer' })
    });
    const { token } = await tokenResponse.json();

    // 3. Connect to signalling server
    const socket = io('http://localhost:3000', {
      auth: { token }
    });

    await waitForConnection(socket);

    // 4. Request connection to agent
    const sessionId = 'e2e-test-' + Date.now();
    socket.emit('request_connection', {
      agent_id: 'test-agent-001',
      session_id: sessionId
    });

    // 5. Wait for connection confirmation
    const confirmation = await waitForEvent(socket, 'connection_requested');
    expect(confirmation.session_id).toBe(sessionId);

    // 6. Verify session in database
    const dbResult = await pool.query(
      'SELECT * FROM sessions WHERE session_id = $1',
      [sessionId]
    );
    expect(dbResult.rows.length).toBe(1);

    // 7. End session
    socket.emit('end_session', { session_id: sessionId });
    await waitForEvent(socket, 'session_ended');

    // 8. Verify session ended in database
    const endedResult = await pool.query(
      'SELECT status FROM sessions WHERE session_id = $1',
      [sessionId]
    );
    expect(endedResult.rows[0].status).toBe('finished');

    socket.close();
  });
});
\`\`\`

## Load Testing

### Connection Load Test

\`\`\`javascript
// tests/load/connections.test.js
const { check } = require('k6');
const ws = require('k6/ws');

export let options = {
  stages: [
    { duration: '1m', target: 50 },   // Ramp up to 50 connections
    { duration: '3m', target: 50 },   // Stay at 50
    { duration: '1m', target: 100 },  // Ramp up to 100
    { duration: '3m', target: 100 },  // Stay at 100
    { duration: '1m', target: 0 },    // Ramp down
  ],
};

export default function () {
  const token = getTestToken();
  const url = 'ws://localhost:3000/socket.io/?transport=websocket';

  const response = ws.connect(url, { headers: { Authorization: \`Bearer \${token}\` } }, function (socket) {
    socket.on('open', () => {
      socket.send(JSON.stringify({
        type: 'heartbeat',
        agent_id: 'load-test-agent'
      }));
    });

    socket.on('message', (data) => {
      check(data, { 'received response': (d) => d !== null });
    });

    socket.setTimeout(() => {
      socket.close();
    }, 30000);
  });

  check(response, { 'status is 101': (r) => r && r.status === 101 });
}
\`\`\`

## Test Execution

### Run All Tests

\`\`\`bash
# Unit tests
cd signalling && npm test
cd backend && python manage.py test

# Integration tests
npm run test:integration

# E2E tests
npm run test:e2e

# Load tests
k6 run tests/load/connections.test.js
\`\`\`

### CI/CD Integration

\`\`\`yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: postgres
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

      redis:
        image: redis:7
        options: >-
          --health-cmd "redis-cli ping"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '20'
      
      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          cd signalling && npm ci
          cd ../backend && pip install -r requirements.txt
      
      - name: Run unit tests
        run: |
          cd signalling && npm test
          cd ../backend && python manage.py test
      
      - name: Run integration tests
        run: npm run test:integration
\`\`\`

## Test Coverage

### Generate Coverage Reports

\`\`\`bash
# Signalling server
cd signalling
npm test -- --coverage

# Backend
cd backend
coverage run --source='.' manage.py test
coverage report
coverage html
\`\`\`

### Coverage Targets

- Unit tests: > 80%
- Integration tests: > 60%
- Overall: > 70%

## Manual Testing

### Test Checklist

- [ ] User can login with username/password
- [ ] MFA setup and verification works
- [ ] Signalling token is issued correctly
- [ ] WebSocket connection establishes
- [ ] Agent registration succeeds
- [ ] Connection request reaches agent
- [ ] SDP offer/answer exchange works
- [ ] ICE candidates are exchanged
- [ ] P2P connection establishes
- [ ] TURN relay works when P2P fails
- [ ] Session is logged in database
- [ ] Session events are recorded
- [ ] Session can be ended gracefully
- [ ] Heartbeats keep agent online
- [ ] Stale agents marked offline
- [ ] Multiple concurrent sessions work

## License

MIT
