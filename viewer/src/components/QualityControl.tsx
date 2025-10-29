"use client"

import { Card } from "./ui/card"
import { Button } from "./ui/button"

interface QualityControlProps {
  quality: "low" | "medium" | "high" | "ultra"
  fps: number
  onQualityChange: (quality: "low" | "medium" | "high" | "ultra") => void
  onFpsChange: (fps: number) => void
}

export default function QualityControl({ quality, fps, onQualityChange, onFpsChange }: QualityControlProps) {
  const qualities = [
    { value: "low", label: "Low (480p)", bitrate: "500 kbps" },
    { value: "medium", label: "Medium (720p)", bitrate: "1.5 Mbps" },
    { value: "high", label: "High (1080p)", bitrate: "3 Mbps" },
    { value: "ultra", label: "Ultra (1440p)", bitrate: "6 Mbps" },
  ]

  const fpsOptions = [15, 30, 60]

  return (
    <Card className="p-4">
      <h3 className="font-semibold mb-3">Quality Settings</h3>

      <div className="space-y-4">
        <div>
          <label className="text-sm font-medium mb-2 block">Resolution</label>
          <div className="grid grid-cols-2 gap-2">
            {qualities.map((q) => (
              <Button
                key={q.value}
                size="sm"
                variant={quality === q.value ? "default" : "outline"}
                onClick={() => onQualityChange(q.value as any)}
                className="text-xs"
              >
                <div className="text-left">
                  <div>{q.label}</div>
                  <div className="text-xs opacity-70">{q.bitrate}</div>
                </div>
              </Button>
            ))}
          </div>
        </div>

        <div>
          <label className="text-sm font-medium mb-2 block">Frame Rate</label>
          <div className="flex gap-2">
            {fpsOptions.map((f) => (
              <Button
                key={f}
                size="sm"
                variant={fps === f ? "default" : "outline"}
                onClick={() => onFpsChange(f)}
                className="flex-1"
              >
                {f} FPS
              </Button>
            ))}
          </div>
        </div>

        <div className="text-xs text-gray-500 pt-2 border-t">
          <p>
            Current: {quality} @ {fps} FPS
          </p>
          <p className="mt-1">Lower settings reduce bandwidth usage</p>
        </div>
      </div>
    </Card>
  )
}
