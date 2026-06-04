/**
 * useWebSocket Hook — manages WebSocket connection for live generation progress.
 *
 * Usage:
 *   const { messages, connectionStatus } = useWebSocket(jobId)
 *
 * Connects to: ws://localhost:8000/ws/jobs/{job_id}/progress
 *
 * Exposes:
 *   - messages: WSMessage[] — all received progress messages
 *   - connectionStatus: "connecting" | "open" | "closed" | "error"
 *
 * Features:
 *   - Auto-connects when jobId is set
 *   - Auto-disconnects on unmount or jobId change
 *   - Reconnects with exponential backoff (1s, 2s, 4s...)
 *   - Parses incoming JSON messages
 */

// TODO: Import useState, useEffect, useRef, useCallback from React
// TODO: Get WS base URL from import.meta.env.VITE_WS_BASE_URL
// TODO: Implement useWebSocket(jobId: string | null) hook
// TODO: Handle reconnection with exponential backoff
// TODO: Clean up WebSocket on unmount
