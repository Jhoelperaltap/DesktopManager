// Test setup and global mocks
process.env.NODE_ENV = "test"
process.env.JWT_SECRET = "test-secret-key"
process.env.DATABASE_URL = "postgresql://test:test@localhost:5432/test_db"
process.env.REDIS_URL = "redis://localhost:6379/1"

const jest = require("jest")

// Mock console methods to reduce noise in tests
global.console = {
  ...console,
  log: jest.fn(),
  debug: jest.fn(),
  info: jest.fn(),
  warn: jest.fn(),
  error: jest.fn(),
}
