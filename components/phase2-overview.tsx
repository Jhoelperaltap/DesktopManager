import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Clock, Users, Target } from "lucide-react"

export function Phase2Overview() {
  return (
    <Card className="p-6 border-primary/20">
      <div className="flex items-start justify-between mb-6">
        <div>
          <h1 className="text-3xl font-bold mb-2 text-balance">Fase 2: Desarrollo del Signalling Server</h1>
          <p className="text-muted-foreground text-pretty">
            Implementación del servidor de señalización WebRTC con Node.js + Socket.IO
          </p>
        </div>
        <Badge variant="default" className="text-sm">
          En Desarrollo
        </Badge>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="flex items-center gap-3 p-4 rounded-lg bg-secondary/50">
          <Clock className="h-5 w-5 text-primary" />
          <div>
            <p className="text-sm text-muted-foreground">Duración</p>
            <p className="font-semibold">6 semanas</p>
          </div>
        </div>

        <div className="flex items-center gap-3 p-4 rounded-lg bg-secondary/50">
          <Users className="h-5 w-5 text-primary" />
          <div>
            <p className="text-sm text-muted-foreground">Equipo</p>
            <p className="font-semibold">Miembro A y B</p>
          </div>
        </div>

        <div className="flex items-center gap-3 p-4 rounded-lg bg-secondary/50">
          <Target className="h-5 w-5 text-primary" />
          <div>
            <p className="text-sm text-muted-foreground">Objetivo</p>
            <p className="font-semibold">Signalling + Auth</p>
          </div>
        </div>
      </div>

      <div className="mt-6 p-4 rounded-lg bg-primary/10 border border-primary/20">
        <h3 className="font-semibold mb-2">Objetivo Principal</h3>
        <p className="text-sm text-muted-foreground text-pretty">
          Orquestar intercambio SDP/ICE entre viewer ↔ agent, validar tokens JWT, mantener estado online/offline,
          gestionar sesiones en DB y configurar TURN/STUN para traversal de NAT/firewall.
        </p>
      </div>
    </Card>
  )
}
