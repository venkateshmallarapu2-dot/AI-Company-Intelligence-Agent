import { useEffect, useRef, useCallback } from 'react'
import { useDispatch } from 'react-redux'
import { addProgressEvent, setStreamingResult, setStatus } from '../store/slices/analysisSlice'
import AnalysisWebSocket from '../services/websocket'

export function useWebSocket(sessionId) {
  const dispatch = useDispatch()
  const wsRef = useRef(null)

  const connect = useCallback(async () => {
    try {
      const ws = new AnalysisWebSocket(sessionId)

      ws.on('onProgress', (data) => {
        dispatch(addProgressEvent(data))
      })

      ws.on('onResult', (data) => {
        dispatch(setStreamingResult({ [data.step]: data.data }))
        dispatch(addProgressEvent({ ...data, status: data.status }))
      })

      ws.on('onComplete', (data) => {
        dispatch(setStreamingResult(data.data))
        dispatch(setStatus('completed'))
      })

      ws.on('onError', (data) => {
        dispatch(setStatus('error'))
        console.error('Analysis error:', data.message)
      })

      ws.on('onClose', () => {
        dispatch(setStatus('idle'))
      })

      await ws.connect()
      wsRef.current = ws
      return ws
    } catch (error) {
      console.error('WebSocket connection failed:', error)
      throw error
    }
  }, [sessionId, dispatch])

  const startAnalysis = useCallback((companyName, analysisTypes) => {
    if (wsRef.current?.isConnected) {
      dispatch(setStatus('streaming'))
      wsRef.current.startAnalysis(companyName, analysisTypes)
    }
  }, [dispatch])

  const disconnect = useCallback(() => {
    wsRef.current?.disconnect()
    wsRef.current = null
  }, [])

  useEffect(() => {
    return () => {
      disconnect()
    }
  }, [disconnect])

  return { connect, startAnalysis, disconnect, ws: wsRef.current }
}

export default useWebSocket
