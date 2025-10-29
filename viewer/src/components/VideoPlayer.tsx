"use client"

import type React from "react"

import { useEffect, useRef } from "react"

interface VideoPlayerProps {
  stream: MediaStream | null
  onMouseEvent: (type: string, data: any) => void
  onKeyboardEvent: (type: string, data: any) => void
}

export default function VideoPlayer({ stream, onMouseEvent, onKeyboardEvent }: VideoPlayerProps) {
  const videoRef = useRef<HTMLVideoElement>(null)

  useEffect(() => {
    if (videoRef.current && stream) {
      videoRef.current.srcObject = stream
    }
  }, [stream])

  const handleMouseMove = (e: React.MouseEvent) => {
    const rect = videoRef.current?.getBoundingClientRect()
    if (!rect) return

    const x = ((e.clientX - rect.left) / rect.width) * 100
    const y = ((e.clientY - rect.top) / rect.height) * 100

    onMouseEvent("move", { x, y })
  }

  const handleMouseClick = (e: React.MouseEvent) => {
    onMouseEvent("click", { button: e.button })
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    e.preventDefault()
    onKeyboardEvent("press", { key: e.key, code: e.code })
  }

  const handleKeyUp = (e: React.KeyboardEvent) => {
    e.preventDefault()
    onKeyboardEvent("release", { key: e.key, code: e.code })
  }

  return (
    <div className="w-full h-full flex items-center justify-center bg-black">
      <video
        ref={videoRef}
        autoPlay
        playsInline
        className="max-w-full max-h-full"
        onMouseMove={handleMouseMove}
        onClick={handleMouseClick}
        onKeyDown={handleKeyDown}
        onKeyUp={handleKeyUp}
        tabIndex={0}
      />
    </div>
  )
}
