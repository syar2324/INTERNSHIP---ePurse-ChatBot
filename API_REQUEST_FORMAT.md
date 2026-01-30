## API: POST http://192.168.1.26:8001/Retreive-Previous-chat

**Request Body:**
```json
{
  "cust_id": "CUST001"
}
```

**Response:**
```json
{
  "success": true,
  "cust_id": "CUST001",
  "total_sessions": 2,
  "chat_sessions": [
    {
      "session_id": "uuid-1",
      "title": "Balance Inquiry",
      "created_at": "2026-01-23T10:30:00",
      "updated_at": "2026-01-23T10:35:00", 
      "message_count": 4,
      "preview": "Hello, I need help with my balance...",
      "messages": [...]
    }
  ]
}
```