const { Pool } = require("pg")

describe("Database Integration", () => {
  let pool

  beforeAll(() => {
    pool = new Pool({ connectionString: process.env.DATABASE_URL })
  })

  afterAll(async () => {
    await pool.end()
  })

  describe("Agent Registration", () => {
    it("should insert agent into database", async () => {
      const agentData = {
        agent_id: "test-agent-db-123",
        hostname: "test-host",
        os: "Linux",
        cpu_count: 4,
        ram_total: 8192,
      }

      const result = await pool.query(
        `INSERT INTO agents (agent_id, hostname, os, cpu_count, ram_total, status)
         VALUES ($1, $2, $3, $4, $5, 'online')
         RETURNING *`,
        [agentData.agent_id, agentData.hostname, agentData.os, agentData.cpu_count, agentData.ram_total],
      )

      expect(result.rows[0].agent_id).toBe(agentData.agent_id)
      expect(result.rows[0].status).toBe("online")
    })

    it("should update agent status", async () => {
      const result = await pool.query(`UPDATE agents SET status = 'offline' WHERE agent_id = $1 RETURNING *`, [
        "test-agent-db-123",
      ])

      expect(result.rows[0].status).toBe("offline")
    })
  })

  describe("Session Management", () => {
    it("should create a new session", async () => {
      const sessionData = {
        session_id: "test-session-db-123",
        agent_id: "test-agent-db-123",
        user_id: 1,
        status: "active",
      }

      const result = await pool.query(
        `INSERT INTO sessions (session_id, agent_id, user_id, status)
         VALUES ($1, $2, $3, $4)
         RETURNING *`,
        [sessionData.session_id, sessionData.agent_id, sessionData.user_id, sessionData.status],
      )

      expect(result.rows[0].session_id).toBe(sessionData.session_id)
      expect(result.rows[0].status).toBe("active")
    })

    it("should log session events", async () => {
      const eventData = {
        session_id: "test-session-db-123",
        event_type: "connection_established",
        details: { ip: "192.168.1.1" },
      }

      const result = await pool.query(
        `INSERT INTO session_events (session_id, event_type, details)
         VALUES ($1, $2, $3)
         RETURNING *`,
        [eventData.session_id, eventData.event_type, JSON.stringify(eventData.details)],
      )

      expect(result.rows[0].event_type).toBe("connection_established")
    })
  })
})
