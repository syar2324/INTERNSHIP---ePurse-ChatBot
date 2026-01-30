"""
Customer Chat API - For App & Website Teams
Handles customer-side chat functionality for both mobile app and website
"""

from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict
import uuid
import requests
from datetime import datetime

app = FastAPI(
    title="ePurse Customer Chat API",
    description="Customer chat endpoints for mobile app and website integration",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Support backend URL - Your server IP address
SUPPORT_BACKEND = "http://localhost:5050"

class CustomerInfo(BaseModel):
    customer_id: str
    name: str
    gender: str  # male/female/other
    phone: Optional[str] = None
    email: Optional[str] = None

class ChatMessage(BaseModel):
    customer_id: str
    message: str
    session_id: Optional[str] = None

class StartChatRequest(BaseModel):
    customer_info: CustomerInfo
    category: str
    description: str
    priority: str = "MEDIUM"  # HIGH/MEDIUM/LOW

class ChatResponse(BaseModel):
    success: bool
    message: str
    session_id: Optional[str] = None
    data: Optional[Dict] = None

@app.get("/")
def root():
    """Root endpoint"""
    return {"status": "ok", "service": "customer_chat_api", "version": "1.0.0"}

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "ok", "service": "customer_chat_api"}

@app.post("/chat/start", response_model=ChatResponse)
def start_customer_chat(request: StartChatRequest):
    """
    Start new customer chat session
    Used by: App & Website teams
    """
    try:
        # Generate unique 32-digit customer reference
        customer_ref = uuid.uuid4().hex
        
        # Call support backend to create session
        payload = {
            "user_id": request.customer_info.customer_id,
            "category": request.category,
            "description": request.description,
            "priority": request.priority,
            "customer_name": request.customer_info.name,
            "customer_gender": request.customer_info.gender,
            "customer_ref": customer_ref
        }
        
        response = requests.post(f"{SUPPORT_BACKEND}/support/start_inapp_chat", json=payload)
        
        if response.status_code == 200:
            data = response.json()
            return ChatResponse(
                success=True,
                message="Chat session started successfully",
                session_id=data.get("session_id"),
                data={
                    "ticket_id": data.get("ticket_id"),
                    "customer_ref": customer_ref,
                    "queue_position": data.get("queue_position", 1)
                }
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to start chat session")
            
    except Exception as e:
        return ChatResponse(
            success=False,
            message=f"Error starting chat: {str(e)}"
        )

@app.post("/chat/send", response_model=ChatResponse)
def send_customer_message(message_data: ChatMessage):
    """
    Send customer message to active session
    Used by: App & Website teams
    """
    try:
        if not message_data.session_id:
            raise HTTPException(status_code=400, detail="Session ID required")
        
        payload = {
            "sender": "user",
            "text": message_data.message
        }
        
        response = requests.post(
            f"{SUPPORT_BACKEND}/support/session/{message_data.session_id}/send",
            json=payload
        )
        
        if response.status_code == 200:
            return ChatResponse(
                success=True,
                message="Message sent successfully"
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to send message")
            
    except Exception as e:
        return ChatResponse(
            success=False,
            message=f"Error sending message: {str(e)}"
        )

@app.get("/chat/messages/{session_id}")
def get_chat_messages(session_id: str, customer_id: str):
    """
    Get all messages for a chat session
    Used by: App & Website teams
    """
    try:
        response = requests.get(f"{SUPPORT_BACKEND}/support/session/{session_id}")
        
        if response.status_code == 200:
            data = response.json()
            return {
                "success": True,
                "messages": data.get("messages", []),
                "session_status": data.get("status"),
                "operator_name": data.get("operator_name")
            }
        else:
            raise HTTPException(status_code=404, detail="Session not found")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching messages: {str(e)}")

@app.get("/chat/sessions/{customer_id}")
def get_customer_sessions(customer_id: str):
    """
    Get all chat sessions for a customer
    Used by: App & Website teams
    """
    try:
        response = requests.get(f"{SUPPORT_BACKEND}/support/user_sessions/{customer_id}")
        
        if response.status_code == 200:
            sessions = response.json()
            return {
                "success": True,
                "sessions": sessions,
                "total_sessions": len(sessions)
            }
        else:
            return {
                "success": True,
                "sessions": [],
                "total_sessions": 0
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching sessions: {str(e)}")

@app.post("/chat/end/{session_id}")
def end_customer_chat(session_id: str, customer_id: str):
    """
    End customer chat session
    Used by: App & Website teams
    """
    try:
        response = requests.post(f"{SUPPORT_BACKEND}/support/session/{session_id}/close")
        
        if response.status_code == 200:
            return {
                "success": True,
                "message": "Chat session ended successfully"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to end chat session")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error ending chat: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting ePurse Customer Chat API...")
    print("📱 For App & Website Teams")
    print("📖 Docs: http://127.0.0.1:8001/docs")
    uvicorn.run(app, host="0.0.0.0", port=8001)