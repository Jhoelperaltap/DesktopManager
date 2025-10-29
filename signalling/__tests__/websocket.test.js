const io = require("socket.io-client")
const { createServer } = require("http")
const { Server } = require("socket.io")
const jwt = require("jsonwebtoken")

describe("WebSocket Handlers", () => {
  let httpServer, ioServer, clientSocket
  const testToken = jwt.sign({ id: 1, username: "test", role: "support" }, process.env.JWT_SECRET)

  beforeAll((done) => {
    httpServer = createServer()
    ioServer = new Server(httpServer)
    httpServer.listen(() => {
      const port = httpServer.address().port
      clientSocket = io(`http://localhost:${port}`, {
        auth: { token: testToken },
      })
      clientSocket.on("connect", done)
    })
  })

  afterAll(() => {
    ioServer.close()
    clientSocket.close()
    httpServer.close()
  })

  describe("register_agent", () => {
    it("should register an agent successfully", (done) => {
      const agentData = {
        agent_id: "test-agent-123",
        hostname: "test-host",
        os: "Linux",
        cpu_count: 4,
        ram_total: 8192,
      }

      clientSocket.emit("register_agent", agentData)
      clientSocket.on("agent_registered", (response) => {
        expect(response.success).toBe(true)
        expect(response.agent_id).toBe(agentData.agent_id)
        done()
      })
    })

    it("should reject registration without agent_id", (done) => {
      clientSocket.emit("register_agent", { hostname: "test" })
      clientSocket.on("error", (error) => {
        expect(error.message).toContain("agent_id")
        done()
      })
    })
  })

  describe("heartbeat", () => {
    it("should accept heartbeat from registered agent", (done) => {
      clientSocket.emit("heartbeat", { agent_id: "test-agent-123" })
      clientSocket.on("heartbeat_ack", (response) => {
        expect(response.success).toBe(true)
        done()
      })
    })
  })

  describe("offer/answer", () => {
    it("should relay WebRTC offer", (done) => {
      const offer = {
        type: "offer",
        sdp: "v=0\r\no=- 123 456 IN IP4 127.0.0.1\r\n...",
      }

      clientSocket.emit("offer", { agent_id: "test-agent-123", offer })
      clientSocket.on("offer_received", (response) => {
        expect(response.offer).toEqual(offer)
        done()
      })
    })

    it("should relay WebRTC answer", (done) => {
      const answer = {
        type: "answer",
        sdp: "v=0\r\no=- 789 012 IN IP4 127.0.0.1\r\n...",
      }

      clientSocket.emit("answer", { session_id: "test-session-123", answer })
      clientSocket.on("answer_received", (response) => {
        expect(response.answer).toEqual(answer)
        done()
      })
    })
  })

  describe("ice-candidate", () => {
    it("should relay ICE candidates", (done) => {
      const candidate = {
        candidate: "candidate:1 1 UDP 2130706431 192.168.1.1 54321 typ host",
        sdpMLineIndex: 0,
        sdpMid: "0",
      }

      clientSocket.emit("ice-candidate", { session_id: "test-session-123", candidate })
      clientSocket.on("ice_candidate_received", (response) => {
        expect(response.candidate).toEqual(candidate)
        done()
      })
    })
  })
})
