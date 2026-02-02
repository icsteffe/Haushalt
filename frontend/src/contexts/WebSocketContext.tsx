import React, { createContext, useContext, useEffect, useRef, useState, ReactNode } from 'react';
import { useAuth } from './AuthContext';
import { useHousehold } from './HouseholdContext';
import type { WSEvent, WSEventType } from '../types';

interface WebSocketContextType {
  isConnected: boolean;
  onlineMembers: string[];
  subscribe: (eventType: WSEventType, callback: (event: WSEvent) => void) => () => void;
}

const WebSocketContext = createContext<WebSocketContextType | undefined>(undefined);

interface WebSocketProviderProps {
  children: ReactNode;
}

export function WebSocketProvider({ children }: WebSocketProviderProps) {
  const { isAuthenticated } = useAuth();
  const { currentHousehold } = useHousehold();
  const [isConnected, setIsConnected] = useState(false);
  const [onlineMembers, setOnlineMembers] = useState<string[]>([]);
  const wsRef = useRef<WebSocket | null>(null);
  const subscribersRef = useRef<Map<WSEventType, Set<(event: WSEvent) => void>>>(new Map());
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    if (isAuthenticated && currentHousehold) {
      connect();
    } else {
      disconnect();
    }

    return () => {
      disconnect();
    };
  }, [isAuthenticated, currentHousehold?.id]);

  const connect = () => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;

    const token = localStorage.getItem('access_token');
    if (!token || !currentHousehold) return;

    const wsUrl = `${window.location.protocol === 'https:' ? 'wss:' : 'ws:'}//${window.location.host}/ws/${currentHousehold.id}?token=${token}`;

    const ws = new WebSocket(wsUrl);
    wsRef.current = ws;

    ws.onopen = () => {
      setIsConnected(true);
      console.log('WebSocket connected');
    };

    ws.onmessage = (event) => {
      try {
        const wsEvent: WSEvent = JSON.parse(event.data);
        handleEvent(wsEvent);
      } catch (error) {
        console.error('Failed to parse WebSocket message:', error);
      }
    };

    ws.onclose = () => {
      setIsConnected(false);
      setOnlineMembers([]);

      // Attempt to reconnect after 3 seconds
      if (isAuthenticated && currentHousehold) {
        reconnectTimeoutRef.current = setTimeout(connect, 3000);
      }
    };

    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };
  };

  const disconnect = () => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }

    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }

    setIsConnected(false);
    setOnlineMembers([]);
  };

  const handleEvent = (event: WSEvent) => {
    // Handle special events
    if (event.type === 'connected') {
      setOnlineMembers((event.payload.online_members as string[]) || []);
    } else if (event.type === 'member:online') {
      setOnlineMembers((prev) => [...new Set([...prev, event.payload.user_id as string])]);
    } else if (event.type === 'member:offline') {
      setOnlineMembers((prev) => prev.filter((id) => id !== event.payload.user_id));
    }

    // Notify subscribers
    const subscribers = subscribersRef.current.get(event.type);
    if (subscribers) {
      subscribers.forEach((callback) => callback(event));
    }
  };

  const subscribe = (eventType: WSEventType, callback: (event: WSEvent) => void) => {
    if (!subscribersRef.current.has(eventType)) {
      subscribersRef.current.set(eventType, new Set());
    }
    subscribersRef.current.get(eventType)!.add(callback);

    // Return unsubscribe function
    return () => {
      subscribersRef.current.get(eventType)?.delete(callback);
    };
  };

  return (
    <WebSocketContext.Provider
      value={{
        isConnected,
        onlineMembers,
        subscribe,
      }}
    >
      {children}
    </WebSocketContext.Provider>
  );
}

export function useWebSocket() {
  const context = useContext(WebSocketContext);
  if (context === undefined) {
    throw new Error('useWebSocket must be used within a WebSocketProvider');
  }
  return context;
}
