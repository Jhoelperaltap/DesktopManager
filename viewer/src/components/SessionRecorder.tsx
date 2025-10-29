"use client"
import { Button } from "./ui/button"
import { Card } from "./ui/card"
import { Circle, Square, Download } from "lucide-react"

interface SessionRecorderProps {
  onStartRecording: () => void
  onStopRecording: () => void
  onDownload: () => void
  isRecording: boolean
  recordingDuration: number
}

export default function SessionRecorder({
  onStartRecording,
  onStopRecording,
  onDownload,
  isRecording,
  recordingDuration,
}: SessionRecorderProps) {
  const formatDuration = (seconds: number) => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins.toString().padStart(2, "0")}:${secs.toString().padStart(2, "0")}`
  }

  return (
    <Card className="p-4">
      <h3 className="font-semibold mb-3">Session Recording</h3>

      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            {isRecording && <Circle className="h-3 w-3 fill-red-500 text-red-500 animate-pulse" />}
            <span className="text-sm font-mono">{formatDuration(recordingDuration)}</span>
          </div>

          {isRecording ? (
            <Button onClick={onStopRecording} size="sm" variant="destructive">
              <Square className="h-4 w-4 mr-2" />
              Stop
            </Button>
          ) : (
            <Button onClick={onStartRecording} size="sm">
              <Circle className="h-4 w-4 mr-2" />
              Record
            </Button>
          )}
        </div>

        {!isRecording && recordingDuration > 0 && (
          <Button onClick={onDownload} size="sm" variant="outline" className="w-full bg-transparent">
            <Download className="h-4 w-4 mr-2" />
            Download Recording
          </Button>
        )}

        <p className="text-xs text-gray-500">
          {isRecording ? "Recording in progress..." : "Click Record to start capturing the session"}
        </p>
      </div>
    </Card>
  )
}
