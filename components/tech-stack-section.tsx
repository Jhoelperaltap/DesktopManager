import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"

const techStack = [
  {
    category: "Backend/API",
    tech: "Django REST / FastAPI",
    description: "Gestión de usuarios, sesiones y facturación",
    status: "approved",
  },
  {
    category: "Signalling",
    tech: "Node.js + Socket.IO",
    description: "Comunicación WebRTC en tiempo real",
    status: "approved",
  },
  {
    category: "TURN/STUN",
    tech: "coturn",
    description: "Relay NAT y firewall traversal",
    status: "approved",
  },
  {
    category: "Base de Datos",
    tech: "PostgreSQL",
    description: "Datos persistentes y logs de auditoría",
    status: "approved",
  },
  {
    category: "Cache",
    tech: "Redis",
    description: "Gestión de sesiones y mensajería temporal",
    status: "approved",
  },
  {
    category: "Viewer",
    tech: "React + WebRTC",
    description: "Interfaz web para técnicos de soporte",
    status: "approved",
  },
  {
    category: "Agent",
    tech: "Python + PyWebRTC",
    description: "Servicio que transmite escritorio remoto",
    status: "approved",
  },
  {
    category: "Seguridad",
    tech: "TLS, JWT, MFA, RBAC",
    description: "Protección y control de acceso multicapa",
    status: "approved",
  },
]

export function TechStackSection() {
  return (
    <div className="space-y-4">
      <h2 className="text-xl font-bold text-foreground">Stack Tecnológico</h2>

      <Card className="p-6 bg-card border-border">
        <div className="space-y-4">
          {techStack.map((item, index) => (
            <div key={index} className="flex items-start justify-between py-3 border-b border-border last:border-0">
              <div className="flex-1">
                <div className="flex items-center gap-3 mb-1">
                  <span className="text-sm font-medium text-muted-foreground">{item.category}</span>
                  <Badge variant="secondary" className="text-xs">
                    {item.status === "approved" ? "✓ Aprobado" : "Pendiente"}
                  </Badge>
                </div>
                <h4 className="font-semibold text-foreground mb-1">{item.tech}</h4>
                <p className="text-sm text-muted-foreground">{item.description}</p>
              </div>
            </div>
          ))}
        </div>
      </Card>
    </div>
  )
}
