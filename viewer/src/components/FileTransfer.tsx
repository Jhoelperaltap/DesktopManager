"use client"

import type React from "react"

import { useState } from "react"
import { Button } from "./ui/button"
import { Card } from "./ui/card"
import { Upload, Download, X, File } from "lucide-react"

interface FileTransferItem {
  id: string
  name: string
  size: number
  progress: number
  direction: "upload" | "download"
  status: "pending" | "transferring" | "completed" | "error"
}

interface FileTransferProps {
  onUpload: (file: File) => void
  onDownload: (fileId: string) => void
  transfers: FileTransferItem[]
  onCancel: (id: string) => void
}

export default function FileTransfer({ onUpload, onDownload, transfers, onCancel }: FileTransferProps) {
  const [dragOver, setDragOver] = useState(false)

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files
    if (files && files.length > 0) {
      onUpload(files[0])
    }
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(false)
    const files = e.dataTransfer.files
    if (files && files.length > 0) {
      onUpload(files[0])
    }
  }

  const formatSize = (bytes: number) => {
    if (bytes < 1024) return bytes + " B"
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + " KB"
    return (bytes / (1024 * 1024)).toFixed(1) + " MB"
  }

  return (
    <Card className="flex flex-col h-full">
      <div className="p-3 border-b">
        <h3 className="font-semibold">File Transfer</h3>
      </div>

      <div
        className={`m-3 border-2 border-dashed rounded-lg p-6 text-center ${
          dragOver ? "border-blue-500 bg-blue-50 dark:bg-blue-900/20" : "border-gray-300"
        }`}
        onDragOver={(e) => {
          e.preventDefault()
          setDragOver(true)
        }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
      >
        <Upload className="h-8 w-8 mx-auto mb-2 text-gray-400" />
        <p className="text-sm text-gray-600 dark:text-gray-400 mb-2">Drag and drop files here or</p>
        <label>
          <input type="file" className="hidden" onChange={handleFileSelect} />
          <Button size="sm" variant="outline" as="span">
            Browse Files
          </Button>
        </label>
      </div>

      <div className="flex-1 overflow-y-auto p-3 space-y-2">
        {transfers.map((transfer) => (
          <div key={transfer.id} className="border rounded-lg p-3">
            <div className="flex items-center justify-between mb-2">
              <div className="flex items-center gap-2">
                <File className="h-4 w-4" />
                <span className="text-sm font-medium truncate">{transfer.name}</span>
              </div>
              <div className="flex items-center gap-2">
                {transfer.direction === "upload" ? (
                  <Upload className="h-4 w-4 text-blue-500" />
                ) : (
                  <Download className="h-4 w-4 text-green-500" />
                )}
                <Button size="sm" variant="ghost" onClick={() => onCancel(transfer.id)}>
                  <X className="h-4 w-4" />
                </Button>
              </div>
            </div>

            <div className="space-y-1">
              <div className="flex justify-between text-xs text-gray-600 dark:text-gray-400">
                <span>{formatSize(transfer.size)}</span>
                <span>{transfer.progress}%</span>
              </div>
              <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2">
                <div
                  className={`h-2 rounded-full transition-all ${
                    transfer.status === "error"
                      ? "bg-red-500"
                      : transfer.status === "completed"
                        ? "bg-green-500"
                        : "bg-blue-500"
                  }`}
                  style={{ width: `${transfer.progress}%` }}
                />
              </div>
              <span className="text-xs text-gray-500">{transfer.status}</span>
            </div>
          </div>
        ))}
      </div>
    </Card>
  )
}
