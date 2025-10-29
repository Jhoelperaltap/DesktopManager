import http from "k6/http"
import ws from "k6/ws"
import { check, sleep } from "k6"
import { Rate } from "k6/metrics"
import { __ENV, __VU } from "k6"

const errorRate = new Rate("errors")

export const options = {
  stages: [
    { duration: "2m", target: 50 }, // Ramp up to 50 users
    { duration: "5m", target: 50 }, // Stay at 50 users
    { duration: "2m", target: 100 }, // Ramp up to 100 users
    { duration: "5m", target: 100 }, // Stay at 100 users
    { duration: "2m", target: 0 }, // Ramp down to 0 users
  ],
  thresholds: {
    http_req_duration: ["p(95)<500"], // 95% of requests should be below 500ms
    errors: ["rate<0.1"], // Error rate should be below 10%
  },
}

const BASE_URL = __ENV.BASE_URL || "http://localhost:8000"
const SIGNALLING_URL = __ENV.SIGNALLING_URL || "ws://localhost:3000"

export default function () {
  // Test 1: Login
  const loginRes = http.post(
    `${BASE_URL}/api/auth/login/`,
    JSON.stringify({
      username: "testuser",
      password: "testpass123",
    }),
    {
      headers: { "Content-Type": "application/json" },
    },
  )

  check(loginRes, {
    "login successful": (r) => r.status === 200,
    "has access token": (r) => r.json("access") !== undefined,
  }) || errorRate.add(1)

  const token = loginRes.json("access")
  sleep(1)

  // Test 2: Get agents list
  const agentsRes = http.get(`${BASE_URL}/api/agents/`, {
    headers: { Authorization: `Bearer ${token}` },
  })

  check(agentsRes, {
    "agents list retrieved": (r) => r.status === 200,
  }) || errorRate.add(1)

  sleep(1)

  // Test 3: WebSocket connection
  const url = `${SIGNALLING_URL}/socket.io/?EIO=4&transport=websocket&token=${token}`

  const res = ws.connect(url, {}, (socket) => {
    socket.on("open", () => {
      // Register agent
      socket.send(
        JSON.stringify({
          type: "register_agent",
          data: {
            agent_id: `load-test-agent-${__VU}`,
            hostname: `load-test-${__VU}`,
            os: "Linux",
            cpu_count: 4,
            ram_total: 8192,
          },
        }),
      )
    })

    socket.on("message", (data) => {
      check(data, {
        "received message": (d) => d !== undefined,
      })
    })

    // Send heartbeats
    socket.setInterval(() => {
      socket.send(
        JSON.stringify({
          type: "heartbeat",
          data: { agent_id: `load-test-agent-${__VU}` },
        }),
      )
    }, 30000)

    socket.setTimeout(() => {
      socket.close()
    }, 60000)
  })

  check(res, {
    "websocket connected": (r) => r && r.status === 101,
  }) || errorRate.add(1)

  sleep(1)
}
