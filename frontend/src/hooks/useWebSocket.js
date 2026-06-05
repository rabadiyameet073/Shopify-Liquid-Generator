import { useState, useEffect, useRef, useCallback } from 'react';

const WS_BASE = import.meta.env.VITE_WS_BASE_URL || 'ws://localhost:8000';

/**
 * useWebSocket Hook — manages WebSocket connection for live generation progress.
 * 
 * @param {string | null} jobId
 * @returns {object} { messages, connectionStatus }
 */
export default function useWebSocket(jobId) {
  const [messages, setMessages] = useState([]);
  const [connectionStatus, setConnectionStatus] = useState('closed');
  const socketRef = useRef(null);
  const reconnectTimeoutRef = useRef(null);
  const reconnectDelayRef = useRef(1000); // Start with 1s reconnect delay

  const connect = useCallback(() => {
    if (!jobId) return;

    // Clean up existing socket before opening a new one
    if (socketRef.current) {
      socketRef.current.close();
    }

    setConnectionStatus('connecting');
    const wsUrl = `${WS_BASE}/ws/jobs/${jobId}/progress`;
    const ws = new WebSocket(wsUrl);
    socketRef.current = ws;

    ws.onopen = () => {
      setConnectionStatus('open');
      reconnectDelayRef.current = 1000; // Reset reconnect delay on successful connection
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        setMessages((prev) => [...prev, data]);
      } catch (err) {
        console.error('Failed to parse WebSocket message:', err);
      }
    };

    ws.onclose = (event) => {
      setConnectionStatus('closed');
      socketRef.current = null;

      // Do not attempt reconnect if ws was closed intentionally or jobId was cleared
      if (event.wasClean) return;

      // Exponential backoff reconnect
      reconnectTimeoutRef.current = setTimeout(() => {
        reconnectDelayRef.current = Math.min(reconnectDelayRef.current * 2, 30000); // Cap at 30s
        connect();
      }, reconnectDelayRef.current);
    };

    ws.onerror = (error) => {
      console.error('WebSocket Error:', error);
      setConnectionStatus('error');
      ws.close();
    };
  }, [jobId]);

  useEffect(() => {
    if (jobId) {
      setMessages([]);
      connect();
    } else {
      setMessages([]);
      setConnectionStatus('closed');
      if (socketRef.current) {
        socketRef.current.close();
        socketRef.current = null;
      }
    }

    return () => {
      if (socketRef.current) {
        socketRef.current.close();
        socketRef.current = null;
      }
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
    };
  }, [jobId, connect]);

  return { messages, connectionStatus };
}
