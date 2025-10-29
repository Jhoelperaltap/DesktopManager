const jwt = require("jsonwebtoken")
const { verifyToken, generateToken } = require("../utils/auth")

describe("JWT Authentication", () => {
  const testUser = {
    id: 1,
    username: "testuser",
    role: "support",
  }

  describe("generateToken", () => {
    it("should generate a valid JWT token", () => {
      const token = generateToken(testUser)
      expect(token).toBeDefined()
      expect(typeof token).toBe("string")
    })

    it("should include user data in token payload", () => {
      const token = generateToken(testUser)
      const decoded = jwt.verify(token, process.env.JWT_SECRET)
      expect(decoded.id).toBe(testUser.id)
      expect(decoded.username).toBe(testUser.username)
      expect(decoded.role).toBe(testUser.role)
    })

    it("should set expiration time", () => {
      const token = generateToken(testUser)
      const decoded = jwt.verify(token, process.env.JWT_SECRET)
      expect(decoded.exp).toBeDefined()
      expect(decoded.exp).toBeGreaterThan(Date.now() / 1000)
    })
  })

  describe("verifyToken", () => {
    it("should verify a valid token", () => {
      const token = generateToken(testUser)
      const decoded = verifyToken(token)
      expect(decoded).toBeDefined()
      expect(decoded.id).toBe(testUser.id)
    })

    it("should reject an invalid token", () => {
      expect(() => verifyToken("invalid-token")).toThrow()
    })

    it("should reject an expired token", () => {
      const expiredToken = jwt.sign({ ...testUser, exp: Math.floor(Date.now() / 1000) - 3600 }, process.env.JWT_SECRET)
      expect(() => verifyToken(expiredToken)).toThrow()
    })
  })
})
