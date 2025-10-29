require("dotenv").config()
const express = require("express")
const http = require("http")
const { Server } = require("socket.io")
const jwt = require("jsonwebtoken")
const helmet = require("helmet")
const cors = require("cors")
const { Pool } = require("pg")
const Redis = require("ioredis")
const winston = require("winston")
const fetch = require("node-fetch")
const { initJaeger } = require("./tracing")

const app = express()
app.use(helmet())
app.use(cors())
app.use(express.json())

const server = http.createServer(app)
const io = new Server(server, {
  cors: { origin: true },
  maxHttpBufferSize: 1e6,
})

const tracer = initJaeger("signalling-server")

// Logging configuration
const logger = winston.createLogger({
  level: process.env.LOG_LEVEL || "info",
  format: winston.format.combine(winston.format.timestamp(), winston.format.json()),
  transports: [
    new winston.transports.Console({
      format: winston.format.combine(winston.format.colorize(), winston.format.simple()),
    }),
  ],
})

// PostgreSQL connection pool
const pool = new Pool({
  connectionString: process.env.DATABASE_URL,
  max: 20,
  idleTimeoutMillis: 30000,
  connectionTimeoutMillis: 2000,
})

pool.on("error", (err) => {
  logger.error("Unexpected PostgreSQL error", err)
})

// Redis client (optional for pub/sub and scaling)
const redis = new Redis(process.env.REDIS_URL || "redis://localhost:6379", {
  retryStrategy: (times) => {
    const delay = Math.min(times * 50, 2000)
    return delay
  },
})

redis.on("error", (err) => {
  logger.error("Redis connection error", err)
})

// In-memory maps for socket management
const socketsByAgent = new Map() // agent_id => socket.id
const socketsByUser = new Map() // user_id => socket.id
const agentMetadata = new Map() // agent_id => { hostname, os, version }

// Health check endpoint
app.get("/health", (req, res) => {
  res.json({
    ok: true,
    timestamp: new Date().toISOString(),
    connections: {
      agents: socketsByAgent.size,
      viewers: socketsByUser.size,
    },
  })
})

// Stats endpoint
app.get("/stats", (req, res) => {
  res.json({
    agents_online: socketsByAgent.size,
    viewers_connected: socketsByUser.size,
    total_connections: io.engine.clientsCount,
    uptime: process.uptime(),
  })
})

// Token validation endpoint (optional)
app.get("/whoami", (req, res) => {
  const auth = req.headers.authorization || ""
  const token = auth.split(" ")[1]

  if (!token) {
    return res.status(401).json({ ok: false, error: "No token provided" })
  }

  try {
    const payload = verifyToken(token)
    if (!payload) {
      return res.status(401).json({ ok: false, error: "Invalid token" })
    }
    return res.json({ ok: true, payload })
  } catch (err) {
    logger.error("Token verification error", err)
    return res.status(401).json({ ok: false, error: "Invalid token" })
  }
})

// Endpoint to proxy TURN credentials from backend
app.get("/turn-credentials", async (req, res) => {
  const auth = req.headers.authorization || ""
  const token = auth.split(" ")[1]

  if (!token) {
    return res.status(401).json({ error: "Authentication required" })
  }

  const payload = verifyToken(token)
  if (!payload) {
    return res.status(401).json({ error: "Invalid token" })
  }

  try {
    // Proxy request to Django backend
    const backendUrl = process.env.BACKEND_URL || "http://backend:8000"
    const response = await fetch(`${backendUrl}/api/accounts/turn-credentials/`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json",
      },
    })

    if (!response.ok) {
      throw new Error("Failed to get TURN credentials")
    }

    const data = await response.json()

    logger.info("TURN credentials issued", {
      user_id: payload.sub,
      ttl: data.ttl,
    })

    return res.json(data)
  } catch (error) {
    logger.error("Error getting TURN credentials", { error: error.message })
    return res.status(500).json({ error: "Failed to get TURN credentials" })
  }
})

// JWT verification helper
function verifyToken(token) {
  try {
    // Use RS256 with public key in production, HS256 with secret for development
    const key = process.env.JWT_PUBLIC_KEY ? process.env.JWT_PUBLIC_KEY.replace(/\\n/g, "\n") : process.env.JWT_SECRET

    const algorithm = process.env.JWT_PUBLIC_KEY ? "RS256" : "HS256"
    const payload = jwt.verify(token, key, { algorithms: [algorithm] })

    return payload
  } catch (e) {
    logger.error("JWT verification failed", { error: e.message })
    return null
  }
}

// Socket.IO authentication middleware
io.use((socket, next) => {
  const token = socket.handshake.auth && socket.handshake.auth.token

  if (!token) {
    logger.warn("Connection attempt without token", { socketId: socket.id })
    return next(new Error("Authentication token required"))
  }

  const payload = verifyToken(token)

  if (!payload) {
    logger.warn("Connection attempt with invalid token", { socketId: socket.id })
    return next(new Error("Invalid or expired token"))
  }

  socket.user = payload
  logger.info("Socket authenticated", {
    socketId: socket.id,
    userId: payload.sub || payload.user_id,
    role: payload.role,
  })

  return next()
})

// Socket.IO connection handler
io.on("connection", (socket) => {
  const user = socket.user
  const userId = user.sub || user.user_id
  const role = user.role || user.roles || (user.is_agent ? "agent" : "viewer")

  logger.info("New connection established", {
    socketId: socket.id,
    userId,
    role,
  })

  // Handle agent registration
  if (role === "agent") {
    const agentId = user.agent_id || user.sub
    socketsByAgent.set(agentId, socket.id)
    socket.agentId = agentId
    socket.role = "agent"

    logger.info("Agent registered", { agentId, socketId: socket.id })

    // Register agent in database
    pool
      .query(
        `INSERT INTO agents (agent_id, hostname, os, version, last_seen, status)  
       VALUES ($1, $2, $3, $4, NOW(), 'online') 
       ON CONFLICT (agent_id) 
       DO UPDATE SET last_seen = NOW(), status = 'online', hostname = $2, os = $3, version = $4`,
        [agentId, user.hostname || null, user.os || null, user.version || "1.0.0"],
      )
      .catch((err) => {
        logger.error("Database error registering agent", { agentId, error: err.message })
      })

    // Store metadata
    agentMetadata.set(agentId, {
      hostname: user.hostname,
      os: user.os,
      version: user.version,
    })

    // Publish agent online event to Redis
    redis.publish(
      "agent:status",
      JSON.stringify({
        agent_id: agentId,
        status: "online",
        timestamp: new Date().toISOString(),
      }),
    )
  } else {
    // Handle viewer registration
    socketsByUser.set(userId, socket.id)
    socket.userId = userId
    socket.role = "viewer"

    logger.info("Viewer connected", { userId, socketId: socket.id })
  }

  // Handle generic message routing
  socket.on("message", async (msg) => {
    logger.debug("Message received", { type: msg.type, from: socket.id })
    handleMessage(socket, msg)
  })

  // Handle agent registration message
  socket.on("register_agent", async (data) => {
    if (socket.role !== "agent") {
      return socket.emit("error", { error: "Only agents can register" })
    }

    const { agent_id, meta } = data

    if (meta) {
      agentMetadata.set(agent_id, meta)

      await pool
        .query(
          `UPDATE agents SET hostname = $1, os = $2, version = $3, last_seen = NOW() 
         WHERE agent_id = $4`,
          [meta.hostname, meta.os, meta.version, agent_id],
        )
        .catch((err) => logger.error("Error updating agent metadata", err))
    }

    socket.emit("registered", { agent_id, status: "online" })
    logger.info("Agent metadata updated", { agent_id, meta })
  })

  // Handle heartbeat
  socket.on("heartbeat", async (data) => {
    const agentId = data.agent_id || socket.agentId

    if (agentId) {
      await pool
        .query(`UPDATE agents SET last_seen = NOW() WHERE agent_id = $1`, [agentId])
        .catch((err) => logger.error("Heartbeat update error", err))

      socket.emit("heartbeat_ack", { timestamp: Date.now() })
    }
  })

  // Handle connection request from viewer
  socket.on("request_connection", async (data) => {
    if (socket.role !== "viewer") {
      return socket.emit("error", { error: "Only viewers can request connections" })
    }

    const { agent_id, session_id } = data
    const agentSocketId = socketsByAgent.get(agent_id)

    if (!agentSocketId) {
      logger.warn("Connection request to offline agent", { agent_id, viewer: socket.userId })
      return socket.emit("agent_offline", { agent_id })
    }

    // Generate session ID if not provided
    const finalSessionId = session_id || generateSessionId()

    // Create session in database
    try {
      await pool.query(
        `INSERT INTO sessions (session_id, agent_id, user_id, status, started_at) 
         VALUES ($1, $2, $3, 'pending', NOW())`,
        [finalSessionId, agent_id, socket.userId],
      )

      logger.info("Session created", {
        session_id: finalSessionId,
        agent_id,
        user_id: socket.userId,
      })

      // Notify agent of incoming connection
      io.to(agentSocketId).emit("incoming_connection", {
        from: socket.userId,
        session_id: finalSessionId,
        viewer_info: {
          user_id: socket.userId,
          timestamp: new Date().toISOString(),
        },
      })

      // Confirm to viewer
      socket.emit("connection_requested", {
        session_id: finalSessionId,
        agent_id,
        status: "pending",
      })
    } catch (err) {
      logger.error("Error creating session", { error: err.message })
      socket.emit("error", { error: "Failed to create session" })
    }
  })

  // Handle WebRTC offer
  socket.on("offer", (data) => {
    const { to, sdp, session_id } = data
    const toSocketId = socketsByAgent.get(to) || socketsByUser.get(to)

    if (toSocketId) {
      io.to(toSocketId).emit("offer", {
        from: socket.agentId || socket.userId,
        sdp,
        session_id,
      })

      logger.info("Offer forwarded", { from: socket.id, to: toSocketId, session_id })

      // Log event
      if (session_id) {
        logSessionEvent(session_id, "offer_sent", { from: socket.agentId || socket.userId })
      }
    } else {
      socket.emit("error", { error: "Peer not found" })
    }
  })

  // Handle WebRTC answer
  socket.on("answer", (data) => {
    const { to, sdp, session_id } = data
    const toSocketId = socketsByAgent.get(to) || socketsByUser.get(to)

    if (toSocketId) {
      io.to(toSocketId).emit("answer", {
        from: socket.agentId || socket.userId,
        sdp,
        session_id,
      })

      logger.info("Answer forwarded", { from: socket.id, to: toSocketId, session_id })

      // Update session status to active
      if (session_id) {
        pool
          .query(`UPDATE sessions SET status = 'active' WHERE session_id = $1`, [session_id])
          .catch((err) => logger.error("Error updating session status", err))

        logSessionEvent(session_id, "answer_sent", { from: socket.agentId || socket.userId })
      }
    } else {
      socket.emit("error", { error: "Peer not found" })
    }
  })

  // Handle ICE candidates
  socket.on("ice-candidate", (data) => {
    const { to, candidate, session_id } = data
    const toSocketId = socketsByAgent.get(to) || socketsByUser.get(to)

    if (toSocketId) {
      io.to(toSocketId).emit("ice-candidate", {
        from: socket.agentId || socket.userId,
        candidate,
        session_id,
      })

      logger.debug("ICE candidate forwarded", { from: socket.id, to: toSocketId })
    }
  })

  // Handle session end
  socket.on("end_session", async (data) => {
    const { session_id } = data

    try {
      await pool.query(
        `UPDATE sessions SET status = 'finished', ended_at = NOW() 
         WHERE session_id = $1`,
        [session_id],
      )

      logSessionEvent(session_id, "session_ended", {
        ended_by: socket.agentId || socket.userId,
      })

      logger.info("Session ended", { session_id })

      // Notify both parties
      socket.emit("session_ended", { session_id })
      socket.broadcast.emit("session_ended", { session_id })
    } catch (err) {
      logger.error("Error ending session", { error: err.message })
    }
  })

  // Handle disconnect
  socket.on("disconnect", async () => {
    logger.info("Socket disconnected", {
      socketId: socket.id,
      role: socket.role,
    })

    if (socket.agentId) {
      socketsByAgent.delete(socket.agentId)
      agentMetadata.delete(socket.agentId)

      // Update agent status to offline
      await pool
        .query(
          `UPDATE agents SET status = 'offline', last_seen = NOW() 
         WHERE agent_id = $1`,
          [socket.agentId],
        )
        .catch((err) => logger.error("Error updating agent status", err))

      // Publish agent offline event
      redis.publish(
        "agent:status",
        JSON.stringify({
          agent_id: socket.agentId,
          status: "offline",
          timestamp: new Date().toISOString(),
        }),
      )

      logger.info("Agent disconnected", { agentId: socket.agentId })
    }

    if (socket.userId) {
      socketsByUser.delete(socket.userId)
      logger.info("Viewer disconnected", { userId: socket.userId })
    }
  })

  // Generic message handler
  function handleMessage(socket, msg) {
    logger.debug("Handling message", { type: msg.type, from: socket.id })

    // Add custom message handling logic here
    switch (msg.type) {
      case "ping":
        socket.emit("pong", { timestamp: Date.now() })
        break
      default:
        logger.warn("Unknown message type", { type: msg.type })
    }
  }
})

// Helper function to generate session IDs
function generateSessionId() {
  return "sess-" + Date.now() + "-" + Math.random().toString(36).slice(2, 10)
}

// Helper function to log session events
async function logSessionEvent(session_id, event_type, details) {
  try {
    await pool.query(
      `INSERT INTO session_events (session_id, event_type, details) 
       VALUES ($1, $2, $3)`,
      [session_id, event_type, JSON.stringify(details)],
    )
  } catch (err) {
    logger.error("Error logging session event", {
      session_id,
      event_type,
      error: err.message,
    })
  }
}

// Graceful shutdown
process.on("SIGTERM", async () => {
  logger.info("SIGTERM received, shutting down gracefully")

  server.close(() => {
    logger.info("HTTP server closed")
  })

  await pool.end()
  await redis.quit()

  process.exit(0)
})

process.on("SIGINT", async () => {
  logger.info("SIGINT received, shutting down gracefully")

  server.close(() => {
    logger.info("HTTP server closed")
  })

  await pool.end()
  await redis.quit()

  process.exit(0)
})

// Start server
const PORT = process.env.PORT || 3000
server.listen(PORT, () => {
  logger.info(`Signalling server listening on port ${PORT}`)
  logger.info(`Environment: ${process.env.NODE_ENV || "development"}`)
  logger.info(`Jaeger tracing enabled: ${process.env.JAEGER_AGENT_HOST ? "yes" : "no"}`)
})
