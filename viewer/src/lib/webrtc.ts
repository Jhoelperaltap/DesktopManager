export class WebRTCManager {
  private pc: RTCPeerConnection | null = null
  private dataChannel: RTCDataChannel | null = null
  private onVideoTrack?: (stream: MediaStream) => void
  private onDataMessage?: (data: any) => void

  constructor(
    private turnServers: string[],
    private onIceCandidate: (candidate: RTCIceCandidate) => void,
  ) {}

  async createPeerConnection() {
    const config: RTCConfiguration = {
      iceServers: [{ urls: "stun:stun.l.google.com:19302" }, ...this.turnServers.map((url) => ({ urls: url }))],
    }

    this.pc = new RTCPeerConnection(config)

    this.pc.onicecandidate = (event) => {
      if (event.candidate) {
        this.onIceCandidate(event.candidate)
      }
    }

    this.pc.ontrack = (event) => {
      console.log("[v0] Received remote track")
      if (this.onVideoTrack && event.streams[0]) {
        this.onVideoTrack(event.streams[0])
      }
    }

    this.pc.onconnectionstatechange = () => {
      console.log("[v0] Connection state:", this.pc?.connectionState)
    }

    // Create data channel for control
    this.dataChannel = this.pc.createDataChannel("control")
    this.dataChannel.onmessage = (event) => {
      if (this.onDataMessage) {
        this.onDataMessage(JSON.parse(event.data))
      }
    }

    return this.pc
  }

  async createOffer(): Promise<RTCSessionDescriptionInit> {
    if (!this.pc) throw new Error("Peer connection not initialized")

    const offer = await this.pc.createOffer()
    await this.pc.setLocalDescription(offer)
    return offer
  }

  async handleAnswer(answer: RTCSessionDescriptionInit) {
    if (!this.pc) throw new Error("Peer connection not initialized")
    await this.pc.setRemoteDescription(new RTCSessionDescription(answer))
  }

  async addIceCandidate(candidate: RTCIceCandidateInit) {
    if (!this.pc) throw new Error("Peer connection not initialized")
    await this.pc.addIceCandidate(new RTCIceCandidate(candidate))
  }

  sendControlMessage(type: string, data: any) {
    if (this.dataChannel && this.dataChannel.readyState === "open") {
      this.dataChannel.send(JSON.stringify({ type, ...data }))
    }
  }

  setOnVideoTrack(callback: (stream: MediaStream) => void) {
    this.onVideoTrack = callback
  }

  setOnDataMessage(callback: (data: any) => void) {
    this.onDataMessage = callback
  }

  close() {
    this.dataChannel?.close()
    this.pc?.close()
    this.pc = null
    this.dataChannel = null
  }
}
