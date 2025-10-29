"use client"

import { Monitor, Circle } from "lucide-react"
import { Button } from "./ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "./ui/card"

interface Agent {
  agent_id: string
  hostname: string
  os: string
  status: string
  last_seen: string
}

interface AgentListProps {
  agents: Agent[]
  onConnect: (agentId: string) => void
  isLoading: boolean
}

export default function AgentList({ agents, onConnect, isLoading }: AgentListProps) {
  if (isLoading) {
    return <div>Loading agents...</div>
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      {agents.map((agent) => (
        <Card key={agent.agent_id}>
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle className="flex items-center gap-2">
                <Monitor className="h-5 w-5" />
                {agent.hostname}
              </CardTitle>
              <Circle
                className={`h-3 w-3 ${
                  agent.status === "online" ? "fill-green-500 text-green-500" : "fill-gray-500 text-gray-500"
                }`}
              />
            </div>
            <CardDescription>{agent.os}</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              <div className="text-sm text-muted-foreground">
                Last seen: {new Date(agent.last_seen).toLocaleString()}
              </div>
              <Button className="w-full" onClick={() => onConnect(agent.agent_id)} disabled={agent.status !== "online"}>
                {agent.status === "online" ? "Connect" : "Offline"}
              </Button>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  )
}
