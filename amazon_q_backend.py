"""
Backend API endpoints for Amazon Q Integration
Extends existing support system with required endpoints
"""

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Optional
import uuid
from datetime import datetime
import json

app = FastAPI(title="ePurse Amazon Q Backend", version="1.0.0")

# Data Models
class UserSessionRequest(BaseModel):
    user_id: str

class InAppChatRequest(BaseModel):
    user_id: str
    category: str
    description: str
    priority: str = "MEDIUM"
    user_name: str
    gender: str
    ref32: str

class SendMessageRequest(BaseModel):
    sender: str
    text: str

class SessionResponse(BaseModel):
    session_id: str
    ticket_id: str
    status: str
    operator_name: Optional[str] = None
    created_at: str
    category: Optional[str] = None

# In-memory storage (replace with your database)
sessions_db = {}
messages_db = {}
tickets_db = {}
operators = ["Ahmed", "Yusuf", "Omar", "Bilal", "Hamza", "Salman"]
operator_status = {op: "FREE" for op in operators}

@app.get("/support/user_sessions")
async def get_user_sessions(user_id: str) -> List[SessionResponse]:
    """Get all support sessions for a user"""
    
    user_sessions = []
    
    for session_id, session_data in sessions_db.items():
        if session_data.get("user_id") == user_id:
            user_sessions.append(SessionResponse(
                session_id=session_id,
                ticket_id=session_data.get("ticket_id", ""),
                status=session_data.get("status", "CLOSED"),
                operator_name=session_data.get("operator_name"),
                created_at=session_data.get("created_at", ""),
                category=session_data.get("category")
            ))
    
    # Sort by created_at (most recent first)
    user_sessions.sort(key=lambda x: x.created_at, reverse=True)
    
    return user_sessions

@app.post("/support/start_inapp_chat")
async def start_inapp_chat(request: InAppChatRequest) -> Dict:
    """Start new in-app chat session"""
    
    # Generate IDs
    session_id = str(uuid.uuid4())
    ticket_id = str(uuid.uuid4())
    
    # Find available operator
    assigned_operator = None
    for operator in operators:
        if operator_status[operator] == "FREE":
            assigned_operator = operator
            operator_status[operator] = "BUSY"
            break
    
    # Create session
    session_data = {
        "session_id": session_id,
        "ticket_id": ticket_id,
        "user_id": request.user_id,
        "user_name": request.user_name,
        "gender": request.gender,
        "ref32": request.ref32,
        "category": request.category,
        "description": request.description,
        "priority": request.priority,
        "status": "ACTIVE" if assigned_operator else "WAITING",
        "operator_name": assigned_operator,
        "created_at": datetime.now().isoformat(),
        "last_activity": datetime.now().isoformat()
    }
    
    sessions_db[session_id] = session_data
    
    # Create ticket
    tickets_db[ticket_id] = {
        "ticket_id": ticket_id,
        "user_id": request.user_id,
        "category": request.category,
        "description": request.description,
        "priority": request.priority,
        "status": "OPEN",
        "created_at": datetime.now().isoformat()
    }
    
    # Initialize messages
    messages_db[session_id] = []
    
    # Add system message
    if assigned_operator:
        system_msg = {
            "message_id": str(uuid.uuid4()),
            "sender": "system",
            "text": f"✅ Operator {assigned_operator} joined your chat.",
            "timestamp": datetime.now().isoformat()
        }
        messages_db[session_id].append(system_msg)
    else:
        system_msg = {
            "message_id": str(uuid.uuid4()),
            "sender": "system", 
            "text": "⏳ You are in queue. Please wait for an available operator.",
            "timestamp": datetime.now().isoformat()
        }
        messages_db[session_id].append(system_msg)
    
    return {
        "session_id": session_id,
        "ticket_id": ticket_id,
        "status": session_data["status"],
        "operator_name": assigned_operator,
        "queue_position": 1 if not assigned_operator else 0
    }

@app.get("/support/session/{session_id}")
async def get_session_details(session_id: str) -> Dict:
    """Get session details and messages"""
    
    if session_id not in sessions_db:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session_data = sessions_db[session_id]
    messages = messages_db.get(session_id, [])
    
    return {
        "session": session_data,
        "messages": messages,
        "ticket": tickets_db.get(session_data.get("ticket_id"), {})
    }

@app.post("/support/session/{session_id}/send")
async def send_message_to_session(session_id: str, request: SendMessageRequest) -> Dict:
    """Send message to active session"""
    
    if session_id not in sessions_db:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session_data = sessions_db[session_id]
    
    if session_data["status"] not in ["ACTIVE", "WAITING"]:
        raise HTTPException(status_code=400, detail="Session is closed")
    
    # Create message
    message = {
        "message_id": str(uuid.uuid4()),
        "sender": request.sender,
        "text": request.text,
        "timestamp": datetime.now().isoformat()
    }
    
    # Add to messages
    if session_id not in messages_db:
        messages_db[session_id] = []
    
    messages_db[session_id].append(message)
    
    # Update session activity
    sessions_db[session_id]["last_activity"] = datetime.now().isoformat()
    
    return {"message_id": message["message_id"], "status": "sent"}

@app.get("/support/session/{session_id}/context")
async def get_agent_context(session_id: str) -> Dict:
    """Get complete context for agent (ticket, customer, history)"""
    
    if session_id not in sessions_db:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session_data = sessions_db[session_id]
    ticket_data = tickets_db.get(session_data.get("ticket_id"), {})
    messages = messages_db.get(session_id, [])
    
    # Get customer's previous tickets
    user_id = session_data["user_id"]
    previous_tickets = []
    
    for ticket_id, ticket in tickets_db.items():
        if ticket.get("user_id") == user_id and ticket_id != session_data.get("ticket_id"):
            previous_tickets.append(ticket)
    
    # Sort by created_at (most recent first)
    previous_tickets.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    previous_tickets = previous_tickets[:5]  # Last 5 tickets
    
    return {
        "ticket": ticket_data,
        "customer": {
            "user_id": user_id,
            "name": session_data.get("user_name"),
            "gender": session_data.get("gender"),
            "ref32": session_data.get("ref32")
        },
        "session": session_data,
        "messages": messages,
        "previous_tickets": previous_tickets
    }

@app.post("/agent/suggest_response")
async def suggest_agent_response(request: Dict) -> Dict:
    """Generate RAG-powered response suggestion for agent"""
    
    session_id = request.get("session_id")
    customer_message = request.get("customer_message")
    
    if not session_id or not customer_message:
        raise HTTPException(status_code=400, detail="Missing session_id or customer_message")
    
    # Get session context
    context = await get_agent_context(session_id)
    
    # Simple rule-based suggestions (replace with RAG)
    category = context["ticket"].get("category", "").lower()
    message_lower = customer_message.lower()
    
    if "transfer" in category or "send money" in message_lower:
        suggested_response = """I understand you're having trouble with money transfer. Let me help you:

1. Please provide your Transaction ID (UTR number)
2. Confirm the recipient's phone number
3. Check if money was debited from your account

I'll investigate this immediately."""
        
        required_info = ["Transaction ID/UTR", "Recipient phone number", "Transfer amount"]
        next_steps = ["Verify transaction status", "Check recipient account", "Process refund if needed"]
    
    elif "payment" in category or "bill" in message_lower:
        suggested_response = """I can help you with your payment issue:

1. Please share the Bill Reference Number
2. Confirm the payment amount
3. Let me know the service provider

I'll check the payment status for you."""
        
        required_info = ["Bill Reference Number", "Payment amount", "Service provider"]
        next_steps = ["Check payment status", "Verify with biller", "Retry payment if failed"]
    
    elif "security" in category or "pin" in message_lower or "password" in message_lower:
        suggested_response = """For security concerns, I'll help you immediately:

1. Please verify your registered phone number
2. Confirm your account details
3. I'll guide you through secure recovery

Your account security is our priority."""
        
        required_info = ["Registered phone number", "Account verification"]
        next_steps = ["Verify identity", "Reset credentials", "Enable security features"]
    
    else:
        suggested_response = """Thank you for contacting ePurse support. I'm here to help:

1. Please provide more details about your issue
2. Share any error messages you received
3. Let me know when this problem started

I'll resolve this for you quickly."""
        
        required_info = ["Issue details", "Error messages", "When problem started"]
        next_steps = ["Gather information", "Diagnose issue", "Provide solution"]
    
    return {
        "suggested_response": suggested_response,
        "required_info": required_info,
        "next_steps": next_steps,
        "context_summary": f"Customer: {context['customer']['name']} | Category: {context['ticket'].get('category')} | Priority: {context['ticket'].get('priority')}"
    }

@app.post("/agent/assign")
async def assign_operator(request: Dict) -> Dict:
    """Manually assign operator to session"""
    
    session_id = request.get("session_id")
    operator_id = request.get("operator_id")
    
    if session_id not in sessions_db:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if operator_id not in operators:
        raise HTTPException(status_code=400, detail="Invalid operator")
    
    # Update session
    sessions_db[session_id]["operator_name"] = operator_id
    sessions_db[session_id]["status"] = "ACTIVE"
    operator_status[operator_id] = "BUSY"
    
    # Add system message
    system_msg = {
        "message_id": str(uuid.uuid4()),
        "sender": "system",
        "text": f"✅ Operator {operator_id} joined your chat.",
        "timestamp": datetime.now().isoformat()
    }
    
    if session_id not in messages_db:
        messages_db[session_id] = []
    
    messages_db[session_id].append(system_msg)
    
    return {"status": "assigned", "operator": operator_id}

@app.post("/agent/escalate")
async def escalate_session(request: Dict) -> Dict:
    """Escalate session to higher level"""
    
    session_id = request.get("session_id")
    level = request.get("level", "L2")
    reason = request.get("reason", "Customer request")
    
    if session_id not in sessions_db:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Update session
    sessions_db[session_id]["escalated_level"] = level
    sessions_db[session_id]["escalation_reason"] = reason
    
    # Add system message
    system_msg = {
        "message_id": str(uuid.uuid4()),
        "sender": "system",
        "text": f"🔺 Your chat has been escalated to {level} support. A senior agent will assist you shortly.",
        "timestamp": datetime.now().isoformat()
    }
    
    messages_db[session_id].append(system_msg)
    
    return {"status": "escalated", "level": level}

@app.get("/agent/queue")
async def get_agent_queue() -> Dict:
    """Get current agent queue status"""
    
    waiting_sessions = []
    active_sessions = []
    
    for session_id, session_data in sessions_db.items():
        if session_data["status"] == "WAITING":
            waiting_sessions.append({
                "session_id": session_id,
                "user_name": session_data.get("user_name"),
                "category": session_data.get("category"),
                "priority": session_data.get("priority"),
                "waiting_time": session_data.get("created_at")
            })
        elif session_data["status"] == "ACTIVE":
            active_sessions.append({
                "session_id": session_id,
                "user_name": session_data.get("user_name"),
                "operator_name": session_data.get("operator_name"),
                "category": session_data.get("category")
            })
    
    return {
        "waiting_queue": waiting_sessions,
        "active_sessions": active_sessions,
        "operator_status": operator_status,
        "queue_length": len(waiting_sessions)
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "active_sessions": len([s for s in sessions_db.values() if s["status"] == "ACTIVE"]),
        "waiting_queue": len([s for s in sessions_db.values() if s["status"] == "WAITING"])
    }

if __name__ == "__main__":
    import uvicorn
    
    # Add some test data
    test_session_id = str(uuid.uuid4())
    test_ticket_id = str(uuid.uuid4())
    
    sessions_db[test_session_id] = {
        "session_id": test_session_id,
        "ticket_id": test_ticket_id,
        "user_id": "cust_12345",
        "user_name": "Umar",
        "gender": "male",
        "ref32": "7f3c1a2e8b134d9fb2c3e56a8f91d2aa",
        "category": "Money Transfer Issue",
        "description": "Money debited but not received",
        "priority": "HIGH",
        "status": "CLOSED",
        "operator_name": "Ahmed",
        "created_at": "2024-01-15T10:30:00",
        "last_activity": "2024-01-15T11:45:00"
    }
    
    tickets_db[test_ticket_id] = {
        "ticket_id": test_ticket_id,
        "user_id": "cust_12345",
        "category": "Money Transfer Issue",
        "description": "Money debited but not received",
        "priority": "HIGH",
        "status": "RESOLVED",
        "created_at": "2024-01-15T10:30:00"
    }
    
    messages_db[test_session_id] = [
        {
            "message_id": str(uuid.uuid4()),
            "sender": "user",
            "text": "I sent money but recipient didn't receive it",
            "timestamp": "2024-01-15T10:31:00"
        },
        {
            "message_id": str(uuid.uuid4()),
            "sender": "operator",
            "text": "I'll help you with this. Please provide the transaction ID.",
            "timestamp": "2024-01-15T10:32:00"
        }
    ]
    
    print("🚀 Starting ePurse Amazon Q Backend...")
    print("📖 API Documentation: http://localhost:8001/docs")
    
    uvicorn.run(app, host="0.0.0.0", port=8001)