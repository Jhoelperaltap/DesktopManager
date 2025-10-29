import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Server, Database, Wifi, Shield } from "lucide-react"

const components = [
  {
    name: "Node.js + Socket.IO",
    role: "Signalling Server",
    description: "Orquesta SDP/ICE, valida JWT, mantiene estado",
    icon: Server,
    tech: ["Express", "Socket.IO", "Winston"],
    color: "text-chart-2",
  },
  {
    name: "PostgreSQL",
    role: "Base de Datos",
    description: "Inventario agents, sesiones, eventos, logs",
    icon: Database,
    tech: ["pg", "Migrations"],
    color: "text-chart-1",
  },
  {
    name: "coturn (TURN/STUN)",
    role: "NAT Traversal",
    description: "Relay para conexiones P2P bloqueadas",
    icon: Wifi,
    tech: ["TURN", "STUN", "TLS"],
    color: "text-chart-3",
  },
  {
    name: "Django REST",
    role: "Backend Principal",
    description: "Emite tokens JWT efímeros, gestiona usuarios",
    icon: Shield,
    tech: ["JWT", "MFA", "RBAC"],
    color: "text-chart-4",
  },
]

export function SignallingArchitecture() {
  return (
    <Card className="p-6">
      <div className="mb-6">
        <h2 className="text-2xl font-bold mb-2">Arquitectura del Sistema</h2>
        <p className="text-muted-foreground">Componentes principales del signalling server y sus integraciones</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {components.map((component) => {
          const Icon = component.icon
          return (
            <Card key={component.name} className="p-5 border-border/50 hover:border-primary/30 transition-colors">
              <div className="flex items-start gap-4">
                <div className={`p-3 rounded-lg bg-secondary ${component.color}`}>
                  <Icon className="h-6 w-6" />
                </div>
                <div className="flex-1">
                  <h3 className="font-semibold mb-1">{component.name}</h3>
                  <Badge variant="outline" className="mb-2 text-xs">
                    {component.role}
                  </Badge>
                  <p className="text-sm text-muted-foreground mb-3 text-pretty">{component.description}</p>
                  <div className="flex flex-wrap gap-1">
                    {component.tech.map((tech) => (
                      <Badge key={tech} variant="secondary" className="text-xs">
                        {tech}
                      </Badge>
                    ))}
                  </div>
                </div>
              </div>
            </Card>
          )
        })}
      </div>

      <div className="mt-6 p-4 rounded-lg bg-secondary/50 border border-border">
        <h3 className="font-semibold mb-2 flex items-center gap-2">
          <Shield className="h-4 w-4 text-primary" />
          Flujo de Autenticación
        </h3>
        <ol className="text-sm text-muted-foreground space-y-1 ml-6 list-decimal">
          <li>Técnico inicia sesión en Django con MFA → obtiene JWT</li>
          <li>Viewer abre WebSocket WSS con JWT al signalling server</li>
          <li>Agent abre WebSocket WSS con su propio JWT (agent_id)</li>
          <li>Viewer solicita conexión → signalling reenvía offer/answer/ICE</li>
          <li>Si P2P falla → WebRTC usa TURN (coturn) para relay</li>
          <li>Signalling registra sesión en DB (inicio/fin, IPs, eventos)</li>
        </ol>
      </div>
    </Card>
  )
}
