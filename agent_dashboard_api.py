"""
Agent Dashboard API - For Website Team Only
Handles agent-side functionality for customer support dashboard
"""

from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional, List, Dict
import requests
from datetime import datetime

app = FastAPI(
    title="ePurse Agent Dashboard API",
    description="Agent dashboard endpoints for website team - customer support interface",
    version="1.0.0"
)

# Add security scheme for Swagger UI
security = HTTPBearer()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Support backend URL - Your server IP address
SUPPORT_BACKEND = "http://localhost:5050"

# Agent authentication (simple token-based)
VALID_AGENT_TOKENS = {
    "agent_ahmed_token": {"agent_id": "ahmed", "name": "Ahmed"},
    "agent_yusuf_token": {"agent_id": "yusuf", "name": "Yusuf"},
    "agent_omar_token": {"agent_id": "omar", "name": "Omar"},
    "agent_bilal_token": {"agent_id": "bilal", "name": "Bilal"},
    "agent_hamza_token": {"agent_id": "hamza", "name": "Hamza"},
    "agent_salman_token": {"agent_id": "salman", "name": "Salman"}
}

class AgentMessage(BaseModel):
    session_id: str
    message: str
    agent_id: str

class SessionAssignment(BaseModel):
    session_id: str
    agent_id: str

class AgentResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Dict] = None

def verify_agent_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Verify agent authentication token"""
    token = credentials.credentials
    if token not in VALID_AGENT_TOKENS:
        raise HTTPException(status_code=401, detail="Invalid agent token")
    
    return VALID_AGENT_TOKENS[token]

@app.get("/")
def root():
    """Root endpoint"""
    return {"status": "ok", "service": "agent_dashboard_api", "version": "1.0.0"}

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "ok", "service": "agent_dashboard_api"}

@app.get("/agent/queue")
def get_agent_queue(agent: dict = Depends(verify_agent_token)):
    """
    Get pending customer sessions in queue
    Used by: Website team for agent dashboard
    """
    try:
        response = requests.get(f"{SUPPORT_BACKEND}/agent/queue")
        
        if response.status_code == 200:
            queue_data = response.json()
            return {
                "success": True,
                "queue": queue_data.get("queue", []),
                "total_waiting": len(queue_data.get("queue", [])),
                "agent_info": agent
            }
        else:
            return {
                "success": True,
                "queue": [],
                "total_waiting": 0,
                "agent_info": agent
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching queue: {str(e)}")

@app.get("/agent/my_sessions")
def get_agent_sessions(agent: dict = Depends(verify_agent_token)):
    """
    Get all active sessions assigned to this agent
    Used by: Website team for agent dashboard
    """
    try:
        response = requests.get(
            f"{SUPPORT_BACKEND}/agent/sessions",
            params={"agent_id": agent["agent_id"]}
        )
        
        if response.status_code == 200:
            sessions = response.json()
            return {
                "success": True,
                "sessions": sessions,
                "total_active": len(sessions),
                "agent_info": agent
            }
        else:
            return {
                "success": True,
                "sessions": [],
                "total_active": 0,
                "agent_info": agent
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching sessions: {str(e)}")

@app.post("/agent/assign", response_model=AgentResponse)
def assign_session_to_agent(assignment: SessionAssignment, agent: dict = Depends(verify_agent_token)):
    """
    Assign a pending session to agent
    Used by: Website team for agent dashboard
    """
    try:
        # Verify agent can only assign to themselves
        if assignment.agent_id != agent["agent_id"]:
            raise HTTPException(status_code=403, detail="Can only assign sessions to yourself")
        
        payload = {
            "session_id": assignment.session_id,
            "agent_id": assignment.agent_id,
            "agent_name": agent["name"]
        }
        
        response = requests.post(f"{SUPPORT_BACKEND}/agent/assign", json=payload)
        
        if response.status_code == 200:
            return AgentResponse(
                success=True,
                message="Session assigned successfully",
                data={"session_id": assignment.session_id}
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to assign session")
            
    except Exception as e:
        return AgentResponse(
            success=False,
            message=f"Error assigning session: {str(e)}"
        )

@app.get("/agent/session/{session_id}/context")
def get_session_context(session_id: str, agent: dict = Depends(verify_agent_token)):
    """
    Get complete context for a customer session (for agent)
    Used by: Website team for agent dashboard
    """
    try:
        response = requests.get(
            f"{SUPPORT_BACKEND}/agent/session/{session_id}/context",
            headers={"X-AGENT-ID": agent["agent_id"]}
        )
        
        if response.status_code == 200:
            context = response.json()
            return {
                "success": True,
                "context": context,
                "agent_info": agent
            }
        else:
            raise HTTPException(status_code=404, detail="Session not found or not assigned to you")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching context: {str(e)}")

@app.post("/agent/send_message", response_model=AgentResponse)
def send_agent_message(message_data: AgentMessage, agent: dict = Depends(verify_agent_token)):
    """
    Send agent message to customer
    Used by: Website team for agent dashboard
    """
    try:
        # Verify agent can only send from their own ID
        if message_data.agent_id != agent["agent_id"]:
            raise HTTPException(status_code=403, detail="Can only send messages as yourself")
        
        payload = {
            "sender": "operator",
            "text": message_data.message,
            "agent_id": agent["agent_id"],
            "agent_name": agent["name"]
        }
        
        response = requests.post(
            f"{SUPPORT_BACKEND}/support/session/{message_data.session_id}/send",
            json=payload
        )
        
        if response.status_code == 200:
            return AgentResponse(
                success=True,
                message="Message sent successfully"
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to send message")
            
    except Exception as e:
        return AgentResponse(
            success=False,
            message=f"Error sending message: {str(e)}"
        )

@app.get("/agent/session/{session_id}/messages")
def get_session_messages(session_id: str, agent: dict = Depends(verify_agent_token)):
    """
    Get all messages for a session (agent view)
    Used by: Website team for agent dashboard
    """
    try:
        response = requests.get(
            f"{SUPPORT_BACKEND}/support/session/{session_id}",
            headers={"X-AGENT-ID": agent["agent_id"]}
        )
        
        if response.status_code == 200:
            data = response.json()
            return {
                "success": True,
                "messages": data.get("messages", []),
                "session_info": {
                    "status": data.get("status"),
                    "customer_name": data.get("customer_name"),
                    "category": data.get("category"),
                    "priority": data.get("priority"),
                    "created_at": data.get("created_at")
                },
                "agent_info": agent
            }
        else:
            raise HTTPException(status_code=404, detail="Session not found")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching messages: {str(e)}")

@app.post("/agent/session/{session_id}/close")
def close_session(session_id: str, agent: dict = Depends(verify_agent_token)):
    """
    Close/resolve customer session
    Used by: Website team for agent dashboard
    """
    try:
        payload = {
            "agent_id": agent["agent_id"],
            "resolution": "Resolved by agent"
        }
        
        response = requests.post(
            f"{SUPPORT_BACKEND}/support/session/{session_id}/close",
            json=payload
        )
        
        if response.status_code == 200:
            return {
                "success": True,
                "message": "Session closed successfully"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to close session")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error closing session: {str(e)}")

@app.get("/agent/rag_suggest/{session_id}")
def get_rag_suggestion(session_id: str, agent: dict = Depends(verify_agent_token)):
    """
    Get RAG-powered response suggestion for agent
    Used by: Website team for agent dashboard
    """
    try:
        response = requests.get(
            f"{SUPPORT_BACKEND}/agent/rag_suggest/{session_id}",
            headers={"X-AGENT-ID": agent["agent_id"]}
        )
        
        if response.status_code == 200:
            suggestion = response.json()
            return {
                "success": True,
                "suggestion": suggestion.get("suggested_response"),
                "confidence": suggestion.get("confidence"),
                "sources": suggestion.get("sources", [])
            }
        else:
            return {
                "success": False,
                "message": "No suggestion available"
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting suggestion: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting ePurse Agent Dashboard API...")
    print("🌐 For Website Team Only")
    print("📖 Docs: http://127.0.0.1:8002/docs")
    uvicorn.run(app, host="0.0.0.0", port=8002)