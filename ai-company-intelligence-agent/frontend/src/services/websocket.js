const WS_BASE = import.meta.env.VITE_WS_URL || 'ws://localhost:8000/ws'

export class AnalysisWebSocket {
  constructor(sessionId) {
    this.sessionId = sessionId || crypto.randomUUID()
    this.ws = null
    this.handlers = {}
  }

  connect() {
    return new Promise((resolve, reject) => {
      const url = `${WS_BASE}/analysis/${this.sessionId}`
      this.ws = new WebSocket(url)

      this.ws.onopen = () => {
        console.log(`WebSocket connected: ${this.sessionId}`)
        resolve(this)
      }

      this.ws.onerror = (error) => {
        console.error('WebSocket error:', error)
        reject(error)
      }

      this.ws.onclose = () => {
        console.log('WebSocket closed')
        this.handlers.onClose?.()
      }

      this.ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          this._handleMessage(data)
        } catch (e) {
          console.error('Failed to parse WS message:', e)
        }
      }
    })
  }

  _handleMessage(data) {
    switch (data.event) {
      case 'progress':
        this.handlers.onProgress?.(data)
        break
      case 'result':
        this.handlers.onResult?.(data)
        break
      case 'complete':
        this.handlers.onComplete?.(data)
        break
      case 'error':
        this.handlers.onError?.(data)
        break
      default:
        console.warn('Unknown WS event:', data.event)
    }
  }

  startAnalysis(companyName, analysisTypes = ['general']) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({
        company_name: companyName,
        analysis_types: analysisTypes,
      }))
    } else {
      throw new Error('WebSocket is not connected')
    }
  }

  on(event, handler) {
    this.handlers[event] = handler
    return this
  }

  disconnect() {
    this.ws?.close()
  }

  get isConnected() {
    return this.ws?.readyState === WebSocket.OPEN
  }
}

export default AnalysisWebSocket
