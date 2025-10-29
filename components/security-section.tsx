import { Card } from "@/components/ui/card"
import { Shield, Lock, Key, Eye, FileCheck, AlertTriangle } from "lucide-react"

const securityRequirements = [
  {
    icon: Lock,
    title: "Transporte Seguro",
    items: ["TLS 1.2+ en todos los endpoints", "WebRTC con DTLS/SRTP", "WSS para signalling"],
    priority: "critical",
  },
  {
    icon: Key,
    title: "Autenticación",
    items: ["MFA obligatorio para técnicos", "JWT con expiración corta", "Integración SSO/LDAP/AD"],
    priority: "critical",
  },
  {
    icon: Shield,
    title: "Control de Acceso",
    items: [
      "RBAC (viewer, support, admin)",
      "Modalidades: desatendido y con consentimiento",
      "Principio de menor privilegio",
    ],
    priority: "high",
  },
  {
    icon: Eye,
    title: "Auditoría",
    items: ["Registro de todas las sesiones", "Logs inmutables con firma", "Tracking de acciones sensibles"],
    priority: "high",
  },
  {
    icon: FileCheck,
    title: "Actualizaciones",
    items: ["Firma digital de builds", "Validación de checksums", "Distribución segura vía HTTPS"],
    priority: "medium",
  },
  {
    icon: AlertTriangle,
    title: "Protección de Amenazas",
    items: ["Rate limiting", "Detección de anomalías", "Procedimientos de incident response"],
    priority: "medium",
  },
]

export function SecuritySection() {
  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case "critical":
        return "text-destructive"
      case "high":
        return "text-chart-3"
      case "medium":
        return "text-chart-2"
      default:
        return "text-muted-foreground"
    }
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-3">
        <h2 className="text-xl font-bold text-foreground">Plan de Seguridad</h2>
        <div className="flex items-center gap-2 px-3 py-1 rounded-md bg-destructive/10 border border-destructive/20">
          <Shield className="w-4 h-4 text-destructive" />
          <span className="text-xs font-medium text-destructive">Prioridad Máxima</span>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {securityRequirements.map((req, index) => (
          <Card key={index} className="p-6 bg-card border-border">
            <div className="space-y-4">
              <div className="flex items-start justify-between">
                <div className="p-2 rounded-lg bg-secondary border border-border">
                  <req.icon className="w-5 h-5 text-primary" />
                </div>
                <span className={`text-xs font-medium uppercase ${getPriorityColor(req.priority)}`}>
                  {req.priority}
                </span>
              </div>
              <div>
                <h3 className="font-semibold text-foreground mb-3">{req.title}</h3>
                <ul className="space-y-2">
                  {req.items.map((item, i) => (
                    <li key={i} className="flex items-start gap-2 text-sm text-muted-foreground">
                      <span className="text-primary mt-1">•</span>
                      <span>{item}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  )
}
