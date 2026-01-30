# ePurse Chatbot API Integration Guide

## 🎯 Overview

Two separate APIs for different teams:

1. **Customer Chat API** (Port 8001) - For App & Website Teams
2. **Agent Dashboard API** (Port 8002) - For Website Team Only

---

## 📱 Customer Chat API (Port 8001)
**For: App Team & Website Team**

### Base URL: `http://your-server:8001`

### 🔑 Key Endpoints

#### 1. Start Customer Chat
```http
POST /chat/start
Content-Type: application/json

{
  "customer_info": {
    "customer_id": "CUST001",
    "name": "Ahmed Ali",
    "gender": "male",
    "phone": "+966501234567",
    "email": "ahmed@example.com"
  },
  "category": "Money Transfer Issue",
  "description": "Cannot send money to friend",
  "priority": "HIGH"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Chat session started successfully",
  "session_id": "sess_123456",
  "data": {
    "ticket_id": "TKT_789",
    "customer_ref": "32-digit-reference",
    "queue_position": 1
  }
}
```

#### 2. Send Customer Message
```http
POST /chat/send
Content-Type: application/json

{
  "customer_id": "CUST001",
  "message": "I need help with my transaction",
  "session_id": "sess_123456"
}
```

#### 3. Get Chat Messages
```http
GET /chat/messages/{session_id}?customer_id=CUST001
```

**Response:**
```json
{
  "success": true,
  "messages": [
    {
      "sender": "user",
      "text": "I need help",
      "timestamp": "2024-01-20T10:30:00Z"
    },
    {
      "sender": "operator",
      "text": "How can I help you?",
      "timestamp": "2024-01-20T10:31:00Z",
      "operator_name": "Ahmed"
    }
  ],
  "session_status": "ACTIVE",
  "operator_name": "Ahmed"
}
```

#### 4. Get Customer Sessions
```http
GET /chat/sessions/{customer_id}
```

#### 5. End Chat
```http
POST /chat/end/{session_id}?customer_id=CUST001
```

---

## 🌐 Agent Dashboard API (Port 8002)
**For: Website Team Only**

### Base URL: `http://your-server:8002`

### 🔐 Authentication
All endpoints require agent token in header:
```http
Authorization: Bearer agent_ahmed_token
```

**Available Agent Tokens:**
- `agent_ahmed_token` (Ahmed)
- `agent_yusuf_token` (Yusuf)
- `agent_omar_token` (Omar)
- `agent_bilal_token` (Bilal)
- `agent_hamza_token` (Hamza)
- `agent_salman_token` (Salman)

### 🔑 Key Endpoints

#### 1. Get Queue (Pending Customers)
```http
GET /agent/queue
Authorization: Bearer agent_ahmed_token
```

**Response:**
```json
{
  "success": true,
  "queue": [
    {
      "session_id": "sess_123",
      "customer_name": "Ahmed Ali",
      "category": "Money Transfer Issue",
      "priority": "HIGH",
      "waiting_time": "2 minutes",
      "customer_ref": "32-digit-ref"
    }
  ],
  "total_waiting": 1,
  "agent_info": {
    "agent_id": "ahmed",
    "name": "Ahmed"
  }
}
```

#### 2. Get My Active Sessions
```http
GET /agent/my_sessions
Authorization: Bearer agent_ahmed_token
```

#### 3. Assign Session to Me
```http
POST /agent/assign
Authorization: Bearer agent_ahmed_token
Content-Type: application/json

{
  "session_id": "sess_123456",
  "agent_id": "ahmed"
}
```

#### 4. Get Session Context (Customer Details)
```http
GET /agent/session/{session_id}/context
Authorization: Bearer agent_ahmed_token
```

**Response:**
```json
{
  "success": true,
  "context": {
    "customer": {
      "name": "Ahmed Ali",
      "customer_id": "CUST001",
      "customer_ref": "32-digit-ref",
      "phone": "+966501234567"
    },
    "ticket": {
      "category": "Money Transfer Issue",
      "description": "Cannot send money",
      "priority": "HIGH",
      "created_at": "2024-01-20T10:00:00Z"
    },
    "previous_tickets": [
      {
        "ticket_id": "TKT_456",
        "category": "Bill Payment",
        "status": "RESOLVED",
        "created_at": "2024-01-15T14:00:00Z"
      }
    ]
  }
}
```

#### 5. Send Agent Message
```http
POST /agent/send_message
Authorization: Bearer agent_ahmed_token
Content-Type: application/json

{
  "session_id": "sess_123456",
  "message": "Hello! I'm Ahmed, how can I help you today?",
  "agent_id": "ahmed"
}
```

#### 6. Get RAG Suggestion
```http
GET /agent/rag_suggest/{session_id}
Authorization: Bearer agent_ahmed_token
```

**Response:**
```json
{
  "success": true,
  "suggestion": "To resolve money transfer issues, please check: 1) Transaction ID 2) Recipient details 3) Available balance",
  "confidence": "high",
  "sources": ["money_transfer_guide", "troubleshooting_steps"]
}
```

#### 7. Close Session
```http
POST /agent/session/{session_id}/close
Authorization: Bearer agent_ahmed_token
```

---

## 🚀 Quick Start

### 1. Start APIs
```bash
# Terminal 1: Customer Chat API
python customer_chat_api.py

# Terminal 2: Agent Dashboard API  
python agent_dashboard_api.py

# Terminal 3: Support Backend (Required)
cd support_system_pg
python api_pg.py
```

### 2. Test Customer Flow (App/Website)
```javascript
// 1. Start chat
const chatResponse = await fetch('http://localhost:8001/chat/start', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    customer_info: {
      customer_id: "CUST001",
      name: "Ahmed Ali", 
      gender: "male"
    },
    category: "Money Transfer Issue",
    description: "Cannot send money"
  })
});

const { session_id } = await chatResponse.json();

// 2. Send message
await fetch('http://localhost:8001/chat/send', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    customer_id: "CUST001",
    message: "I need help with my transaction",
    session_id: session_id
  })
});

// 3. Get messages
const messages = await fetch(`http://localhost:8001/chat/messages/${session_id}?customer_id=CUST001`);
```

### 3. Test Agent Flow (Website Only)
```javascript
// 1. Get queue
const queue = await fetch('http://localhost:8002/agent/queue', {
  headers: { 'Authorization': 'Bearer agent_ahmed_token' }
});

// 2. Assign session
await fetch('http://localhost:8002/agent/assign', {
  method: 'POST',
  headers: { 
    'Authorization': 'Bearer agent_ahmed_token',
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    session_id: "sess_123456",
    agent_id: "ahmed"
  })
});

// 3. Send agent message
await fetch('http://localhost:8002/agent/send_message', {
  method: 'POST',
  headers: { 
    'Authorization': 'Bearer agent_ahmed_token',
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    session_id: "sess_123456",
    message: "Hello! How can I help you?",
    agent_id: "ahmed"
  })
});
```

---

## 📋 Integration Checklist

### App Team:
- [ ] Integrate customer chat start endpoint
- [ ] Implement message sending/receiving
- [ ] Handle session management
- [ ] Show chat history
- [ ] Handle connection errors

### Website Team (Customer Side):
- [ ] Same as App Team requirements
- [ ] Responsive web design for chat

### Website Team (Agent Dashboard):
- [ ] Agent authentication system
- [ ] Queue management interface
- [ ] Session assignment functionality
- [ ] Real-time message interface
- [ ] Customer context display
- [ ] RAG suggestion integration
- [ ] Session closure handling

---

## 🔧 Error Handling

All APIs return consistent error format:
```json
{
  "success": false,
  "message": "Error description",
  "error_code": "SPECIFIC_ERROR_CODE"
}
```

Common HTTP status codes:
- `200` - Success
- `400` - Bad Request (missing/invalid data)
- `401` - Unauthorized (invalid agent token)
- `403` - Forbidden (permission denied)
- `404` - Not Found (session/customer not found)
- `500` - Internal Server Error

---

## 📞 Support

For integration support:
- API Documentation: `http://localhost:8001/docs` & `http://localhost:8002/docs`
- Test the APIs using the interactive docs
- Check backend logs for debugging

**Ready for integration! 🚀**