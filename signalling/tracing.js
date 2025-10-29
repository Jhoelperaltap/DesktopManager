const initTracer = require("jaeger-client").initTracer

function initJaeger(serviceName) {
  const config = {
    serviceName: serviceName,
    sampler: {
      type: "const",
      param: 1,
    },
    reporter: {
      logSpans: true,
      agentHost: process.env.JAEGER_AGENT_HOST || "jaeger",
      agentPort: process.env.JAEGER_AGENT_PORT || 6831,
    },
  }

  const options = {
    logger: {
      info: (msg) => console.log("INFO", msg),
      error: (msg) => console.error("ERROR", msg),
    },
  }

  return initTracer(config, options)
}

module.exports = { initJaeger }
