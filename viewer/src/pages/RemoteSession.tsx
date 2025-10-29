"use client"

import { useEffect, useState, useRef } from "react"
import { useParams, useNavigate } from "react-router-dom"
import { useSocket } from "../contexts/SocketContext"
import { useNotification } from "../contexts/NotificationContext"
import { WebRTCManager } from "../lib/webrtc"
import VideoPlayer from "../components/VideoPlayer"
import ControlPanel from "../components/ControlPanel"
import Chat from "../components/Chat"
import FileTransfer from "../components/FileTransfer"
import SessionRecorder from "../components/SessionRecorder"
import QualityControl from "../components/QualityControl"
import { Button } from "../components/ui/button"
import { X, Maximize, MessageSquare, FolderOpen, Video, Settings } from "lucide-react"

interface Message {
  id: string
  sender: "viewer" | "agent"
  text: string
  timestamp: Date
}

interface FileTransferItem {
  id: string
  name: string
  size: number
  progress: number
  direction: "upload" | "download"
  status: "pending" | "transferring" | "completed" | "error"
}

export default function RemoteSession() {
  const { agentId } = useParams<{ agentId: string }>()
  const { socket } = useSocket()
  const { addNotification } = useNotification()
  const navigate = useNavigate()
  const [stream, setStream] = useState<MediaStream | null>(null)
  const [isConnecting, setIsConnecting] = useState(true)
  const webrtcRef = useRef<WebRTCManager | null>(null)
  const [isFullscreen, setIsFullscreen] = useState(false)
  const [activePanel, setActivePanel] = useState<"control" | "chat" | "files" | "recording" | "quality">("control")
  const [messages, setMessages] = useState<Message[]>([])
  const [fileTransfers, setFileTransfers] = useState<FileTransferItem[]>([])
  const [isRecording, setIsRecording] = useState(false)
  const [recordingDuration, setRecordingDuration] = useState(0)
  const [quality, setQuality] = useState<"low" | "medium" | "high" | "ultra">("medium")
  const [fps, setFps] = useState(30)
  const videoContainerRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (!socket || !agentId) return

    initializeSession()

    socket.on("chat_message", (data) => {
      setMessages((prev) => [
        ...prev,
        {
          id: Date.now().toString(),
          sender: "agent",
          text: data.message,
          timestamp: new Date(),
        },
      ])
    })

    socket.on("file_progress", (data) => {
      setFileTransfers((prev) => prev.map((t) => (t.id === data.id ? { ...t, progress: data.progress } : t)))
    })

    socket.on("file_completed", (data) => {
      setFileTransfers((prev) => prev.map((t) => (t.id === data.id ? { ...t, status: "completed", progress: 100 } : t)))
      addNotification("success", "File transfer completed")
    })

    return () => {
      webrtcRef.current?.close()
    }
  }, [socket, agentId])

  useEffect(() => {
    let interval: NodeJS.Timeout
    if (isRecording) {
      interval = setInterval(() => {
        setRecordingDuration((prev) => prev + 1)
      }, 1000)
    }
    return () => clearInterval(interval)
  }, [isRecording])

  const initializeSession = async () => {
    if (!socket) return

    const turnServers = [import.meta.env.VITE_TURN_SERVERS || "turn:localhost:3478"]
    webrtcRef.current = new WebRTCManager(turnServers, (candidate) => {
      socket.emit("ice-candidate", { to: agentId, candidate })
    })

    webrtcRef.current.setOnVideoTrack((stream) => {
      console.log("[v0] Video track received")
      setStream(stream)
      setIsConnecting(false)
    })

    await webrtcRef.current.createPeerConnection()
    const offer = await webrtcRef.current.createOffer()

    socket.emit("request_connection", { agent_id: agentId })
    socket.emit("offer", { to: agentId, sdp: offer.sdp })

    socket.on("answer", async (data) => {
      if (data.from === agentId) {
        await webrtcRef.current?.handleAnswer({ type: "answer", sdp: data.sdp })
      }
    })

    socket.on("ice-candidate", async (data) => {
      if (data.from === agentId) {
        await webrtcRef.current?.addIceCandidate(data.candidate)
      }
    })

    socket.on("agent_offline", (data) => {
      if (data.agent_id === agentId) {
        addNotification("error", "Agent went offline")
        handleEndSession()
      }
    })
  }

  const handleEndSession = () => {
    webrtcRef.current?.close()
    socket?.emit("end_session", { agent_id: agentId })
    navigate("/dashboard")
  }

  const handleMouseEvent = (type: string, data: any) => {
    webrtcRef.current?.sendControlMessage("mouse", { type, ...data })
  }

  const handleKeyboardEvent = (type: string, data: any) => {
    webrtcRef.current?.sendControlMessage("keyboard", { type, ...data })
  }

  const toggleFullscreen = () => {
    if (!videoContainerRef.current) return

    if (!isFullscreen) {
      videoContainerRef.current.requestFullscreen()
      setIsFullscreen(true)
    } else {
      document.exitFullscreen()
      setIsFullscreen(false)
    }
  }

  const handleSendMessage = (message: string) => {
    const newMessage: Message = {
      id: Date.now().toString(),
      sender: "viewer",
      text: message,
      timestamp: new Date(),
    }
    setMessages((prev) => [...prev, newMessage])
    socket?.emit("chat_message", { to: agentId, message })
  }

  const handleFileUpload = (file: File) => {
    const transfer: FileTransferItem = {
      id: Date.now().toString(),
      name: file.name,
      size: file.size,
      progress: 0,
      direction: "upload",
      status: "transferring",
    }
    setFileTransfers((prev) => [...prev, transfer])

    webrtcRef.current?.sendFile(file, (progress) => {
      setFileTransfers((prev) => prev.map((t) => (t.id === transfer.id ? { ...t, progress } : t)))
    })
  }

  const handleFileDownload = (fileId: string) => {
    socket?.emit("request_file", { agent_id: agentId, file_id: fileId })
  }

  const handleCancelTransfer = (id: string) => {
    setFileTransfers((prev) => prev.filter((t) => t.id !== id))
    socket?.emit("cancel_transfer", { transfer_id: id })
  }

  const handleStartRecording = () => {
    setIsRecording(true)
    setRecordingDuration(0)
    webrtcRef.current?.startRecording()
    addNotification("info", "Recording started")
  }

  const handleStopRecording = () => {
    setIsRecording(false)
    webrtcRef.current?.stopRecording()
    addNotification("success", "Recording stopped")
  }

  const handleDownloadRecording = () => {
    webrtcRef.current?.downloadRecording()
    addNotification("success", "Recording downloaded")
  }

  const handleQualityChange = (newQuality: "low" | "medium" | "high" | "ultra") => {
    setQuality(newQuality)
    webrtcRef.current?.setQuality(newQuality)
    addNotification("info", `Quality changed to ${newQuality}`)
  }

  const handleFpsChange = (newFps: number) => {
    setFps(newFps)
    webrtcRef.current?.setFps(newFps)
    addNotification("info", `Frame rate changed to ${newFps} FPS`)
  }

  return (
    <div className="fixed inset-0 bg-black flex flex-col">
      <div className="bg-gray-900 px-4 py-2 flex items-center justify-between">
        <span className="text-white text-sm">Remote Session: {agentId}</span>
        <div className="flex items-center gap-2">
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setActivePanel("chat")}
            className={activePanel === "chat" ? "bg-gray-700" : ""}
          >
            <MessageSquare className="h-4 w-4" />
          </Button>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setActivePanel("files")}
            className={activePanel === "files" ? "bg-gray-700" : ""}
          >
            <FolderOpen className="h-4 w-4" />
          </Button>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setActivePanel("recording")}
            className={activePanel === "recording" ? "bg-gray-700" : ""}
          >
            <Video className="h-4 w-4" />
          </Button>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setActivePanel("quality")}
            className={activePanel === "quality" ? "bg-gray-700" : ""}
          >
            <Settings className="h-4 w-4" />
          </Button>
          <Button variant="ghost" size="sm" onClick={toggleFullscreen}>
            <Maximize className="h-4 w-4" />
          </Button>
          <Button variant="ghost" size="sm" onClick={handleEndSession}>
            <X className="h-4 w-4 mr-2" />
            End Session
          </Button>
        </div>
      </div>

      <div className="flex-1 flex">
        <div className="flex-1" ref={videoContainerRef}>
          {isConnecting ? (
            <div className="flex items-center justify-center h-full">
              <div className="text-white">Connecting to agent...</div>
            </div>
          ) : (
            <VideoPlayer stream={stream} onMouseEvent={handleMouseEvent} onKeyboardEvent={handleKeyboardEvent} />
          )}
        </div>

        <div className="w-80 bg-gray-100 dark:bg-gray-800 border-l">
          {activePanel === "control" && <ControlPanel agentId={agentId!} webrtc={webrtcRef.current} />}
          {activePanel === "chat" && <Chat agentId={agentId!} onSendMessage={handleSendMessage} messages={messages} />}
          {activePanel === "files" && (
            <FileTransfer
              onUpload={handleFileUpload}
              onDownload={handleFileDownload}
              transfers={fileTransfers}
              onCancel={handleCancelTransfer}
            />
          )}
          {activePanel === "recording" && (
            <SessionRecorder
              onStartRecording={handleStartRecording}
              onStopRecording={handleStopRecording}
              onDownload={handleDownloadRecording}
              isRecording={isRecording}
              recordingDuration={recordingDuration}
            />
          )}
          {activePanel === "quality" && (
            <QualityControl
              quality={quality}
              fps={fps}
              onQualityChange={handleQualityChange}
              onFpsChange={handleFpsChange}
            />
          )}
        </div>
      </div>
    </div>
  )
}
