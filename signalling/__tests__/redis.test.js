const Redis = require("ioredis")

describe("Redis Pub/Sub", () => {
  let publisher, subscriber

  beforeAll(() => {
    publisher = new Redis(process.env.REDIS_URL)
    subscriber = new Redis(process.env.REDIS_URL)
  })

  afterAll(async () => {
    await publisher.quit()
    await subscriber.quit()
  })

  it("should publish and receive messages", (done) => {
    const channel = "test-channel"
    const message = JSON.stringify({ type: "test", data: "hello" })

    subscriber.subscribe(channel, (err) => {
      if (err) done(err)
    })

    subscriber.on("message", (ch, msg) => {
      expect(ch).toBe(channel)
      expect(msg).toBe(message)
      done()
    })

    setTimeout(() => {
      publisher.publish(channel, message)
    }, 100)
  })

  it("should handle agent status updates", (done) => {
    const channel = "agent-status"
    const agentUpdate = JSON.stringify({
      agent_id: "test-agent-123",
      status: "online",
      timestamp: Date.now(),
    })

    subscriber.subscribe(channel, (err) => {
      if (err) done(err)
    })

    subscriber.on("message", (ch, msg) => {
      const data = JSON.parse(msg)
      expect(data.agent_id).toBe("test-agent-123")
      expect(data.status).toBe("online")
      done()
    })

    setTimeout(() => {
      publisher.publish(channel, agentUpdate)
    }, 100)
  })
})
