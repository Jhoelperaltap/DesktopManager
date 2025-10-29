"use client"

import { useState } from "react"
import { Button } from "./ui/button"
import { Maximize, Camera } from "lucide-react"
import type { WebRTCManager } from "../lib/webrtc"

interface ControlPanelProps {
  agentId: string
  webrtc: WebRTCManager | null
}

export default function ControlPanel({ agentId, webrtc }: ControlPanelProps) {
  const [quality, setQuality] = useState("high")

  const handleScreenshot = () => {
    // Implement screenshot functionality
    console.log("[v0] Taking screenshot")
  }

  const handleFullscreen = () => {
    document.documentElement.requestFullscreen()
  }

  const handleQualityChange = (newQuality: string) => {
    setQuality(newQuality)
    webrtc?.sendControlMessage("quality", { quality: newQuality })
  }

  return (
    <div className="w-64 bg-gray-900 p-4 space-y-4">
      <div className="text-white font-semibold">Control Panel</div>

      <div className="space-y-2">
        <Button variant="secondary" className="w-full" onClick={handleScreenshot}>
          <Camera className="h-4 w-4 mr-2" />
          Screenshot
        </Button>

        <Button variant="secondary" className="w-full" onClick={handleFullscreen}>
          <Maximize className="h-4 w-4 mr-2" />
          Fullscreen
        </Button>
      </div>

      <div className="space-y-2">
        <div className="text-white text-sm">Quality</div>
        <select
          value={quality}
          onChange={(e) => handleQualityChange(e.target.value)}
          className="w-full p-2 rounded bg-gray-800 text-white"
        >
          <option value="low">Low (480p)</option>
          <option value="medium">Medium (720p)</option>
          <option value="high">High (1080p)</option>
        </select>
      </div>

      <div className="text-xs text-gray-400 mt-4">
        <div>Agent: {agentId}</div>
        <div>Status: Connected</div>
      </div>
    </div>
  )
}
