"""
Amazon Q Integration Logic for ePurse Banking Bot
Complete implementation for customer handoff, session management, and agent support
"""

import uuid
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
import requests

class AmazonQIntegration:
    """Main class handling all Amazon Q integration logic"""
    
    def __init__(self, support_backend_url: str = "http://localhost:8001"):
        self.support_backend_url = support_backend_url
    
    def generate_32_digit_ref(self) -> str:
        """Generate unique 32-digit customer reference ID"""
        return uuid.uuid4().hex
    
    def create_welcome_message(self, name: str, gender: str, ref32: str) -> str:
        """Generate personalized welcome message based on gender"""
        
        # Gender-based greeting
        if gender.lower() == "male":
            greeting = f"Assalamu Alaikum Mr. {name}"
        elif gender.lower() == "female":
            greeting = f"Assalamu Alaikum Ms. {name}"
        else:
            greeting = f"Assalamu Alaikum {name}"
        
        welcome_msg = f"""🤖 Welcome to ePurse Assistant! 🚀
{greeting} 👋

🆔 Your Support Reference ID:
{ref32}

✅ I'm ready to help you with:
• Wallet & Balance
• Money Transfer
• Recharge & Bills
• KYC / Verification
• Complaints & Live Agent Support

How can I help you today?"""
        
        return welcome_msg
    
    def get_user_sessions(self, external_user_id: str) -> List[Dict]:
        """Fetch all previous support sessions for user"""
        try:
            response = requests.get(
                f"{self.support_backend_url}/support/user_sessions",
                params={"user_id": external_user_id}
            )
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Error fetching user sessions: {e}")
            return []
    
    def get_session_messages(self, session_id: str) -> Dict:
        """Get chat messages for a specific session"""
        try:
            response = requests.get(
                f"{self.support_backend_url}/support/session/{session_id}"
            )
            if response.status_code == 200:
                return response.json()
            return {}
        except Exception as e:
            print(f"Error fetching session messages: {e}")
            return {}
    
    def start_inapp_chat(self, user_data: Dict) -> Dict:
        """Start new live agent chat session"""
        payload = {
            "user_id": user_data["external_user_id"],
            "category": user_data.get("category", "General Support"),
            "description": user_data.get("description", "Customer needs assistance"),
            "priority": user_data.get("priority", "MEDIUM"),
            "user_name": user_data["name"],
            "gender": user_data["gender"],
            "ref32": user_data["ref32"]
        }
        
        try:
            response = requests.post(
                f"{self.support_backend_url}/support/start_inapp_chat",
                json=payload
            )
            if response.status_code == 200:
                return response.json()
            return {"error": "Failed to start chat"}
        except Exception as e:
            print(f"Error starting chat: {e}")
            return {"error": str(e)}
    
    def send_message_to_session(self, session_id: str, message: str) -> bool:
        """Send user message to active session"""
        payload = {
            "sender": "user",
            "text": message
        }
        
        try:
            response = requests.post(
                f"{self.support_backend_url}/support/session/{session_id}/send",
                json=payload
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Error sending message: {e}")
            return False

class AmazonQFlowHandler:
    """Handles conversation flows for Amazon Q"""
    
    def __init__(self):
        self.integration = AmazonQIntegration()
    
    def handle_chat_start(self, session_attributes: Dict) -> Dict:
        """Handle initial chat start from app/website"""
        
        # Extract user data from session attributes
        external_user_id = session_attributes.get("external_user_id")
        name = session_attributes.get("name")
        gender = session_attributes.get("gender", "other")
        
        if not external_user_id or not name:
            return {
                "message": "❌ Missing user information. Please restart from the app.",
                "end_session": True
            }
        
        # Generate 32-digit reference
        ref32 = self.integration.generate_32_digit_ref()
        
        # Store in session for future use
        session_attributes["ref32"] = ref32
        
        # Create welcome message
        welcome_msg = self.integration.create_welcome_message(name, gender, ref32)
        
        return {
            "message": welcome_msg,
            "session_attributes": session_attributes,
            "show_options": True,
            "options": [
                {"text": "✅ Resume previous chats", "value": "resume_chats"},
                {"text": "🆕 Start new issue", "value": "new_issue"}
            ]
        }
    
    def handle_resume_chats(self, session_attributes: Dict) -> Dict:
        """Handle resume previous chats flow"""
        
        external_user_id = session_attributes.get("external_user_id")
        sessions = self.integration.get_user_sessions(external_user_id)
        
        if not sessions:
            return {
                "message": "No previous chats found. Let's start a new support request.",
                "show_options": True,
                "options": [
                    {"text": "🆕 Start new ticket", "value": "new_issue"}
                ]
            }
        
        # Show recent sessions (last 5)
        recent_sessions = sessions[:5]
        options = []
        
        message = "📋 Your recent support chats:\n\n"
        
        for i, session in enumerate(recent_sessions, 1):
            status_emoji = "🟢" if session["status"] == "ACTIVE" else "🔴"
            operator_info = f" with {session.get('operator_name', 'Agent')}" if session.get('operator_name') else ""
            
            message += f"{i}. {status_emoji} {session.get('category', 'Support')}{operator_info}\n"
            message += f"   Status: {session['status']} | {session.get('created_at', '')}\n\n"
            
            options.append({
                "text": f"{i}. {session.get('category', 'Support')} ({session['status']})",
                "value": f"select_session_{session['session_id']}"
            })
        
        options.append({"text": "🆕 Start new issue instead", "value": "new_issue"})
        
        return {
            "message": message,
            "show_options": True,
            "options": options
        }
    
    def handle_session_selection(self, session_id: str, session_attributes: Dict) -> Dict:
        """Handle when user selects a previous session"""
        
        session_data = self.integration.get_session_messages(session_id)
        
        if not session_data:
            return {
                "message": "❌ Could not load chat history. Please try again.",
                "show_options": True,
                "options": [
                    {"text": "🔄 Try again", "value": "resume_chats"},
                    {"text": "🆕 Start new issue", "value": "new_issue"}
                ]
            }
        
        # Store current session in attributes
        session_attributes["current_session_id"] = session_id
        
        # Format chat history
        messages = session_data.get("messages", [])
        last_messages = messages[-10:] if len(messages) > 10 else messages
        
        history_text = "📜 Chat History (last 10 messages):\n\n"
        
        for msg in last_messages:
            sender = "👤 You" if msg["sender"] == "user" else f"👨‍💼 {msg.get('operator_name', 'Agent')}"
            history_text += f"{sender}: {msg['text']}\n"
        
        history_text += "\n✅ You can continue this conversation below:"
        
        return {
            "message": history_text,
            "session_attributes": session_attributes,
            "continue_chat": True
        }
    
    def handle_new_issue(self, session_attributes: Dict) -> Dict:
        """Handle starting new support issue"""
        
        return {
            "message": """🎫 Let's create a new support ticket.

Please select your issue category:""",
            "show_options": True,
            "options": [
                {"text": "💰 Money Transfer Issue", "value": "category_transfer"},
                {"text": "💳 Payment/Bill Issue", "value": "category_payment"},
                {"text": "🔐 Account/Security Issue", "value": "category_security"},
                {"text": "📱 App/Technical Issue", "value": "category_technical"},
                {"text": "📞 Talk to Live Agent", "value": "category_agent"},
                {"text": "❓ Other Issue", "value": "category_other"}
            ]
        }
    
    def handle_category_selection(self, category: str, session_attributes: Dict) -> Dict:
        """Handle category selection and create ticket"""
        
        category_map = {
            "category_transfer": "Money Transfer Issue",
            "category_payment": "Payment/Bill Issue", 
            "category_security": "Account/Security Issue",
            "category_technical": "App/Technical Issue",
            "category_agent": "Live Agent Support",
            "category_other": "Other Issue"
        }
        
        selected_category = category_map.get(category, "General Support")
        session_attributes["selected_category"] = selected_category
        
        if category == "category_agent":
            # Direct to live agent
            return self.start_live_agent_chat(session_attributes)
        
        return {
            "message": f"""📝 Category: {selected_category}

Please describe your issue in detail:
(Type your message below)""",
            "session_attributes": session_attributes,
            "wait_for_input": True,
            "next_action": "create_ticket"
        }
    
    def start_live_agent_chat(self, session_attributes: Dict) -> Dict:
        """Start live agent chat session"""
        
        user_data = {
            "external_user_id": session_attributes["external_user_id"],
            "name": session_attributes["name"],
            "gender": session_attributes["gender"],
            "ref32": session_attributes["ref32"],
            "category": session_attributes.get("selected_category", "Live Agent Support"),
            "description": "Customer requested live agent support",
            "priority": "HIGH"
        }
        
        result = self.integration.start_inapp_chat(user_data)
        
        if "error" in result:
            return {
                "message": f"❌ Could not connect to live agent: {result['error']}",
                "show_options": True,
                "options": [
                    {"text": "🔄 Try again", "value": "category_agent"},
                    {"text": "🤖 Continue with bot", "value": "new_issue"}
                ]
            }
        
        session_attributes["current_session_id"] = result.get("session_id")
        
        return {
            "message": """🔄 Connecting you to a live agent...

⏳ Please wait while we find an available operator.
You will be notified when an agent joins the chat.

📋 Your ticket has been created with:
- Priority: HIGH
- Category: Live Agent Support
- Reference: """ + session_attributes["ref32"],
            "session_attributes": session_attributes,
            "live_agent_mode": True
        }
    
    def handle_user_message(self, message: str, session_attributes: Dict) -> Dict:
        """Handle user message in active session"""
        
        current_session_id = session_attributes.get("current_session_id")
        
        if current_session_id:
            # Send to active session
            success = self.integration.send_message_to_session(current_session_id, message)
            
            if success:
                return {
                    "message": "✅ Message sent to agent. Please wait for response...",
                    "session_attributes": session_attributes
                }
            else:
                return {
                    "message": "❌ Failed to send message. Please try again.",
                    "session_attributes": session_attributes
                }
        
        # Handle ticket creation
        next_action = session_attributes.get("next_action")
        
        if next_action == "create_ticket":
            return self.create_ticket_with_description(message, session_attributes)
        
        # Default bot response
        return {
            "message": "I understand you need help. Please select an option:",
            "show_options": True,
            "options": [
                {"text": "✅ Resume previous chats", "value": "resume_chats"},
                {"text": "🆕 Start new issue", "value": "new_issue"}
            ]
        }
    
    def create_ticket_with_description(self, description: str, session_attributes: Dict) -> Dict:
        """Create ticket with user description"""
        
        user_data = {
            "external_user_id": session_attributes["external_user_id"],
            "name": session_attributes["name"],
            "gender": session_attributes["gender"],
            "ref32": session_attributes["ref32"],
            "category": session_attributes["selected_category"],
            "description": description,
            "priority": "MEDIUM"
        }
        
        result = self.integration.start_inapp_chat(user_data)
        
        if "error" in result:
            return {
                "message": f"❌ Could not create ticket: {result['error']}",
                "show_options": True,
                "options": [
                    {"text": "🔄 Try again", "value": "new_issue"}
                ]
            }
        
        session_attributes["current_session_id"] = result.get("session_id")
        
        return {
            "message": f"""✅ Ticket created successfully!

📋 Ticket Details:
- Category: {session_attributes['selected_category']}
- Description: {description}
- Reference: {session_attributes['ref32']}

🔄 Connecting you to an agent...
Please wait for operator assignment.""",
            "session_attributes": session_attributes,
            "live_agent_mode": True
        }

# Amazon Q Integration Entry Point
def amazon_q_handler(event: Dict, context: Any) -> Dict:
    """Main entry point for Amazon Q integration"""
    
    flow_handler = AmazonQFlowHandler()
    
    # Extract data from Amazon Q event
    user_input = event.get("inputTranscript", "")
    session_attributes = event.get("sessionAttributes", {})
    intent_name = event.get("currentIntent", {}).get("name", "")
    
    # Handle different flows
    if not session_attributes.get("initialized"):
        # First time chat start
        session_attributes["initialized"] = True
        return flow_handler.handle_chat_start(session_attributes)
    
    elif user_input == "resume_chats":
        return flow_handler.handle_resume_chats(session_attributes)
    
    elif user_input == "new_issue":
        return flow_handler.handle_new_issue(session_attributes)
    
    elif user_input.startswith("select_session_"):
        session_id = user_input.replace("select_session_", "")
        return flow_handler.handle_session_selection(session_id, session_attributes)
    
    elif user_input.startswith("category_"):
        return flow_handler.handle_category_selection(user_input, session_attributes)
    
    else:
        # Handle regular user message
        return flow_handler.handle_user_message(user_input, session_attributes)

if __name__ == "__main__":
    # Test the integration
    test_event = {
        "sessionAttributes": {
            "external_user_id": "cust_12345",
            "name": "Umar",
            "gender": "male"
        },
        "inputTranscript": "",
        "currentIntent": {"name": "StartChat"}
    }
    
    result = amazon_q_handler(test_event, None)
    print(json.dumps(result, indent=2))