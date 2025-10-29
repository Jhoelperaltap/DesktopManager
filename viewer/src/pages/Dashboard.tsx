"use client"

import { useEffect, useState } from "react"
import { useNavigate } from "react-router-dom"
import { useAuth } from "../contexts/AuthContext"
import { useSocket } from "../contexts/SocketContext"
import { apiClient } from "../lib/api"
import AgentList from "../components/AgentList"
import { Button } from "../components/ui/button"
import { Moon, Sun, LogOut } from "lucide-react"
import { useTheme } from "../contexts/ThemeContext"

interface Agent {
  agent_id: string
  hostname: string
  os: string
  status: string
  last_seen: string
}

export default function Dashboard() {
  const [agents, setAgents] = useState<Agent[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const { user, logout } = useAuth()
  const { socket, isConnected } = useSocket()
  const { theme, toggleTheme } = useTheme()
  const navigate = useNavigate()

  useEffect(() => {
    fetchAgents()
  }, [])

  useEffect(() => {
    if (!socket) return

    socket.on("agent_online", (data) => {
      setAgents((prev) => prev.map((a) => (a.agent_id === data.agent_id ? { ...a, status: "online" } : a)))
    })

    socket.on("agent_offline", (data) => {
      setAgents((prev) => prev.map((a) => (a.agent_id === data.agent_id ? { ...a, status: "offline" } : a)))
    })

    return () => {
      socket.off("agent_online")
      socket.off("agent_offline")
    }
  }, [socket])

  const fetchAgents = async () => {
    try {
      const response = await apiClient.get("/api/agents/")
      setAgents(response.data)
    } catch (error) {
      console.error("Failed to fetch agents:", error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleConnect = (agentId: string) => {
    navigate(`/session/${agentId}`)
  }

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <h1 className="text-2xl font-bold">Remote Desktop Dashboard</h1>
          <div className="flex items-center gap-4">
            <span className="text-sm text-muted-foreground">
              {user?.email} ({user?.role})
            </span>
            <div className="flex items-center gap-2">
              <div className={`w-2 h-2 rounded-full ${isConnected ? "bg-green-500" : "bg-red-500"}`} />
              <span className="text-sm">{isConnected ? "Connected" : "Disconnected"}</span>
            </div>
            <Button variant="ghost" size="icon" onClick={toggleTheme}>
              {theme === "light" ? <Moon className="h-5 w-5" /> : <Sun className="h-5 w-5" />}
            </Button>
            <Button variant="ghost" size="icon" onClick={logout}>
              <LogOut className="h-5 w-5" />
            </Button>
          </div>
        </div>
      </header>

      <main className="container mx-auto px-4 py-8">
        <AgentList agents={agents} onConnect={handleConnect} isLoading={isLoading} />
      </main>
    </div>
  )
}
