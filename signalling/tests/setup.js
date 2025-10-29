// Test setup and utilities
const jwt = require("jsonwebtoken")

function generateTestToken(payload) {
  return jwt.sign(
    {
      ...payload,
      iat: Math.floor(Date.now() / 1000),
      exp: Math.floor(Date.now() / 1000) + 600,
    },
    process.env.JWT_SECRET || "test-secret",
    { algorithm: "HS256" },
  )
}

function createMockSocket(id) {
  const EventEmitter = require("events")
  const socket = new EventEmitter()
  socket.id = id
  socket.user = { sub: id, role: id.includes("agent") ? "agent" : "viewer" }
  return socket
}

async function waitForConnection(socket) {
  return new Promise((resolve) => {
    socket.on("connect", resolve)
  })
}

async function waitForEvent(socket, eventName) {
  return new Promise((resolve) => {
    socket.once(eventName, resolve)
  })
}

module.exports = {
  generateTestToken,
  createMockSocket,
  waitForConnection,
  waitForEvent,
}
