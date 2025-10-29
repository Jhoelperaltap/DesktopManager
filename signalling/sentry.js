const Sentry = require("@sentry/node")
const { ProfilingIntegration } = require("@sentry/profiling-node")

function initSentry() {
  if (!process.env.SENTRY_DSN) {
    console.warn("[Sentry] SENTRY_DSN not configured, skipping initialization")
    return
  }

  Sentry.init({
    dsn: process.env.SENTRY_DSN,
    environment: process.env.NODE_ENV || "development",
    tracesSampleRate: process.env.NODE_ENV === "production" ? 0.1 : 1.0,
    profilesSampleRate: process.env.NODE_ENV === "production" ? 0.1 : 1.0,
    integrations: [new ProfilingIntegration()],
    beforeSend(event, hint) {
      // Filter sensitive data
      if (event.request) {
        delete event.request.cookies
        if (event.request.headers) {
          delete event.request.headers.authorization
          delete event.request.headers.cookie
        }
      }
      return event
    },
  })

  console.log("[Sentry] Initialized successfully")
}

function captureException(error, context = {}) {
  if (process.env.SENTRY_DSN) {
    Sentry.captureException(error, { extra: context })
  }
  console.error("[Error]", error, context)
}

function captureMessage(message, level = "info", context = {}) {
  if (process.env.SENTRY_DSN) {
    Sentry.captureMessage(message, { level, extra: context })
  }
  console.log(`[${level.toUpperCase()}]`, message, context)
}

module.exports = {
  initSentry,
  captureException,
  captureMessage,
  Sentry,
}
