# New ePurse Chatbot API Structure

## Overview
Replaced the previous `customer_chat_api.py` and `agent_dashboard_api.py` with two new specialized APIs:

### 1. Mobile Chatbot API (`mobile_chatbot_api.py`)
**Port: 8001**
**Target: Mobile App Development Team**

#### Features:
- ✅ Full chatbot functionality
- ✅ Ticket creation and management
- ✅ Chat history and suggestions
- ❌ **NO agent support** (blocked for mobile)

#### Key Endpoints:
```
POST /chat                    - Chat with bot
POST /ticket/create          - Create support ticket
GET  /tickets/{user_id}      - Get user tickets
GET  /ticket/{ticket_id}     - Get ticket details
GET  /suggestions/{user_id}  - Get smart suggestions
GET  /history/{user_id}      - Get chat history
```

#### Agent Chat Handling:
When users request agent chat, they get:
```
🚫 Agent chat is not available in the mobile app.

📱 However, you can:
✅ Raise a ticket for support
✅ Get instant chatbot help
✅ Access all ePurse features

💡 Type 'raise ticket' to create a support request!
```

---

### 2. Website Chatbot API (`website_chatbot_api.py`)
**Port: 8002**
**Target: Website Development Team**

#### Features:
- ✅ Full chatbot functionality
- ✅ Ticket creation and management
- ✅ **Agent support and interaction**
- ✅ Agent dashboard functionality
- ✅ Chat history and suggestions

#### Customer Endpoints:
```
POST /chat                    - Chat with bot (includes agent support)
POST /agent/start_chat       - Start agent chat session
POST /ticket/create          - Create support ticket
GET  /tickets/{user_id}      - Get user tickets
GET  /ticket/{ticket_id}     - Get ticket details
GET  /suggestions/{user_id}  - Get smart suggestions
GET  /history/{user_id}      - Get chat history
```

#### Agent Endpoints (Requires Authentication):
```
GET  /agent/queue            - Get pending customer sessions
GET  /agent/my_sessions      - Get agent's active sessions
POST /agent/send_message     - Send message to customer
GET  /agent/session/{id}/messages - Get session messages
```

#### Agent Authentication:
Uses Bearer tokens:
- `agent_ahmed_token`
- `agent_yusuf_token`
- `agent_omar_token`
- `agent_bilal_token`
- `agent_hamza_token`
- `agent_salman_token`

---

## Key Requirements Met

### ✅ Requirement 1: Mobile App Team
- Gets full chatbot API without agent support
- Users can raise tickets but cannot chat with agents
- Clean, focused API for mobile development

### ✅ Requirement 2: Website Team  
- Gets full chatbot API with agent support
- Users can raise tickets AND chat with agents
- Agents can only interact through website interface

### ✅ Requirement 3: Ticket System
- Both mobile and website users can raise tickets
- Tickets are managed consistently across platforms

### ✅ Requirement 4: Agent Interaction
- Agent conversations only happen on website
- Mobile users are redirected to ticket system
- Agents have full dashboard functionality on website

---

## Usage Instructions

### Starting the APIs:
```bash
# Run the startup script
start_new_apis.bat

# Or run individually:
python mobile_chatbot_api.py    # Port 8001
python website_chatbot_api.py   # Port 8002
```

### API Documentation:
- Mobile API: http://localhost:8001/docs
- Website API: http://localhost:8002/docs

### Testing:

#### Mobile API Test:
```bash
curl -X POST "http://localhost:8001/chat" \
  -H "Content-Type: application/json" \
  -d '{"user_id": "mobile_user_001", "message": "talk to agent"}'
```

#### Website API Test:
```bash
curl -X POST "http://localhost:8002/chat" \
  -H "Content-Type: application/json" \
  -d '{"user_id": "web_user_001", "message": "talk to agent"}'
```

---

## Migration from Old APIs

### Old Structure:
- `customer_chat_api.py` - Customer functionality
- `agent_dashboard_api.py` - Agent functionality

### New Structure:
- `mobile_chatbot_api.py` - Mobile team (no agent support)
- `website_chatbot_api.py` - Website team (with agent support)

### Benefits:
1. **Clear Separation**: Mobile vs Website functionality
2. **Focused APIs**: Each team gets exactly what they need
3. **Better Security**: Agent features only on website
4. **Easier Maintenance**: Separate codebases for different use cases
5. **Scalability**: Can evolve each API independently

---

## File Structure
```
bot api/
├── mobile_chatbot_api.py      # Mobile API (Port 8001)
├── website_chatbot_api.py     # Website API (Port 8002)
├── start_new_apis.bat         # Startup script
├── simple_chatbot.py          # Core chatbot logic
├── simple_ticket_system.py    # Ticket management
└── support_system_pg/         # Database support
```

---

## Next Steps

1. **Test both APIs** with your teams
2. **Update mobile app** to use Port 8001
3. **Update website** to use Port 8002
4. **Remove old APIs** once migration is complete
5. **Configure production URLs** in both APIs

The new structure provides exactly what you requested: separate APIs for mobile and website teams with appropriate functionality for each platform.