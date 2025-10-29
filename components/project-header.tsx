import { Network } from "lucide-react"

export function ProjectHeader() {
  return (
    <header className="border-b border-border bg-card">
      <div className="container mx-auto px-4 py-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="flex items-center justify-center w-12 h-12 rounded-lg bg-primary/10 border border-primary/20">
              <Network className="w-6 h-6 text-primary" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-foreground">Sistema de Escritorio Remoto</h1>
              <p className="text-sm text-muted-foreground">Fase 1: Análisis y Diseño Arquitectónico</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-md bg-secondary border border-border">
              <div className="w-2 h-2 rounded-full bg-chart-2 animate-pulse" />
              <span className="text-sm text-foreground">En Progreso</span>
            </div>
          </div>
        </div>
      </div>
    </header>
  )
}
