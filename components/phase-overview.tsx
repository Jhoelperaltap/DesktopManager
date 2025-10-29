import { Card } from "@/components/ui/card"
import { Calendar, Users, Target } from "lucide-react"

export function PhaseOverview() {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      <Card className="p-6 bg-card border-border">
        <div className="flex items-start gap-4">
          <div className="p-2 rounded-lg bg-primary/10 border border-primary/20">
            <Calendar className="w-5 h-5 text-primary" />
          </div>
          <div>
            <p className="text-sm text-muted-foreground">Duración</p>
            <p className="text-2xl font-bold text-foreground">4 Semanas</p>
          </div>
        </div>
      </Card>

      <Card className="p-6 bg-card border-border">
        <div className="flex items-start gap-4">
          <div className="p-2 rounded-lg bg-chart-2/10 border border-chart-2/20">
            <Users className="w-5 h-5 text-chart-2" />
          </div>
          <div>
            <p className="text-sm text-muted-foreground">Equipo</p>
            <p className="text-2xl font-bold text-foreground">Miembro A y B</p>
          </div>
        </div>
      </Card>

      <Card className="p-6 bg-card border-border">
        <div className="flex items-start gap-4">
          <div className="p-2 rounded-lg bg-chart-3/10 border border-chart-3/20">
            <Target className="w-5 h-5 text-chart-3" />
          </div>
          <div>
            <p className="text-sm text-muted-foreground">Objetivo</p>
            <p className="text-2xl font-bold text-foreground">~100 PCs</p>
          </div>
        </div>
      </Card>
    </div>
  )
}
