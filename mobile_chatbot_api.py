"""
Mobile Chatbot API - PostgreSQL + Audit Logging Architecture
For Mobile App Development Team with Customer Profile Integration
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict
import uuid
import os
import time
import requests
import psycopg2
import psycopg2.extras
from datetime import datetime, date
import re
import json
from simple_chatbot_clean import ePurseAssistant
from simple_ticket_system import SimpleTicketSystem

# PostgreSQL Configuration
MAIN_APP_BASE = os.getenv("MAIN_APP_BASE", "http://localhost:9000")
OLLAMA_BASE = os.getenv("OLLAMA_BASE", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")

def get_pg_conn():
    """Get PostgreSQL connection"""
    host = "localhost"
    port = "5432"
    database = "chatbot_db"
    user = "innovitegra"  # Try system username
    password = "Inno@21014"
    
    print(f"[DB_LOG] Attempting connection with:")
    print(f"[DB_LOG] Host: {host}")
    print(f"[DB_LOG] Port: {port}")
    print(f"[DB_LOG] Database: {database}")
    print(f"[DB_LOG] User: '{user}'")
    print(f"[DB_LOG] Password: {'*' * len(password)} ({len(password)} chars)")
    
    try:
        conn = psycopg2.connect(
            host=host,
            port=port, 
            database=database,
            user=user,
            password=password
        )
        print(f"[DB_LOG] ✅ Connection SUCCESS")
        return conn
    except Exception as e:
        print(f"[DB_LOG] ❌ Connection FAILED: {e}")
        raise e

def init_db():
    """Initialize PostgreSQL tables"""
    print(f"[DB_LOG] Starting database initialization...")
    try:
        conn = get_pg_conn()
        cur = conn.cursor()
        
        print(f"[DB_LOG] Creating chat_sessions table...")
        # Create tables if they don't exist
        cur.execute("""
            CREATE TABLE IF NOT EXISTS chat_sessions (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                cust_id TEXT NOT NULL,
                title TEXT,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            )
        """)
        print(f"[DB_LOG] ✅ chat_sessions table created/verified")
        
        print(f"[DB_LOG] Creating chat_messages table...")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS chat_messages (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                session_id UUID NOT NULL,
                cust_id TEXT NOT NULL,
                sender TEXT CHECK (sender IN ('user', 'bot')) NOT NULL,
                message_text TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT NOW()
            )
        """)
        print(f"[DB_LOG] ✅ chat_messages table created/verified")
        
        conn.commit()
        print(f"[DB_LOG] ✅ Database commit successful")
        cur.close()
        conn.close()
        print("[OK] PostgreSQL tables initialized with proper schema")
    except Exception as e:
        print(f"[DB_LOG] ❌ Database initialization FAILED: {e}")
        print(f"[WARNING] DB init failed: {e}")

def ensure_user(cust_id: int, name: str = None):
    """Ensure user exists in database"""
    try:
        conn = get_pg_conn()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO users(cust_id, name) VALUES(%s, %s)
            ON CONFLICT (cust_id) DO UPDATE SET name = EXCLUDED.name
        """, (str(cust_id), name or str(cust_id)))
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"[ERROR] Ensure user: {e}")

def create_chat_session(cust_id: int, first_message: str) -> str:
    """Create new chat session with auto-generated title"""
    print(f"[DB_LOG] Creating session for cust_id: {cust_id}, message: '{first_message}'")
    try:
        # Generate title from first message
        title = generate_chat_title(first_message)
        print(f"[DB_LOG] Generated title: '{title}'")
        
        conn = get_pg_conn()
        cur = conn.cursor()
        
        print(f"[DB_LOG] Inserting session into database...")
        # Insert and get the session ID
        cur.execute("""
            INSERT INTO chat_sessions(cust_id, title) 
            VALUES(%s, %s) RETURNING id
        """, (str(cust_id), title))
        
        session_id = cur.fetchone()[0]
        conn.commit()
        
        print(f"[DB_LOG] ✅ Session INSERT successful: {session_id}")
        print(f"[DEBUG] Successfully created session {session_id} in database for cust_id {cust_id}")
        
        cur.close()
        conn.close()
        return str(session_id)
        
    except Exception as e:
        print(f"[DB_LOG] ❌ Session creation FAILED: {e}")
        print(f"[ERROR] Create session failed: {e}")
        # Return a UUID anyway so the API doesn't break
        fallback_id = str(uuid.uuid4())
        print(f"[DB_LOG] Using fallback session ID: {fallback_id}")
        return fallback_id

def generate_chat_title(message: str) -> str:
    """Generate chat title from first message"""
    # Simple title generation logic
    words = message.lower().split()[:4]
    if any(word in words for word in ['balance', 'check']):
        return "Balance Inquiry"
    elif any(word in words for word in ['send', 'transfer', 'money']):
        return "Money Transfer"
    elif any(word in words for word in ['bill', 'pay', 'payment']):
        return "Bill Payment"
    elif any(word in words for word in ['register', 'signup', 'account']):
        return "Account Registration"
    elif any(word in words for word in ['help', 'support', 'issue']):
        return "Customer Support"
    else:
        return f"Chat - {' '.join(words).title()}"

def save_message(session_id: str, sender: str, message: str, cust_id: int = None):
    """Save message to chat history"""
    print(f"[DB_LOG] Saving message - Session: {session_id}, Sender: {sender}, Cust: {cust_id}")
    print(f"[DB_LOG] Message preview: '{message[:50]}...'")
    try:
        conn = get_pg_conn()
        cur = conn.cursor()
        
        print(f"[DB_LOG] Inserting message into chat_messages table...")
        # Insert message
        cur.execute("""
            INSERT INTO chat_messages(session_id, cust_id, sender, message_text)
            VALUES(%s, %s, %s, %s)
        """, (session_id, str(cust_id) if cust_id else None, sender, message))
        
        print(f"[DB_LOG] Updating session timestamp...")
        # Update session timestamp
        cur.execute("""
            UPDATE chat_sessions SET updated_at = NOW() 
            WHERE id = %s
        """, (session_id,))
        
        conn.commit()
        print(f"[DB_LOG] ✅ Message save successful")
        
        print(f"[DEBUG] Successfully saved {sender} message to database for session {session_id}")
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"[DB_LOG] ❌ Message save FAILED: {e}")
        print(f"[ERROR] Save message failed: {e}")
        print(f"[ERROR] Session ID: {session_id}, Sender: {sender}, Cust ID: {cust_id}")

def get_chat_sessions(cust_id: int) -> list:
    """Get all chat sessions for user"""
    print(f"[DB_LOG] Retrieving sessions for cust_id: {cust_id}")
    try:
        conn = get_pg_conn()
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cust_id_str = str(cust_id)
        print(f"[DEBUG] Querying sessions for cust_id: '{cust_id_str}'")
        
        print(f"[DB_LOG] Executing SELECT query on chat_sessions table...")
        # Simple direct query - let's see what happens
        cur.execute("""
            SELECT * FROM chat_sessions WHERE cust_id = %s
        """, (cust_id_str,))
        
        all_sessions = cur.fetchall()
        print(f"[DB_LOG] ✅ Query successful - Found {len(all_sessions)} sessions")
        print(f"[DEBUG] Raw query result: {len(all_sessions)} sessions found")
        
        if all_sessions:
            print(f"[DEBUG] First session data: {dict(all_sessions[0])}")
        
        # Format for API response
        sessions = []
        for row in all_sessions:
            session_dict = dict(row)
            sessions.append({
                'id': session_dict.get('id'),
                'title': session_dict.get('title', 'Chat Session'),
                'created_at': session_dict.get('created_at'),
                'updated_at': session_dict.get('updated_at')
            })
        
        cur.close()
        conn.close()
        print(f"[DB_LOG] Returning {len(sessions)} formatted sessions")
        return sessions
        
    except Exception as e:
        print(f"[DB_LOG] ❌ Session retrieval FAILED: {e}")
        print(f"[ERROR] Get sessions: {e}")
        return []

def get_session_messages(session_id: str) -> list:
    """Get all messages for a session"""
    print(f"[DB_LOG] Retrieving messages for session: {session_id}")
    try:
        conn = get_pg_conn()
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        
        print(f"[DB_LOG] Executing SELECT query on chat_messages table...")
        cur.execute("""
            SELECT sender, message_text as message, created_at
            FROM chat_messages
            WHERE session_id = %s
            ORDER BY created_at
        """, (session_id,))
        
        messages = [dict(row) for row in cur.fetchall()]
        print(f"[DB_LOG] ✅ Messages query successful - Found {len(messages)} messages")
        
        cur.close()
        conn.close()
        return messages
    except Exception as e:
        print(f"[DB_LOG] ❌ Messages retrieval FAILED: {e}")
        print(f"[ERROR] Get messages: {e}")
        return []

def get_conversation_context(session_id: str, limit: int = 10) -> str:
    """Get recent conversation context for Ollama"""
    try:
        messages = get_session_messages(session_id)
        print(f"[DEBUG] Found {len(messages)} messages for session {session_id}")
        
        if not messages:
            return ""
        
        # Get last N messages for context
        recent_messages = messages[-limit:] if len(messages) > limit else messages
        
        context = "Previous conversation:\n"
        for msg in recent_messages:
            sender = "Customer" if msg['sender'] == 'user' else "Assistant"
            context += f"{sender}: {msg['message']}\n"
        
        print(f"[DEBUG] Context: {context}")
        return context
    except Exception as e:
        print(f"[ERROR] Get context: {e}")
        return ""

def call_ollama_with_memory(user_message: str, session_id: str, customer_name: str) -> str:
    """Call Ollama with conversation memory"""
    try:
        # Get conversation context
        context = get_conversation_context(session_id)
        
        # Build prompt with memory
        system_prompt = f"""You are ePurse Assistant, a helpful banking chatbot for Saudi Arabia.
        
Customer Name: {customer_name}
        
Services you help with:
- Account registration and KYC
- Money transfers and payments
- Balance inquiries
- Bill payments and mobile recharge
- Banking services
- Customer support

Always be helpful, professional, and provide accurate ePurse information.

{context}

Now respond to the customer's latest message:"""
        
        # Ollama API call
        payload = {
            "model": OLLAMA_MODEL,
            "prompt": f"{system_prompt}\n\nCustomer: {user_message}\nAssistant:",
            "stream": False,
            "options": {
                "temperature": 0.7,
                "max_tokens": 500
            }
        }
        
        response = requests.post(
            f"{OLLAMA_BASE}/api/generate",
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            return result.get('response', '').strip()
        else:
            print(f"[ERROR] Ollama API error: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"[ERROR] Ollama call: {e}")
        return None

def get_smart_response(user_message: str, session_id: str, customer_name: str, cust_id: int, is_new_chat: bool = True) -> str:
    """Get response with proper session context"""
    # Create fresh chatbot instance
    chatbot = ePurseAssistant(user_id=str(cust_id))
    
    # If continuing existing session, load conversation history
    if not is_new_chat and session_id:
        try:
            messages = get_session_messages(session_id)
            print(f"[DEBUG] Loading {len(messages)} previous messages for session {session_id}")
            
            # Add previous conversation to chatbot memory
            for msg in messages:
                if msg['sender'] == 'user':
                    chatbot._add_to_history("user", msg['message'])
                elif msg['sender'] == 'bot':
                    chatbot._add_to_history("bot", msg['message'])
        except Exception as e:
            print(f"[ERROR] Loading session history: {e}")
    
    # Get response
    response = chatbot.chat(user_message)
    
    print(f"[DEBUG] Cust_id {cust_id}, New_chat: {is_new_chat}, Message: '{user_message}'")
    print(f"[DEBUG] Response preview: {response[:100]}...")
    return response

def validate_session_owner(session_id: str, cust_id: int) -> bool:
    """Validate session belongs to user"""
    print(f"[DB_LOG] Validating session {session_id} for cust_id {cust_id}")
    try:
        conn = get_pg_conn()
        cur = conn.cursor()
        
        print(f"[DB_LOG] Checking session ownership in database...")
        cur.execute("""
            SELECT 1 FROM chat_sessions 
            WHERE id = %s AND cust_id = %s
        """, (session_id, str(cust_id)))
        
        result = cur.fetchone() is not None
        print(f"[DB_LOG] Session validation result: {result}")
        
        cur.close()
        conn.close()
        return result
    except Exception as e:
        print(f"[DB_LOG] ❌ Session validation FAILED: {e}")
        print(f"[DB_LOG] 🔄 Falling back to ALLOW session (database unavailable)")
        print(f"[ERROR] Validate session: {e}")
        # FALLBACK: Allow session when database is unavailable
        return True

def _log_api_sync(cust_id, api_endpoint, status_code, success, response_time_ms, error_text):
    """Log API sync attempts"""
    try:
        conn = get_pg_conn()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO api_sync_logs(cust_id, api_endpoint, status_code, success, response_time_ms, error_text)
            VALUES(%s,%s,%s,%s,%s,%s)
        """, (cust_id, api_endpoint, status_code, success, response_time_ms, error_text))
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"[ERROR] API sync log: {e}")

def save_customer_profile(cust_id: str, customer_name: str, gender: str, dob: str, chat_history: list, recent_transactions: list):
    """Save customer profile to DB"""
    try:
        conn = get_pg_conn()
        cur = conn.cursor()
        
        # Handle empty dob
        dob_value = dob if dob and dob.strip() else None
        
        cur.execute("""
            INSERT INTO customer_profile(cust_id, customer_name, gender, dob, chat_history, recent_transactions, last_api_sync)
            VALUES(%s,%s,%s,%s,%s,%s,NOW())
            ON CONFLICT (cust_id)
            DO UPDATE SET
                customer_name=EXCLUDED.customer_name,
                gender=EXCLUDED.gender,
                dob=EXCLUDED.dob,
                chat_history=EXCLUDED.chat_history,
                recent_transactions=EXCLUDED.recent_transactions,
                last_api_sync=NOW()
        """, (cust_id, customer_name, gender, dob_value, 
               psycopg2.extras.Json(chat_history), 
               psycopg2.extras.Json(recent_transactions)))
        
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"[ERROR] Save profile: {e}")

def sync_customer_from_main_app(cust_id: int):
    """Sync customer data from main app APIs"""
    try:
        cust_id_str = str(cust_id)
        # Check if sync needed (5 min TTL)
        conn = get_pg_conn()
        cur = conn.cursor()
        cur.execute("""
            SELECT last_api_sync FROM customer_profile 
            WHERE cust_id=%s AND last_api_sync > NOW() - INTERVAL '5 minutes'
        """, (cust_id_str,))
        
        if cur.fetchone():
            cur.close()
            conn.close()
            return  # Skip sync, still fresh
        
        cur.close()
        conn.close()
        
        # API endpoints from app team
        profile_url = f"{MAIN_APP_BASE}/api/customer/profile/{cust_id_str}"
        chat_history_url = f"{MAIN_APP_BASE}/api/customer/chat-history/{cust_id_str}"
        transactions_url = f"{MAIN_APP_BASE}/api/customer/recent-transactions/{cust_id_str}"
        
        # Fetch customer profile
        customer_name, gender, dob = "", "", ""
        try:
            start = time.time()
            r = requests.get(profile_url, timeout=5)
            ms = int((time.time() - start) * 1000)
            
            if r.status_code == 200:
                data = r.json()
                customer_name = data.get("customer_name", "")
                gender = data.get("gender", "")
                dob = data.get("dob", "")
            _log_api_sync(cust_id_str, "customer_profile", r.status_code, r.status_code == 200, ms, None)
        except Exception as e:
            _log_api_sync(cust_id_str, "customer_profile", None, False, None, str(e))
        
        # Fetch chat history
        chat_history = []
        try:
            start = time.time()
            r = requests.get(chat_history_url, timeout=5)
            ms = int((time.time() - start) * 1000)
            
            if r.status_code == 200:
                chat_history = r.json().get("chat_history", [])
            _log_api_sync(cust_id_str, "chat_history", r.status_code, r.status_code == 200, ms, None)
        except Exception as e:
            _log_api_sync(cust_id_str, "chat_history", None, False, None, str(e))
        
        # Fetch recent transactions
        recent_transactions = []
        try:
            start = time.time()
            r = requests.get(transactions_url, timeout=5)
            ms = int((time.time() - start) * 1000)
            
            if r.status_code == 200:
                recent_transactions = r.json().get("recent_transactions", [])
            _log_api_sync(cust_id_str, "recent_transactions", r.status_code, r.status_code == 200, ms, None)
        except Exception as e:
            _log_api_sync(cust_id_str, "recent_transactions", None, False, None, str(e))
        
        # Save to DB
        save_customer_profile(cust_id_str, customer_name, gender, dob, chat_history, recent_transactions)
    except Exception as e:
        print(f"[ERROR] Customer sync: {e}")

def get_customer_profile(cust_id: int) -> dict:
    """Get customer profile from DB"""
    try:
        conn = get_pg_conn()
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute("SELECT * FROM customer_profile WHERE cust_id=%s", (str(cust_id),))
        row = cur.fetchone()
        cur.close()
        conn.close()
        return dict(row) if row else {}
    except Exception as e:
        print(f"[ERROR] Get profile: {e}")
        return {}

def check_birthday_today(cust_id: str) -> bool:
    """Check if today is customer's birthday"""
    try:
        profile = get_customer_profile(cust_id)
        if not profile.get('dob'):
            return False
        
        dob = profile['dob']
        today = date.today()
        return (dob.month == today.month and dob.day == today.day)
    except Exception as e:
        print(f"[ERROR] Birthday check: {e}")
        return False

def get_birthday_welcome(customer_name: str) -> str:
    """Generate birthday welcome message"""
    return f"Happy Birthday, {customer_name}! Welcome back to ePurse. Hope you have a wonderful day!\\n\\n"

def remove_emojis(text: str) -> str:
    """Remove all emojis and special characters from text"""
    # Remove emojis and special Unicode characters
    emoji_pattern = re.compile("["
                               u"\\U0001F600-\\U0001F64F"  # emoticons
                               u"\\U0001F300-\\U0001F5FF"  # symbols & pictographs
                               u"\\U0001F680-\\U0001F6FF"  # transport & map
                               u"\\U0001F1E0-\\U0001F1FF"  # flags (iOS)
                               u"\\U00002702-\\U000027B0"
                               u"\\U000024C2-\\U0001F251"
                               u"\\U0001F900-\\U0001F9FF"  # supplemental symbols
                               u"\\U0001FA70-\\U0001FAFF"  # symbols and pictographs extended-a
                               "]+", flags=re.UNICODE)
    
    # Remove common emoji-like characters
    text = emoji_pattern.sub('', text)
    
    # Remove specific problematic characters
    replacements = {
        '🎯': '', '📝': '', '👤': '', '📱': '', '👨': '', '💕': '',
        '🏙️': '', '🏘️': '', '🏡': '', '🌍': '', '📍': '', '🔄': '',
        '✅': '', '👨👩👧👦': '', '🔢': '', '📨': '', '📋': '', '☑️': '',
        '🎉': '', '🚀': '', '💰': '', '💎': '', '🆓': '', '⚡': '',
        '🤖': '', '💡': '', '🔥': '', '🤔': '',
        '1️⃣': '1.', '2️⃣': '2.', '3️⃣': '3.', '4️⃣': '4.',
        '5️⃣': '5.', '6️⃣': '6.', '7️⃣': '7.', '8️⃣': '8.', '9️⃣': '9.'
    }
    
    for emoji, replacement in replacements.items():
        text = text.replace(emoji, replacement)
    
    # Clean up extra whitespace
    text = re.sub(r'\\n\\s*\\n', '\\n\\n', text)  # Remove extra blank lines
    text = re.sub(r' +', ' ', text)  # Remove extra spaces
    
    return text.strip()

app = FastAPI(
    title="ePurse Mobile Chatbot API",
    description="PostgreSQL + Audit Logging Architecture for Mobile App",
    version="3.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize chatbot and ticket system
chatbot_instances = {}
ticket_system = SimpleTicketSystem()

class ChatRequest(BaseModel):
    cust_id: int  # Changed to integer
    message: str
    session_id: Optional[str] = None
    new_chat: Optional[bool] = False

class ChatResponse(BaseModel):
    success: bool
    response: str
    session_id: str
    suggestions: Optional[List[str]] = None

class TicketRequest(BaseModel):
    cust_id: int  # Changed to integer
    category: str
    description: str
    priority: str = "MEDIUM"

def get_chatbot(cust_id: int) -> ePurseAssistant:
    """Get or create chatbot instance for user - always create fresh"""
    # Always create fresh instance to avoid caching issues
    chatbot_instances[cust_id] = ePurseAssistant(user_id=str(cust_id))
    return chatbot_instances[cust_id]

@app.get("/")
def root():
    return {"status": "ok", "service": "mobile_chatbot_api", "version": "3.0.0"}

@app.get("/chatbot/health")
def health_check():
    return {"status": "ok", "service": "mobile_chatbot_api", "db": "postgresql"}

@app.post("/chatbot/chat", response_model=ChatResponse)
def chat_with_bot(request: ChatRequest):
    """
    Enhanced chat with ChatGPT-like session management
    """
    try:
        cust_id = request.cust_id
        
        # 1. Ensure user exists
        profile = get_customer_profile(cust_id)
        customer_name = profile.get('customer_name', cust_id)
        ensure_user(cust_id, customer_name)
        
        # 2. Handle new chat or existing chat
        if request.new_chat or not request.session_id:
            # Create new chat session
            session_id = create_chat_session(cust_id, request.message)
            print(f"[DEBUG] Created new session {session_id} for cust_id {cust_id}")
        else:
            # Validate existing session
            session_id = request.session_id
            print(f"[DEBUG] Using existing session {session_id} for cust_id {cust_id}")
            if not validate_session_owner(session_id, cust_id):
                return ChatResponse(
                    success=False,
                    response="Invalid session",
                    session_id=session_id
                )
        
        # 3. Sync customer profile
        sync_customer_from_main_app(cust_id)
        
        # 4. Save user message
        save_message(session_id, "user", request.message, cust_id)
        print(f"[DEBUG] Saved user message to session {session_id}")
        
        # 5. Check for birthday welcome
        birthday_welcome = ""
        if check_birthday_today(cust_id):
            birthday_welcome = get_birthday_welcome(customer_name)
        
        # 6. Block agent chat requests for mobile
        if any(keyword in request.message.lower() for keyword in 
               ['talk to agent', 'chat with agent', 'live agent', 'human agent']):
            response_text = "Agent chat is not available in the mobile app.\n\nHowever, you can:\n- Raise a ticket for support\n- Get instant chatbot help\n- Access all ePurse features\n\nType 'raise ticket' to create a support request!"
            
            save_message(session_id, "bot", response_text, cust_id)
            
            return ChatResponse(
                success=True,
                response=response_text,
                session_id=session_id,
                suggestions=["raise ticket", "help", "balance", "send money"]
            )
        
        # 7. Get smart response with proper session context
        bot_response = get_smart_response(request.message, session_id, customer_name, cust_id, request.new_chat or not request.session_id)
        
        print(f"[DEBUG] Raw bot response: {bot_response[:100]}...")
        
        # Add birthday welcome if applicable
        if birthday_welcome:
            bot_response = birthday_welcome + bot_response
        
        # Remove emojis for mobile compatibility
        clean_response = remove_emojis(bot_response)
        
        print(f"[DEBUG] Clean response: {clean_response[:100]}...")
        
        # 8. Save bot response
        save_message(session_id, "bot", clean_response, cust_id)
        print(f"[DEBUG] Saved bot response to session {session_id}")
        
        return ChatResponse(
            success=True,
            response=clean_response,
            session_id=session_id,
            suggestions=["How to send money?", "Check balance", "Contact support", "How to register?"]
        )
        
    except Exception as e:
        error_msg = f"Sorry, I encountered an error: {str(e)}"
        print(f"[ERROR] Chat error: {str(e)}")
        
        return ChatResponse(
            success=False,
            response=error_msg,
            session_id=request.session_id or str(uuid.uuid4())
        )

@app.post("/chatbot/ticket/create")
def create_ticket(request: TicketRequest):
    """Create support ticket with logging"""
    try:
        ticket_id = ticket_system.create_ticket(
            user_id=request.cust_id,
            issue=request.description,
            category=request.category
        )
        
        ticket_details = ticket_system.get_ticket_details(request.cust_id, ticket_id)
        
        # Log ticket creation
        save_message(str(uuid.uuid4()), "system", 
                   f"Ticket created: {ticket_id}")
        
        return {
            "success": True,
            "message": "Ticket created successfully",
            "ticket": {
                "ticket_id": ticket_id,
                "status": "Open",
                "created_at": ticket_details["created_at"] if ticket_details else datetime.now().isoformat(),
                "estimated_resolution": "24-48 hours"
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create ticket: {str(e)}")

@app.get("/chatbot/tickets/{cust_id}")
def get_user_tickets(cust_id: int):
    """Get all tickets for user"""
    try:
        tickets = ticket_system.get_user_tickets(cust_id)
        return {
            "success": True,
            "tickets": tickets,
            "total": len(tickets)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch tickets: {str(e)}")

@app.get("/ticket/{ticket_id}")
def get_ticket_details(ticket_id: str, cust_id: int):
    """Get specific ticket details"""
    try:
        ticket = ticket_system.get_ticket_details(cust_id, ticket_id)
        if not ticket:
            raise HTTPException(status_code=404, detail="Ticket not found")
        return {"success": True, "ticket": ticket}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch ticket: {str(e)}")

@app.get("/chatbot/suggestions/{cust_id}")
def get_suggestions(cust_id: int):
    """Get smart suggestions for user"""
    try:
        chatbot = get_chatbot(cust_id)
        return {
            "success": True,
            "suggestions": chatbot.get_smart_suggestions(),
            "quick_replies": chatbot.get_quick_replies()
        }
    except Exception as e:
        return {
            "success": False,
            "suggestions": ["Send Money", "Check Balance", "Pay Bills", "Help"],
            "quick_replies": ["How to send money?", "Check balance", "Contact support"]
        }

# New endpoints for chat history management
@app.get("/chats")
def get_user_chats(cust_id: int):
    """Get all chat sessions for user (ChatGPT-like)"""
    try:
        sessions = get_chat_sessions(cust_id)
        return {
            "success": True,
            "chats": sessions,
            "total": len(sessions)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/chats/{session_id}/messages")
def get_chat_messages(session_id: str, cust_id: int):
    """Get all messages for a specific chat session"""
    try:
        if not validate_session_owner(session_id, cust_id):
            raise HTTPException(status_code=403, detail="Access denied")
        
        messages = get_session_messages(session_id)
        return {
            "success": True,
            "messages": messages,
            "total": len(messages)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/customer/{cust_id}/chat-history")
def get_customer_chat_history(cust_id: int, customer_name: str = None):
    """Get complete chat history for customer - FOR FRONTEND PREVIOUS CHAT OPTION"""
    try:
        # Get all chat sessions for this customer
        sessions = get_chat_sessions(cust_id)
        
        if not sessions:
            return {
                "success": True,
                "customer_id": cust_id,
                "customer_name": customer_name or cust_id,
                "total_sessions": 0,
                "chat_sessions": [],
                "message": "No previous conversations found"
            }
        
        # Get messages for each session
        chat_history = []
        for session in sessions:
            session_id = str(session['id'])
            messages = get_session_messages(session_id)
            
            chat_history.append({
                "session_id": session_id,
                "title": session['title'],
                "created_at": session['created_at'],
                "updated_at": session['updated_at'],
                "message_count": len(messages),
                "messages": messages,
                "preview": messages[0]['message'][:50] + "..." if messages else "No messages"
            })
        
        return {
            "success": True,
            "customer_id": cust_id,
            "customer_name": customer_name or cust_id,
            "total_sessions": len(sessions),
            "chat_sessions": chat_history
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get chat history: {str(e)}")

@app.post("/customer/{cust_id}/continue-chat")
def continue_previous_chat(cust_id: int, session_id: str, customer_name: str = None):
    """Continue a previous chat session - FOR FRONTEND CONTINUE CHAT"""
    try:
        # Validate session belongs to customer
        if not validate_session_owner(session_id, cust_id):
            raise HTTPException(status_code=403, detail="Session not found or access denied")
        
        # Get session details
        sessions = get_chat_sessions(cust_id)
        current_session = next((s for s in sessions if str(s['id']) == session_id), None)
        
        if not current_session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Get all messages for this session
        messages = get_session_messages(session_id)
        
        return {
            "success": True,
            "session_id": session_id,
            "customer_id": cust_id,
            "customer_name": customer_name or cust_id,
            "session_title": current_session['title'],
            "created_at": current_session['created_at'],
            "updated_at": current_session['updated_at'],
            "total_messages": len(messages),
            "conversation_history": messages,
            "message": "Previous conversation loaded successfully"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to continue chat: {str(e)}")

@app.post("/chatbot/retrieve-previous-chat")
def retrieve_previous_chat(request: dict):
    """Retrieve previous chat history for customer - FOR FRONTEND"""
    try:
        cust_id = request.get("cust_id")
        
        if not cust_id:
            raise HTTPException(status_code=400, detail="cust_id is required")
        
        # Convert to integer to match other endpoints
        cust_id = int(cust_id)
        
        print(f"[DEBUG] Retrieving chats for cust_id: {cust_id} (type: {type(cust_id)})")
        
        # Get all chat sessions for this customer
        sessions = get_chat_sessions(cust_id)
        print(f"[DEBUG] Found {len(sessions)} sessions")
        
        if not sessions:
            return {
                "success": True,
                "cust_id": cust_id,
                "total_sessions": 0,
                "chat_sessions": [],
                "message": "No previous conversations found"
            }
        
        # Get messages for each session
        chat_history = []
        for session in sessions:
            session_id = str(session['id'])
            messages = get_session_messages(session_id)
            print(f"[DEBUG] Session {session_id} has {len(messages)} messages")
            
            chat_history.append({
                "session_id": session_id,
                "title": session['title'],
                "created_at": session['created_at'],
                "updated_at": session['updated_at'],
                "message_count": len(messages),
                "messages": messages,
                "preview": messages[0]['message'][:50] + "..." if messages else "No messages"
            })
        
        return {
            "success": True,
            "cust_id": cust_id,
            "total_sessions": len(sessions),
            "chat_sessions": chat_history
        }
        
    except Exception as e:
        print(f"[ERROR] Retrieve chat error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve chat history: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    import socket
    
    # Initialize database
    init_db()
    
    # Get local IP address
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    
    print("Starting ePurse Mobile Chatbot API...")
    print("PostgreSQL + Audit Logging Architecture")
    print("For Mobile App Development Team")
    print(f"Access from any device: http://{local_ip}:8001/docs")
    print(f"Local access: http://localhost:8001/docs")
    uvicorn.run(app, host="0.0.0.0", port=8001)