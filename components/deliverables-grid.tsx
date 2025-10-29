"use client"

import { Card } from "@/components/ui/card"
import { FileText, CheckCircle2, Circle } from "lucide-react"

const deliverables = [
  {
    id: 1,
    title: "Documento de Arquitectura Técnica",
    description: "Flujos de conexión y topología del sistema",
    status: "in-progress",
    progress: 60,
  },
  {
    id: 2,
    title: "Diagrama de Arquitectura Física y Lógica",
    description: "Representación visual de componentes y relaciones",
    status: "in-progress",
    progress: 40,
  },
  {
    id: 3,
    title: "Lista de Tecnologías Aprobadas",
    description: "Stack tecnológico con justificación",
    status: "completed",
    progress: 100,
  },
  {
    id: 4,
    title: "Plan de Seguridad",
    description: "Autenticación, cifrado y control de acceso",
    status: "pending",
    progress: 20,
  },
  {
    id: 5,
    title: "Requisitos Funcionales y No Funcionales",
    description: "Documentación completa de requerimientos",
    status: "in-progress",
    progress: 75,
  },
]

export function DeliverablesGrid() {
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-bold text-foreground">Entregables de la Fase</h2>
        <div className="text-sm text-muted-foreground">1 de 5 completados</div>
      </div>

      <div className="grid grid-cols-1 gap-4">
        {deliverables.map((deliverable) => (
          <Card key={deliverable.id} className="p-6 bg-card border-border hover:border-primary/50 transition-colors">
            <div className="flex items-start gap-4">
              <div className="p-2 rounded-lg bg-secondary border border-border">
                <FileText className="w-5 h-5 text-primary" />
              </div>
              <div className="flex-1 space-y-2">
                <div className="flex items-start justify-between">
                  <div>
                    <h3 className="font-semibold text-foreground">{deliverable.title}</h3>
                    <p className="text-sm text-muted-foreground">{deliverable.description}</p>
                  </div>
                  {deliverable.status === "completed" ? (
                    <CheckCircle2 className="w-5 h-5 text-chart-2 flex-shrink-0" />
                  ) : (
                    <Circle className="w-5 h-5 text-muted-foreground flex-shrink-0" />
                  )}
                </div>
                <div className="space-y-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-muted-foreground">Progreso</span>
                    <span className="text-foreground font-medium">{deliverable.progress}%</span>
                  </div>
                  <div className="h-2 bg-secondary rounded-full overflow-hidden">
                    <div
                      className="h-full bg-primary transition-all duration-300"
                      style={{ width: `${deliverable.progress}%` }}
                    />
                  </div>
                </div>
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  )
}
