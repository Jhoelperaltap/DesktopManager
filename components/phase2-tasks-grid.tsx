import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { CheckCircle2, Circle, AlertCircle } from "lucide-react"

const tasks = [
  {
    id: 1,
    title: "Infraestructura Básica",
    description: "Repositorio, Dockerfile, CI pipeline, health endpoint",
    status: "completed",
    progress: 100,
    priority: "high",
  },
  {
    id: 2,
    title: "Auth Token Flow",
    description: "Endpoint Django JWT efímero + validación en Node.js",
    status: "in-progress",
    progress: 60,
    priority: "critical",
  },
  {
    id: 3,
    title: "Registro de Agents",
    description: "DB schema, API REST para inventario de agentes",
    status: "in-progress",
    progress: 40,
    priority: "high",
  },
  {
    id: 4,
    title: "WebSocket Routing",
    description: "Handlers offer/answer/ice + request_connection",
    status: "pending",
    progress: 0,
    priority: "critical",
  },
  {
    id: 5,
    title: "Sesiones en DB",
    description: "Crear sesiones y eventos (start/stop) en PostgreSQL",
    status: "pending",
    progress: 0,
    priority: "high",
  },
  {
    id: 6,
    title: "Integración TURN",
    description: "Configurar coturn + prueba relay NAT traversal",
    status: "pending",
    progress: 0,
    priority: "high",
  },
  {
    id: 7,
    title: "Tests Unitarios",
    description: "JWT validation, request_connection, offer/answer",
    status: "pending",
    progress: 0,
    priority: "medium",
  },
  {
    id: 8,
    title: "Documentación API",
    description: "Postman collection, ejemplos WS y REST",
    status: "pending",
    progress: 0,
    priority: "medium",
  },
  {
    id: 9,
    title: "Despliegue PoC",
    description: "Docker Compose: Postgres + Redis + Signalling + coturn",
    status: "pending",
    progress: 0,
    priority: "high",
  },
  {
    id: 10,
    title: "Security Review",
    description: "JWT keys, rate-limits, helmet, logs, hardening",
    status: "pending",
    progress: 0,
    priority: "critical",
  },
]

const statusConfig = {
  completed: {
    icon: CheckCircle2,
    color: "text-chart-2",
    bg: "bg-chart-2/10",
    label: "Completado",
  },
  "in-progress": {
    icon: AlertCircle,
    color: "text-chart-3",
    bg: "bg-chart-3/10",
    label: "En Progreso",
  },
  pending: {
    icon: Circle,
    color: "text-muted-foreground",
    bg: "bg-muted",
    label: "Pendiente",
  },
}

const priorityConfig = {
  critical: { color: "destructive", label: "Crítico" },
  high: { color: "default", label: "Alto" },
  medium: { color: "secondary", label: "Medio" },
}

export function Phase2TasksGrid() {
  return (
    <Card className="p-6">
      <div className="mb-6">
        <h2 className="text-2xl font-bold mb-2">Tareas de Implementación</h2>
        <p className="text-muted-foreground">10 épicas desglosadas para el desarrollo del signalling server</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {tasks.map((task) => {
          const StatusIcon = statusConfig[task.status].icon
          const priorityStyle = priorityConfig[task.priority]

          return (
            <Card key={task.id} className="p-4 border-border/50 hover:border-primary/50 transition-colors">
              <div className="flex items-start justify-between mb-3">
                <div className="flex items-center gap-2">
                  <StatusIcon className={`h-5 w-5 ${statusConfig[task.status].color}`} />
                  <h3 className="font-semibold">{task.title}</h3>
                </div>
                <Badge variant={priorityStyle.color as any} className="text-xs">
                  {priorityStyle.label}
                </Badge>
              </div>

              <p className="text-sm text-muted-foreground mb-3 text-pretty">{task.description}</p>

              <div className="space-y-2">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-muted-foreground">Progreso</span>
                  <span className="font-semibold">{task.progress}%</span>
                </div>
                <Progress value={task.progress} className="h-2" />
              </div>
            </Card>
          )
        })}
      </div>
    </Card>
  )
}
