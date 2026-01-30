# ePurse Mobile API Documentation
**For Mobile App Development Team**

## Base URL
```
http://192.168.1.26:8003
```

## API Endpoints

### 1. Health Check
- **Method:** GET
- **URL:** `/health`
- **Response:** `{"status": "ok", "service": "mobile_chatbot_api"}`

### 2. Chat with Bot
- **Method:** POST
- **URL:** `/chat`
- **Headers:** `Content-Type: application/json`
- **Body:**
```json
{
  "user_id": "string",
  "message": "string", 
  "session_id": "string (optional)"
}
```
- **Response:**
```json
{
  "success": true,
  "response": "Bot response text",
  "session_id": "session_id",
  "suggestions": ["suggestion1", "suggestion2"]
}
```

### 3. Create Support Ticket
- **Method:** POST
- **URL:** `/ticket/create`
- **Headers:** `Content-Type: application/json`
- **Body:**
```json
{
  "user_id": "string",
  "category": "string",
  "description": "string",
  "priority": "LOW|MEDIUM|HIGH"
}
```

### 4. Get User Tickets
- **Method:** GET
- **URL:** `/tickets/{user_id}`
- **Response:** List of user tickets

### 5. Get Ticket Details
- **Method:** GET
- **URL:** `/ticket/{ticket_id}?user_id={user_id}`
- **Response:** Specific ticket details

### 6. Get Suggestions
- **Method:** GET
- **URL:** `/suggestions/{user_id}`
- **Response:** Smart suggestions and quick replies

### 7. Get Chat History
- **Method:** GET
- **URL:** `/history/{user_id}?limit=50`
- **Response:** User's chat history

## Sample Test Messages
- "Hello, I need help with my balance"
- "How to send money?"
- "I want to register"
- "Check my transaction history"
- "raise ticket"

## Important Notes
- Agent chat is NOT available in mobile API
- Users can only raise tickets for support
- All responses are emoji-free for mobile compatibility
- Replace `CUST001` with actual user IDs
- Replace `TICKET_ID` with actual ticket IDs

## Error Handling
All endpoints return proper HTTP status codes and error messages in JSON format.