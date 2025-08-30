# Live Chat Frontend Implementation Specification

## Overview
This document provides a complete specification for implementing live chat functionality in a frontend application that connects to the Classmate App backend WebSocket API.

## Backend API Endpoints

### WebSocket Connection
- **Endpoint**: `ws://localhost:8000/messages/ws/{user_id}`
- **Protocol**: WebSocket
- **Authentication**: User ID in URL path (in production, use proper JWT authentication)

### REST API Endpoints
- **GET** `/messages/` - Get all messages for current user
- **GET** `/messages/conversations/{user_id}` - Get conversation with specific user
- **POST** `/messages/` - Send message via REST API
- **GET** `/messages/online-users` - Get list of online users
- **PUT** `/messages/{message_id}` - Update message
- **DELETE** `/messages/{message_id}` - Delete message

## WebSocket Message Protocol

### Message Structure
All WebSocket messages follow this JSON structure:
```json
{
  "type": "message_type",
  "data": { /* type-specific data */ },
  "timestamp": "2023-12-01T10:30:00Z",
  "user_id": 123
}
```

### Message Types

#### 1. Chat Message
**Outgoing (Client → Server):**
```json
{
  "type": "chat_message",
  "data": {
    "recipient_id": 456,
    "content": "Hello, how are you?"
  },
  "timestamp": "2023-12-01T10:30:00Z",
  "user_id": 123
}
```

**Incoming (Server → Client):**
```json
{
  "type": "chat_message",
  "data": {
    "recipient_id": 456,
    "content": "Hello, how are you?",
    "message_id": 789
  },
  "timestamp": "2023-12-01T10:30:00Z",
  "user_id": 123
}
```

#### 2. Typing Indicator
**Outgoing:**
```json
{
  "type": "typing",
  "data": {
    "recipient_id": 456,
    "is_typing": true
  },
  "timestamp": "2023-12-01T10:30:00Z",
  "user_id": 123
}
```

**Incoming:**
```json
{
  "type": "typing",
  "data": {
    "recipient_id": 123,
    "is_typing": true
  },
  "timestamp": "2023-12-01T10:30:00Z",
  "user_id": 456
}
```

#### 3. Message Read Status
**Outgoing:**
```json
{
  "type": "message_read",
  "data": {
    "message_id": 789
  },
  "timestamp": "2023-12-01T10:30:00Z",
  "user_id": 123
}
```

#### 4. User Presence
**Incoming only:**
```json
{
  "type": "user_joined",
  "data": {
    "user_id": 456
  },
  "timestamp": "2023-12-01T10:30:00Z",
  "user_id": 456
}
```

```json
{
  "type": "user_left",
  "data": {
    "user_id": 456
  },
  "timestamp": "2023-12-01T10:30:00Z",
  "user_id": 456
}
```

#### 5. Connection Health
**Outgoing:**
```json
{
  "type": "ping",
  "timestamp": "2023-12-01T10:30:00Z",
  "user_id": 123
}
```

**Incoming:**
```json
{
  "type": "pong",
  "timestamp": "2023-12-01T10:30:00Z",
  "user_id": 123
}
```

#### 6. Error Messages
**Incoming only:**
```json
{
  "type": "error",
  "data": {
    "error": "Message processing failed",
    "details": "Database connection error"
  },
  "timestamp": "2023-12-01T10:30:00Z"
}
```

## Frontend Implementation Requirements

### 1. WebSocket Connection Management

#### Connection Establishment
```javascript
class ChatWebSocket {
  constructor(userId, onMessage, onConnect, onDisconnect, onError) {
    this.userId = userId;
    this.websocket = null;
    this.onMessage = onMessage;
    this.onConnect = onConnect;
    this.onDisconnect = onDisconnect;
    this.onError = onError;
    this.reconnectAttempts = 0;
    this.maxReconnectAttempts = 5;
    this.reconnectDelay = 1000; // Start with 1 second
  }

  connect() {
    const wsUrl = `ws://localhost:8000/messages/ws/${this.userId}`;
    this.websocket = new WebSocket(wsUrl);
    
    this.websocket.onopen = (event) => {
      this.reconnectAttempts = 0;
      this.reconnectDelay = 1000;
      this.onConnect(event);
      this.startHeartbeat();
    };
    
    this.websocket.onmessage = (event) => {
      const message = JSON.parse(event.data);
      this.onMessage(message);
    };
    
    this.websocket.onclose = (event) => {
      this.onDisconnect(event);
      this.stopHeartbeat();
      this.attemptReconnect();
    };
    
    this.websocket.onerror = (error) => {
      this.onError(error);
    };
  }

  disconnect() {
    if (this.websocket) {
      this.websocket.close();
      this.websocket = null;
    }
    this.stopHeartbeat();
  }

  sendMessage(message) {
    if (this.websocket && this.websocket.readyState === WebSocket.OPEN) {
      this.websocket.send(JSON.stringify(message));
      return true;
    }
    return false;
  }

  attemptReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      setTimeout(() => {
        this.reconnectAttempts++;
        this.connect();
      }, this.reconnectDelay);
      
      // Exponential backoff
      this.reconnectDelay = Math.min(this.reconnectDelay * 2, 30000);
    }
  }

  startHeartbeat() {
    this.heartbeatInterval = setInterval(() => {
      this.sendMessage({
        type: 'ping',
        timestamp: new Date().toISOString(),
        user_id: this.userId
      });
    }, 30000); // Every 30 seconds
  }

  stopHeartbeat() {
    if (this.heartbeatInterval) {
      clearInterval(this.heartbeatInterval);
      this.heartbeatInterval = null;
    }
  }
}
```

### 2. Chat Message Handling

#### Message State Management
```javascript
class ChatManager {
  constructor(userId) {
    this.userId = userId;
    this.conversations = new Map(); // Map<userId, Message[]>
    this.onlineUsers = new Set();
    this.typingUsers = new Map(); // Map<userId, timestamp>
    this.websocket = null;
  }

  initializeWebSocket() {
    this.websocket = new ChatWebSocket(
      this.userId,
      this.handleMessage.bind(this),
      this.handleConnect.bind(this),
      this.handleDisconnect.bind(this),
      this.handleError.bind(this)
    );
    this.websocket.connect();
  }

  handleMessage(message) {
    switch (message.type) {
      case 'chat_message':
        this.addMessage(message);
        break;
      case 'typing':
        this.handleTyping(message);
        break;
      case 'stop_typing':
        this.handleStopTyping(message);
        break;
      case 'user_joined':
        this.onlineUsers.add(message.data.user_id);
        this.notifyUserPresence(message.data.user_id, true);
        break;
      case 'user_left':
        this.onlineUsers.delete(message.data.user_id);
        this.notifyUserPresence(message.data.user_id, false);
        break;
      case 'message_read':
        this.markMessageAsRead(message.data.message_id);
        break;
      case 'error':
        this.handleError(message.data);
        break;
    }
  }

  sendMessage(recipientId, content) {
    const message = {
      type: 'chat_message',
      data: {
        recipient_id: recipientId,
        content: content
      },
      timestamp: new Date().toISOString(),
      user_id: this.userId
    };

    if (this.websocket.sendMessage(message)) {
      // Optimistically add to local state
      this.addMessage({
        ...message,
        data: { ...message.data, message_id: 'pending-' + Date.now() }
      });
      return true;
    }
    return false;
  }

  sendTypingIndicator(recipientId, isTyping) {
    const message = {
      type: 'typing',
      data: {
        recipient_id: recipientId,
        is_typing: isTyping
      },
      timestamp: new Date().toISOString(),
      user_id: this.userId
    };

    this.websocket.sendMessage(message);
  }

  markMessageAsRead(messageId) {
    const message = {
      type: 'message_read',
      data: {
        message_id: messageId
      },
      timestamp: new Date().toISOString(),
      user_id: this.userId
    };

    this.websocket.sendMessage(message);
  }
}
```

### 3. UI Components Specification

#### Chat Window Component
**Required Props:**
- `currentUserId`: Number - ID of the current user
- `recipientId`: Number - ID of the user being chatted with
- `onClose`: Function - Callback when chat window is closed

**Required State:**
- `messages`: Array - List of messages in conversation
- `inputValue`: String - Current message input value
- `isTyping`: Boolean - Whether recipient is typing
- `isConnected`: Boolean - WebSocket connection status
- `isLoading`: Boolean - Loading state for message history

**Required Methods:**
- `sendMessage()` - Send a chat message
- `loadMessageHistory()` - Load previous messages
- `handleTyping()` - Handle typing indicator
- `scrollToBottom()` - Scroll to latest message

#### Message Component
**Required Props:**
- `message`: Object - Message data
- `isOwn`: Boolean - Whether message is from current user
- `timestamp`: String - Message timestamp
- `isRead`: Boolean - Whether message has been read
- `onMarkAsRead`: Function - Callback to mark message as read

#### Typing Indicator Component
**Required Props:**
- `isVisible`: Boolean - Whether to show typing indicator
- `userName`: String - Name of user who is typing

#### Online Users List Component
**Required Props:**
- `users`: Array - List of online users
- `onUserClick`: Function - Callback when user is clicked to start chat

### 4. Error Handling

#### Connection Errors
```javascript
const ERROR_TYPES = {
  CONNECTION_FAILED: 'connection_failed',
  MESSAGE_SEND_FAILED: 'message_send_failed',
  AUTHENTICATION_FAILED: 'authentication_failed',
  SERVER_ERROR: 'server_error'
};

class ErrorHandler {
  static handleWebSocketError(error, chatManager) {
    console.error('WebSocket error:', error);
    
    // Show user-friendly error message
    chatManager.showNotification('Connection error. Attempting to reconnect...', 'error');
    
    // Log error for debugging
    this.logError('websocket_error', error);
  }

  static handleMessageSendError(message, chatManager) {
    // Remove optimistic message from UI
    chatManager.removeOptimisticMessage(message.id);
    
    // Show error notification
    chatManager.showNotification('Failed to send message. Please try again.', 'error');
    
    // Optionally retry sending
    chatManager.retryMessage(message);
  }

  static logError(type, error) {
    // Send error to logging service
    console.error(`[${type}]`, error);
  }
}
```

### 5. Performance Considerations

#### Message Virtualization
For conversations with many messages, implement virtual scrolling:
```javascript
// Use libraries like react-window or vue-virtual-scroller
// Only render visible messages to maintain performance
```

#### Message Caching
```javascript
class MessageCache {
  constructor(maxSize = 1000) {
    this.cache = new Map();
    this.maxSize = maxSize;
  }

  set(conversationId, messages) {
    if (this.cache.size >= this.maxSize) {
      // Remove oldest conversation
      const firstKey = this.cache.keys().next().value;
      this.cache.delete(firstKey);
    }
    this.cache.set(conversationId, messages);
  }

  get(conversationId) {
    return this.cache.get(conversationId) || [];
  }
}
```

### 6. Security Considerations

#### Input Sanitization
```javascript
function sanitizeMessage(content) {
  // Remove HTML tags and dangerous characters
  return content
    .replace(/<[^>]*>/g, '') // Remove HTML tags
    .replace(/javascript:/gi, '') // Remove javascript: URLs
    .trim()
    .substring(0, 1000); // Limit message length
}
```

#### Authentication
```javascript
// In production, use JWT tokens for authentication
class AuthenticatedWebSocket extends ChatWebSocket {
  constructor(userId, token, ...args) {
    super(userId, ...args);
    this.token = token;
  }

  connect() {
    // Include authentication token in connection
    const wsUrl = `ws://localhost:8000/messages/ws/${this.userId}?token=${this.token}`;
    // ... rest of connection logic
  }
}
```

### 7. Accessibility Requirements

#### Keyboard Navigation
- Tab navigation through chat interface
- Enter key to send messages
- Escape key to close chat windows

#### Screen Reader Support
- ARIA labels for all interactive elements
- Live regions for new messages
- Proper heading structure

#### Visual Indicators
- High contrast mode support
- Focus indicators
- Loading states
- Error states

### 8. Testing Requirements

#### Unit Tests
- WebSocket connection management
- Message sending/receiving
- Error handling
- State management

#### Integration Tests
- End-to-end message flow
- Multiple user scenarios
- Connection recovery
- Performance under load

#### Example Test Cases
```javascript
describe('ChatWebSocket', () => {
  test('should connect and send messages', async () => {
    const mockOnMessage = jest.fn();
    const chat = new ChatWebSocket(1, mockOnMessage);
    
    await chat.connect();
    expect(chat.websocket.readyState).toBe(WebSocket.OPEN);
    
    const message = { type: 'chat_message', data: { content: 'test' } };
    const sent = chat.sendMessage(message);
    expect(sent).toBe(true);
  });

  test('should handle connection errors gracefully', async () => {
    const mockOnError = jest.fn();
    const chat = new ChatWebSocket(1, null, null, null, mockOnError);
    
    // Simulate connection error
    chat.websocket.onerror(new Error('Connection failed'));
    expect(mockOnError).toHaveBeenCalled();
  });
});
```

## Implementation Checklist

### Phase 1: Basic Chat
- [ ] WebSocket connection management
- [ ] Send/receive messages
- [ ] Basic UI components
- [ ] Error handling

### Phase 2: Enhanced Features
- [ ] Typing indicators
- [ ] Message read status
- [ ] User presence
- [ ] Message history loading

### Phase 3: Advanced Features
- [ ] File sharing
- [ ] Message reactions
- [ ] Message search
- [ ] Push notifications

### Phase 4: Performance & Polish
- [ ] Message virtualization
- [ ] Offline support
- [ ] Performance optimization
- [ ] Accessibility compliance

## Browser Compatibility
- Chrome 60+
- Firefox 55+
- Safari 12+
- Edge 79+

## Dependencies
- WebSocket API (native browser support)
- JSON parsing (native)
- Optional: WebSocket polyfill for older browsers
- Optional: Virtual scrolling library for performance

This specification provides a complete foundation for implementing live chat functionality in any frontend framework (React, Vue, Angular, vanilla JavaScript, etc.).
