import { Card } from "@/components/ui/card"
import { Network, Server, Shield, Database } from "lucide-react"

const components = [
  {
    name: "Agent (Host)",
    icon: Network,
    description: "Servicio en PC cliente que captura pantalla y controla I/O",
    tech: "Python + PyWebRTC",
    color: "text-chart-1",
  },
  {
    name: "Signalling Server",
    icon: Server,
    description: "Coordinación WebRTC y autenticación",
    tech: "Node.js + Socket.IO",
    color: "text-chart-2",
  },
  {
    name: "TURN/STUN Server",
    icon: Shield,
    description: "NAT traversal y relay de medios",
    tech: "coturn",
    color: "text-chart-3",
  },
  {
    name: "Backend/API",
    icon: Database,
    description: "Gestión de usuarios, sesiones y datos",
    tech: "Django REST / FastAPI",
    color: "text-chart-4",
  },
]

export function ArchitectureSection() {
  return (
    <div className="space-y-4">
      <h2 className="text-xl font-bold text-foreground">Componentes de Arquitectura</h2>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {components.map((component) => (
          <Card key={component.name} className="p-6 bg-card border-border">
            <div className="flex items-start gap-4">
              <div className="p-3 rounded-lg bg-secondary border border-border">
                <component.icon className={`w-6 h-6 ${component.color}`} />
              </div>
              <div className="flex-1">
                <h3 className="font-semibold text-foreground mb-1">{component.name}</h3>
                <p className="text-sm text-muted-foreground mb-2">{component.description}</p>
                <div className="inline-flex items-center gap-2 px-2 py-1 rounded-md bg-secondary/50 border border-border">
                  <span className="text-xs font-mono text-primary">{component.tech}</span>
                </div>
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  )
}
