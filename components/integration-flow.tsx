import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { ArrowRight, MessageSquare, Lock, Database } from "lucide-react"

const messages = [
  {
    type: "register_agent",
    from: "Agent",
    to: "Signalling",
    description: "Registra agente con agent_id, hostname, OS",
    example: '{ "type":"register_agent", "agent_id":"UUID", "meta":{...} }',
  },
  {
    type: "heartbeat",
    from: "Agent",
    to: "Signalling",
    description: "Mantiene conexión alive cada 30s",
    example: '{ "type":"heartbeat", "agent_id":"UUID" }',
  },
  {
    type: "request_connection",
    from: "Viewer",
    to: "Signalling",
    description: "Solicita conexión con agent específico",
    example: '{ "type":"request_connection", "agent_id":"UUID" }',
  },
  {
    type: "offer",
    from: "Viewer",
    to: "Agent",
    description: "Envía SDP offer para iniciar WebRTC",
    example: '{ "type":"offer", "to":"AGENT-UUID", "sdp":"..." }',
  },
  {
    type: "answer",
    from: "Agent",
    to: "Viewer",
    description: "Responde con SDP answer",
    example: '{ "type":"answer", "to":"VIEWER-ID", "sdp":"..." }',
  },
  {
    type: "ice-candidate",
    from: "Both",
    to: "Both",
    description: "Intercambio de candidatos ICE para conectividad",
    example: '{ "type":"ice-candidate", "to":"...", "candidate":{...} }',
  },
]

export function IntegrationFlow() {
  return (
    <Card className="p-6">
      <div className="mb-6">
        <h2 className="text-2xl font-bold mb-2">Protocolo WebSocket</h2>
        <p className="text-muted-foreground">Mensajes JSON entre viewer, agent y signalling server</p>
      </div>

      <div className="space-y-3">
        {messages.map((msg) => (
          <Card key={msg.type} className="p-4 border-border/50 hover:border-primary/30 transition-colors">
            <div className="flex items-start justify-between mb-2">
              <div className="flex items-center gap-2">
                <MessageSquare className="h-4 w-4 text-primary" />
                <code className="text-sm font-mono font-semibold">{msg.type}</code>
              </div>
              <div className="flex items-center gap-2 text-xs text-muted-foreground">
                <Badge variant="outline" className="text-xs">
                  {msg.from}
                </Badge>
                <ArrowRight className="h-3 w-3" />
                <Badge variant="outline" className="text-xs">
                  {msg.to}
                </Badge>
              </div>
            </div>
            <p className="text-sm text-muted-foreground mb-2 text-pretty">{msg.description}</p>
            <div className="p-2 rounded bg-secondary/50 border border-border">
              <code className="text-xs font-mono text-muted-foreground break-all">{msg.example}</code>
            </div>
          </Card>
        ))}
      </div>

      <div className="mt-6 grid grid-cols-1 md:grid-cols-2 gap-4">
        <Card className="p-4 border-primary/20 bg-primary/5">
          <div className="flex items-center gap-2 mb-2">
            <Lock className="h-4 w-4 text-primary" />
            <h3 className="font-semibold">Seguridad JWT</h3>
          </div>
          <ul className="text-sm text-muted-foreground space-y-1 ml-6 list-disc">
            <li>RS256 con clave pública/privada</li>
            <li>Tokens efímeros (5-15 min lifetime)</li>
            <li>Validación en handshake WebSocket</li>
            <li>Claims: sub, role, agent_id, exp</li>
          </ul>
        </Card>

        <Card className="p-4 border-primary/20 bg-primary/5">
          <div className="flex items-center gap-2 mb-2">
            <Database className="h-4 w-4 text-primary" />
            <h3 className="font-semibold">Registro en DB</h3>
          </div>
          <ul className="text-sm text-muted-foreground space-y-1 ml-6 list-disc">
            <li>Tabla agents: inventario + estado online</li>
            <li>Tabla sessions: inicio/fin de sesiones</li>
            <li>Tabla session_events: logs de acciones</li>
            <li>Heartbeats actualizan last_seen</li>
          </ul>
        </Card>
      </div>
    </Card>
  )
}
