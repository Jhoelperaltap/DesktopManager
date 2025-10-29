import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Package, Database, Server, Shield } from "lucide-react"

export function DeploymentSection() {
  return (
    <Card className="p-6">
      <div className="mb-6">
        <h2 className="text-2xl font-bold mb-2">Configuración y Despliegue</h2>
        <p className="text-muted-foreground">Stack tecnológico completo con Docker Compose</p>
      </div>

      <Tabs defaultValue="stack" className="w-full">
        <TabsList className="grid w-full grid-cols-4">
          <TabsTrigger value="stack">Stack</TabsTrigger>
          <TabsTrigger value="docker">Docker</TabsTrigger>
          <TabsTrigger value="database">Database</TabsTrigger>
          <TabsTrigger value="security">Security</TabsTrigger>
        </TabsList>

        <TabsContent value="stack" className="space-y-4 mt-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Card className="p-4 border-border/50">
              <div className="flex items-center gap-2 mb-3">
                <Package className="h-5 w-5 text-chart-2" />
                <h3 className="font-semibold">Node.js Dependencies</h3>
              </div>
              <div className="space-y-2">
                {[
                  { name: "express", version: "^4.18.2", desc: "HTTP server" },
                  { name: "socket.io", version: "^4.7.0", desc: "WebSocket" },
                  { name: "jsonwebtoken", version: "^9.0.0", desc: "JWT auth" },
                  { name: "pg", version: "^8.11.0", desc: "PostgreSQL" },
                  { name: "ioredis", version: "^5.3.2", desc: "Redis client" },
                  { name: "winston", version: "^3.9.0", desc: "Logging" },
                ].map((dep) => (
                  <div key={dep.name} className="flex items-center justify-between text-sm">
                    <div>
                      <code className="font-mono text-xs">{dep.name}</code>
                      <span className="text-muted-foreground ml-2">{dep.desc}</span>
                    </div>
                    <Badge variant="secondary" className="text-xs">
                      {dep.version}
                    </Badge>
                  </div>
                ))}
              </div>
            </Card>

            <Card className="p-4 border-border/50">
              <div className="flex items-center gap-2 mb-3">
                <Server className="h-5 w-5 text-chart-1" />
                <h3 className="font-semibold">Infrastructure</h3>
              </div>
              <div className="space-y-3">
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-sm font-medium">PostgreSQL 15</span>
                    <Badge variant="outline" className="text-xs">
                      Database
                    </Badge>
                  </div>
                  <p className="text-xs text-muted-foreground">Inventario, sesiones, eventos</p>
                </div>
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-sm font-medium">Redis 7</span>
                    <Badge variant="outline" className="text-xs">
                      Cache
                    </Badge>
                  </div>
                  <p className="text-xs text-muted-foreground">Pub/sub, sesiones, escala</p>
                </div>
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-sm font-medium">coturn</span>
                    <Badge variant="outline" className="text-xs">
                      TURN/STUN
                    </Badge>
                  </div>
                  <p className="text-xs text-muted-foreground">NAT traversal, relay P2P</p>
                </div>
              </div>
            </Card>
          </div>
        </TabsContent>

        <TabsContent value="docker" className="space-y-4 mt-4">
          <Card className="p-4 border-border/50">
            <h3 className="font-semibold mb-3">Docker Compose Services</h3>
            <div className="space-y-3">
              {[
                {
                  service: "signalling",
                  port: "3000:3000",
                  desc: "Node.js signalling server",
                },
                {
                  service: "db",
                  port: "5432:5432",
                  desc: "PostgreSQL database",
                },
                { service: "redis", port: "6379:6379", desc: "Redis cache" },
                {
                  service: "coturn",
                  port: "3478:3478",
                  desc: "TURN/STUN server",
                },
              ].map((svc) => (
                <div key={svc.service} className="flex items-center justify-between p-3 rounded-lg bg-secondary/50">
                  <div>
                    <code className="font-mono text-sm font-semibold">{svc.service}</code>
                    <p className="text-xs text-muted-foreground mt-1">{svc.desc}</p>
                  </div>
                  <Badge variant="outline" className="text-xs font-mono">
                    {svc.port}
                  </Badge>
                </div>
              ))}
            </div>
          </Card>

          <Card className="p-4 border-primary/20 bg-primary/5">
            <h3 className="font-semibold mb-2">Environment Variables</h3>
            <div className="space-y-1 text-sm font-mono">
              <div className="text-muted-foreground">PORT=3000</div>
              <div className="text-muted-foreground">DATABASE_URL=postgres://...</div>
              <div className="text-muted-foreground">REDIS_URL=redis://...</div>
              <div className="text-muted-foreground">JWT_SECRET=...</div>
              <div className="text-muted-foreground">JWT_PUBLIC_KEY=...</div>
            </div>
          </Card>
        </TabsContent>

        <TabsContent value="database" className="space-y-4 mt-4">
          <Card className="p-4 border-border/50">
            <div className="flex items-center gap-2 mb-3">
              <Database className="h-5 w-5 text-chart-1" />
              <h3 className="font-semibold">Database Schema</h3>
            </div>
            <div className="space-y-4">
              <div>
                <div className="flex items-center justify-between mb-2">
                  <code className="font-mono text-sm font-semibold">agents</code>
                  <Badge variant="secondary" className="text-xs">
                    Inventario
                  </Badge>
                </div>
                <div className="text-xs text-muted-foreground space-y-1 ml-4">
                  <div>• agent_id (uuid, unique)</div>
                  <div>• hostname, os, version</div>
                  <div>• status (online/offline)</div>
                  <div>• last_seen (timestamptz)</div>
                </div>
              </div>

              <div>
                <div className="flex items-center justify-between mb-2">
                  <code className="font-mono text-sm font-semibold">sessions</code>
                  <Badge variant="secondary" className="text-xs">
                    Sesiones
                  </Badge>
                </div>
                <div className="text-xs text-muted-foreground space-y-1 ml-4">
                  <div>• session_id (text, unique)</div>
                  <div>• agent_id, user_id (uuid)</div>
                  <div>• status (pending/active/finished)</div>
                  <div>• started_at, ended_at</div>
                </div>
              </div>

              <div>
                <div className="flex items-center justify-between mb-2">
                  <code className="font-mono text-sm font-semibold">session_events</code>
                  <Badge variant="secondary" className="text-xs">
                    Logs
                  </Badge>
                </div>
                <div className="text-xs text-muted-foreground space-y-1 ml-4">
                  <div>• session_id (FK)</div>
                  <div>• ts (timestamptz)</div>
                  <div>• event_type (text)</div>
                  <div>• details (jsonb)</div>
                </div>
              </div>
            </div>
          </Card>
        </TabsContent>

        <TabsContent value="security" className="space-y-4 mt-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Card className="p-4 border-destructive/20 bg-destructive/5">
              <div className="flex items-center gap-2 mb-3">
                <Shield className="h-5 w-5 text-destructive" />
                <h3 className="font-semibold">Critical Security</h3>
              </div>
              <ul className="text-sm text-muted-foreground space-y-2 ml-6 list-disc">
                <li>TLS/WSS obligatorio en producción</li>
                <li>JWT RS256 con claves en vault/HSM</li>
                <li>Tokens efímeros (5-15 min)</li>
                <li>Rate limiting en endpoints</li>
              </ul>
            </Card>

            <Card className="p-4 border-primary/20 bg-primary/5">
              <div className="flex items-center gap-2 mb-3">
                <Shield className="h-5 w-5 text-primary" />
                <h3 className="font-semibold">Hardening</h3>
              </div>
              <ul className="text-sm text-muted-foreground space-y-2 ml-6 list-disc">
                <li>Helmet.js para headers HTTP</li>
                <li>CORS configurado correctamente</li>
                <li>Validación de permisos pre-conexión</li>
                <li>Logs sin datos sensibles</li>
              </ul>
            </Card>
          </div>

          <Card className="p-4 border-border/50">
            <h3 className="font-semibold mb-3">coturn Security</h3>
            <div className="space-y-2 text-sm text-muted-foreground">
              <div className="flex items-start gap-2">
                <span className="text-primary">•</span>
                <span>Usar static-auth-secret con credenciales dinámicas generadas por backend</span>
              </div>
              <div className="flex items-start gap-2">
                <span className="text-primary">•</span>
                <span>Certificados TLS válidos (Let's Encrypt) para puerto 5349</span>
              </div>
              <div className="flex items-start gap-2">
                <span className="text-primary">•</span>
                <span>Restringir acceso administrativo a IPs específicas</span>
              </div>
              <div className="flex items-start gap-2">
                <span className="text-primary">•</span>
                <span>Monitorizar uso de bandwidth y conexiones</span>
              </div>
            </div>
          </Card>
        </TabsContent>
      </Tabs>
    </Card>
  )
}
