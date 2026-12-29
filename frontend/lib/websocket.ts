import { getWebSocketUrl } from '@/lib/api';

export class CognitiveLoadWebSocket {
  private ws: WebSocket | null = null;

  connect(onMessage: (data: unknown) => void, teamId = 'core-engineering-id') {
    this.disconnect();
    this.ws = new WebSocket(getWebSocketUrl(teamId));
    this.ws.onmessage = (event) => {
      try {
        onMessage(JSON.parse(event.data));
      } catch (error) {
        console.error('Ignoring invalid WebSocket message:', error);
      }
    };
  }

  disconnect() {
    if (!this.ws) return;
    this.ws.onmessage = null;
    this.ws.onerror = null;
    this.ws.onclose = null;
    this.ws.close();
    this.ws = null;
  }
}
