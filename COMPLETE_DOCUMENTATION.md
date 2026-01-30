# ePurse Chatbot System - Complete Documentation

## 📋 Table of Contents
1. [System Overview](#system-overview)
2. [Python Files & Commands](#python-files--commands)
3. [API Documentation](#api-documentation)
4. [Step-by-Step Setup](#step-by-step-setup)
5. [Test Cases](#test-cases)
6. [Troubleshooting](#troubleshooting)

---

## 🏗️ System Overview

### Architecture
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Mobile App    │    │    Website      │    │  Agent Portal   │
│   (Port 8001)   │    │   (Port 8002)   │    │   (Port 8002)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │  Support System │
                    │   (Port 5050)   │
                    └─────────────────┘
```

### Key Differences
| Feature | Mobile API | Website API |
|---------|------------|-------------|
| Agent Chat | ❌ Blocked | ✅ Enabled |
| Ticket System | ✅ Basic | ✅ Full |
| Agent Access | ❌ None | ✅ Full |
| Port | 8001 | 8002 |

---

## 🐍 Python Files & Commands

### Core Files
```bash
# Main API Files
mobile_chatbot_api.py      # Mobile API (No agent support)
website_chatbot_api.py     # Website API (Full agent support)

# Core Components
simple_chatbot_clean.py    # Main chatbot logic
simple_ticket_system.py    # Ticket management
```

### Running Commands

#### 1. Start Mobile API
```bash
python mobile_chatbot_api.py
# Runs on: http://localhost:8001
# Features: Chat, Tickets (No agent support)
```

#### 2. Start Website API
```bash
python website_chatbot_api.py
# Runs on: http://localhost:8002
# Features: Chat, Tickets, Agent Support
```

#### 3. Start Support Backend (Optional)
```bash
cd support_system_pg
python api_pg.py
# Runs on: http://localhost:5050
# Features: Agent queue management
```

#### 4. Start All Services
```bash
start_new_apis.bat
# Starts both APIs simultaneously
```

### Dependencies Installation
```bash
pip install -r requirements.txt
# Key packages: fastapi, uvicorn, pydantic, requests
```

---

## 🔌 API Documentation

### Mobile API (Port 8001)

#### Base URL: `http://192.168.1.26:8001`

#### Endpoints

##### 1. Health Check
```http
GET /health
Response: {"status": "ok", "service": "mobile_chatbot_api"}
```

##### 2. Chat
```http
POST /chat
Body: {
  "user_id": "string",
  "message": "string",
  "session_id": "string" (optional)
}
Response: {
  "success": true,
  "response": "string",
  "session_id": "string",
  "suggestions": ["string"]
}
```

##### 3. Create Ticket
```http
POST /ticket/create
Body: {
  "user_id": "string",
  "category": "string",
  "description": "string",
  "priority": "LOW|MEDIUM|HIGH"
}
```

##### 4. Get User Tickets
```http
GET /tickets/{user_id}
```

##### 5. Get Suggestions
```http
GET /suggestions/{user_id}
```

##### 6. Get Chat History
```http
GET /history/{user_id}?limit=50
```

### Website API (Port 8002)

#### Base URL: `http://192.168.1.26:8002`

#### All Mobile Endpoints + Agent Features

##### Agent Endpoints (Require Authentication)

##### 1. Start Agent Chat
```http
POST /agent/start_chat
Body: {
  "user_id": "string",
  "category": "string",
  "description": "string",
  "priority": "LOW|MEDIUM|HIGH"
}
```

##### 2. Agent Queue
```http
GET /agent/queue
Headers: {"Authorization": "Bearer agent_token"}
```

##### 3. Send Agent Message
```http
POST /agent/send_message
Headers: {"Authorization": "Bearer agent_token"}
Body: {
  "session_id": "string",
  "message": "string",
  "agent_id": "string"
}
```

##### 4. Get Session Messages
```http
GET /agent/session/{session_id}/messages
Headers: {"Authorization": "Bearer agent_token"}
```

#### Agent Tokens
```
agent_ahmed_token  -> Ahmed
agent_yusuf_token  -> Yusuf
agent_omar_token   -> Omar
agent_bilal_token  -> Bilal
agent_hamza_token  -> Hamza
agent_salman_token -> Salman
```

---

## 🚀 Step-by-Step Setup

### 1. Environment Setup
```bash
# Clone/Download project
cd "bot api"

# Install dependencies
pip install fastapi uvicorn pydantic requests

# Verify Python version
python --version  # Should be 3.7+
```

### 2. Start Services

#### Option A: Individual Services
```bash
# Terminal 1: Mobile API
python mobile_chatbot_api.py

# Terminal 2: Website API
python website_chatbot_api.py

# Terminal 3: Support Backend (Optional)
cd support_system_pg
python api_pg.py
```

#### Option B: Batch Start
```bash
# Windows
start_new_apis.bat

# Manual start
start cmd /k "python mobile_chatbot_api.py"
start cmd /k "python website_chatbot_api.py"
```

### 3. Verify Services
```bash
# Check Mobile API
curl http://localhost:8001/health

# Check Website API
curl http://localhost:8002/health
```

### 4. Access Documentation
```
Mobile API Docs:  http://localhost:8001/docs
Website API Docs: http://localhost:8002/docs
```

---

## 🧪 Test Cases

### PowerShell Test Scripts

#### 1. Simple Format Test
```powershell
# test_simple.ps1
$body = @{
    user_id = "test_user"
    message = "KYC"
} | ConvertTo-Json

$response = Invoke-RestMethod -Uri "http://192.168.1.26:8001/chat" -Method POST -Headers @{"Content-Type"="application/json"} -Body $body
Write-Host $response.response
```

#### 2. Run All Tests
```bash
.\run_api_tests.bat
# Choose: 1=Simple, 2=Mobile, 3=Website, 4=All
```

### Manual Test Cases

#### Mobile API Tests

##### Test 1: Basic Chat
```powershell
$body = @{
    user_id = "mobile_user_001"
    message = "Hello"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://192.168.1.26:8001/chat" -Method POST -Headers @{"Content-Type"="application/json"} -Body $body
```

##### Test 2: KYC Query
```powershell
$body = @{
    user_id = "mobile_user_001"
    message = "What is KYC?"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://192.168.1.26:8001/chat" -Method POST -Headers @{"Content-Type"="application/json"} -Body $body
```

##### Test 3: Agent Request (Should Block)
```powershell
$body = @{
    user_id = "mobile_user_001"
    message = "talk to agent"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://192.168.1.26:8001/chat" -Method POST -Headers @{"Content-Type"="application/json"} -Body $body
# Expected: "Agent chat is not available in the mobile app"
```

##### Test 4: Create Ticket
```powershell
$body = @{
    user_id = "mobile_user_001"
    category = "Technical Issue"
    description = "App crashes during money transfer"
    priority = "HIGH"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://192.168.1.26:8001/ticket/create" -Method POST -Headers @{"Content-Type"="application/json"} -Body $body
```

#### Website API Tests

##### Test 1: Basic Chat
```powershell
$body = @{
    user_id = "web_user_001"
    message = "Hello"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://192.168.1.26:8002/chat" -Method POST -Headers @{"Content-Type"="application/json"} -Body $body
```

##### Test 2: Agent Request (Should Work)
```powershell
$body = @{
    user_id = "web_user_001"
    message = "I need to talk to an agent"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://192.168.1.26:8002/chat" -Method POST -Headers @{"Content-Type"="application/json"} -Body $body
# Expected: Agent chat initiation response
```

##### Test 3: Start Agent Session
```powershell
$body = @{
    user_id = "web_user_001"
    category = "Account Issue"
    description = "Cannot access my account"
    priority = "MEDIUM"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://192.168.1.26:8002/agent/start_chat" -Method POST -Headers @{"Content-Type"="application/json"} -Body $body
```

##### Test 4: Agent Queue Access
```powershell
$headers = @{
    "Authorization" = "Bearer agent_ahmed_token"
}

Invoke-RestMethod -Uri "http://192.168.1.26:8002/agent/queue" -Method GET -Headers $headers
```

##### Test 5: Send Agent Message
```powershell
$headers = @{
    "Authorization" = "Bearer agent_ahmed_token"
    "Content-Type" = "application/json"
}

$body = @{
    session_id = "AGENT_web_user_001_20240122120000"
    message = "Hello! I'm Ahmed, how can I help you today?"
    agent_id = "ahmed"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://192.168.1.26:8002/agent/send_message" -Method POST -Headers $headers -Body $body
```

### Conversation Flow Tests

#### Normal Bot Conversation
```
User: "Hello"
Bot: "Welcome to ePurse! How can I help you today?"

User: "How do I send money?"
Bot: [Detailed money sending instructions]

User: "What is KYC?"
Bot: [KYC explanation and requirements]

User: "Check my balance"
Bot: [Balance checking instructions]
```

#### Live Agent Support (Website Only)
```
User: "I need help with my account"
Bot: "I can help with that! Would you like to chat with a live agent?"

User: "Yes, connect me to an agent"
Bot: "Connecting you to an agent... Please wait."
System: [Creates agent session]

Agent: "Hello! I'm Ahmed from ePurse support. How can I help you?"
User: "My account is locked"
Agent: "I can help you unlock your account. Let me check your details..."
```

#### Mobile Agent Block Test
```
User: "talk to agent"
Bot: "Agent chat is not available in the mobile app.

However, you can:
- Raise a ticket for support
- Get instant chatbot help
- Access all ePurse features

Type 'raise ticket' to create a support request!"
```

### Performance Tests

#### Load Test
```powershell
# Send 10 concurrent requests
1..10 | ForEach-Object -Parallel {
    $body = @{
        user_id = "load_test_$_"
        message = "Hello"
    } | ConvertTo-Json
    
    Invoke-RestMethod -Uri "http://192.168.1.26:8001/chat" -Method POST -Headers @{"Content-Type"="application/json"} -Body $body
}
```

#### Response Time Test
```powershell
Measure-Command {
    $body = @{
        user_id = "speed_test"
        message = "KYC"
    } | ConvertTo-Json
    
    Invoke-RestMethod -Uri "http://192.168.1.26:8001/chat" -Method POST -Headers @{"Content-Type"="application/json"} -Body $body
}
```

---

## 🔧 Troubleshooting

### Common Issues

#### 1. Port Already in Use
```bash
# Kill process on port 8001
netstat -ano | findstr :8001
taskkill /PID <PID> /F

# Or use different port
uvicorn mobile_chatbot_api:app --host 0.0.0.0 --port 8003
```

#### 2. Module Not Found
```bash
pip install -r requirements.txt
# Or install individually:
pip install fastapi uvicorn pydantic requests
```

#### 3. CORS Issues
```javascript
// Frontend: Add headers
fetch('http://192.168.1.26:8001/chat', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({
        user_id: 'test',
        message: 'hello'
    })
})
```

#### 4. Agent Authentication Failed
```powershell
# Use correct token format
$headers = @{
    "Authorization" = "Bearer agent_ahmed_token"
}
```

### Debug Commands

#### Check Service Status
```bash
# Windows
netstat -an | findstr :8001
netstat -an | findstr :8002

# Check process
tasklist | findstr python
```

#### View Logs
```bash
# Run with debug
python mobile_chatbot_api.py --log-level debug

# Or add logging
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Quick Fixes

#### Reset Everything
```bash
# Kill all Python processes
taskkill /f /im python.exe

# Restart services
python mobile_chatbot_api.py
python website_chatbot_api.py
```

#### Test Connectivity
```bash
# Test local
curl http://localhost:8001/health

# Test network
curl http://192.168.1.26:8001/health
```

---

## 📞 Support

### Service URLs
- Mobile API: `http://192.168.1.26:8001/docs`
- Website API: `http://192.168.1.26:8002/docs`
- Support Backend: `http://localhost:5050/docs`

### Test Scripts
- `test_simple.ps1` - Basic format test
- `test_mobile_api.ps1` - Full mobile testing
- `test_website_api.ps1` - Full website testing
- `run_api_tests.bat` - Interactive test runner

### Key Files
- `mobile_chatbot_api.py` - Mobile API server
- `website_chatbot_api.py` - Website API server
- `simple_chatbot_clean.py` - Core chatbot
- `simple_ticket_system.py` - Ticket system