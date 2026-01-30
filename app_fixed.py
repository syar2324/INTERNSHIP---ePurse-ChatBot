"""
ePurse Assistant - Streamlit UI
Clean, modern chat interface for the bot
Integrated with PostgreSQL Support System
"""

import streamlit as st
from simple_chatbot import ePurseAssistant
from language_manager_offline import get_language_manager
from datetime import datetime
import pyttsx3
import io
import os
import requests
import time
import uuid
from agent_kb_mapping import COMPLAINT_RAG_MAPPING, get_category_label

# Support backend integration
SUPPORT_BACKEND = "http://localhost:5050"

def get_user_sessions(user_id):
    """Get all sessions for a user"""
    try:
        response = requests.get(f"{SUPPORT_BACKEND}/support/user_sessions/{user_id}")
        if response.status_code == 200:
            return response.json()
        return []
    except:
        return []

def build_welcome_msg(name, gender, customer_id_32):
    """Build gender-based welcome message with 32-digit customer ID"""
    if gender == "male":
        salutation = f"Assalamu Alaikum Mr. {name} 👋"
    elif gender == "female":
        salutation = f"Assalamu Alaikum Ms. {name} 👋"
    else:
        salutation = f"Assalamu Alaikum {name} 👋"

    return f"""🤖 Welcome to ePurse Assistant! I'm here to help! 🚀

{salutation}

🆔 Your Customer ID (32-digit):
`{customer_id_32}`

🎯 AVAILABLE SERVICES:

✅ 📝 Registration & Account Setup
✅ 🔐 KYC Verification Process
✅ 💰 Send/Receive Money Instantly
✅ 💎 Balance & Wallet Management
✅ 💳 Bills & Mobile Recharge
✅ 🏦 Complete Banking Services
✅ 👤 Profile & Nominee Management
✅ 📈 Transaction History & Reports
✅ 🔐 PIN Security Management
✅ 🆘 24/7 Customer Support

💡 QUICK ACCESS: Type one word like:
🔥 "balance", "recharge", "bills", "nominee"

🤔 What can I help you with today?"""

def request_otp(phone=None, email=None, name=None):
    try:
        return requests.post(f"{SUPPORT_BACKEND}/auth/request_otp", json={
            "phone": phone, "email": email, "name": name
        }).json()
    except:
        return {"error": "Backend not available"}

def verify_otp(phone=None, email=None, otp=None, name=None):
    try:
        return requests.post(f"{SUPPORT_BACKEND}/auth/verify_otp", json={
            "phone": phone, "email": email, "otp": otp, "name": name
        }).json()
    except:
        return {"error": "Backend not available"}

def get_my_sessions(token):
    try:
        return requests.get(f"{SUPPORT_BACKEND}/support/my_sessions",
                           headers={"X-CUSTOMER-TOKEN": token}).json()
    except:
        return []

def start_inapp_chat_secure(token, category, description, priority="MEDIUM"):
    try:
        return requests.post(f"{SUPPORT_BACKEND}/support/start_inapp_chat",
                            headers={"X-CUSTOMER-TOKEN": token},
                            json={"category": category, "description": description, "priority": priority}).json()
    except:
        return {"error": "Backend not available"}

def get_support_session_secure(token, session_id):
    try:
        return requests.get(f"{SUPPORT_BACKEND}/support/session/{session_id}",
                           headers={"X-CUSTOMER-TOKEN": token}).json()
    except:
        return {"error": "Backend not available"}

def send_support_message_secure(token, session_id, text):
    try:
        return requests.post(f"{SUPPORT_BACKEND}/support/session/{session_id}/send_customer",
                            headers={"X-CUSTOMER-TOKEN": token},
                            json={"text": text}).json()
    except:
        return {"error": "Backend not available"}

def get_time():
    return datetime.now().strftime("%I:%M %p")

import re

def clean_text_for_speech(text: str) -> str:
    """Clean text for TTS by removing emojis, formatting, and special characters"""
    # Remove emojis
    emoji_pattern = re.compile("["
                              u"\U0001F600-\U0001F64F"  # emoticons
                              u"\U0001F300-\U0001F5FF"  # symbols & pictographs
                              u"\U0001F680-\U0001F6FF"  # transport & map symbols
                              u"\U0001F1E0-\U0001F1FF"  # flags (iOS)
                              u"\U00002702-\U000027B0"
                              u"\U000024C2-\U0001F251"
                              "]+", flags=re.UNICODE)
    text = emoji_pattern.sub('', text)
    
    # Remove markdown formatting
    text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)  # Bold
    text = re.sub(r'\*(.*?)\*', r'\1', text)      # Italic
    text = re.sub(r'`(.*?)`', r'\1', text)       # Code
    text = re.sub(r'#{1,6}\s*', '', text)        # Headers
    
    # Remove bullet points and list markers
    text = re.sub(r'^[•\-\*]\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\d+\.\s*', '', text, flags=re.MULTILINE)
    
    # Remove extra whitespace and newlines
    text = re.sub(r'\n+', '. ', text)
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s.,!?;:-]', '', text)
    
    return text.strip()

def speak_text(text: str, lang: str = "en"):
    """Offline text-to-speech using pyttsx3"""
    try:
        # Clean text for speech
        clean_text = clean_text_for_speech(text)
        
        if not clean_text.strip():
            return None
        
        engine = pyttsx3.init()
        
        # Set speech rate
        engine.setProperty('rate', 150)
        
        # Get available voices
        voices = engine.getProperty('voices')
        
        # Set voice based on language
        if lang == "ar":
            # Try to find Arabic voice
            for voice in voices:
                if 'arabic' in voice.name.lower() or 'ar' in voice.id.lower():
                    engine.setProperty('voice', voice.id)
                    break
        elif lang == "ur":
            # Try to find Urdu voice
            for voice in voices:
                if 'urdu' in voice.name.lower() or 'ur' in voice.id.lower():
                    engine.setProperty('voice', voice.id)
                    break
        
        # Save to temp file
        temp_file = "temp_audio.wav"
        engine.save_to_file(clean_text, temp_file)
        engine.runAndWait()
        
        # Read and return bytes
        with open(temp_file, 'rb') as f:
            audio_data = f.read()
        
        # Clean up
        if os.path.exists(temp_file):
            os.remove(temp_file)
        
        return audio_data
    except:
        return None

# Page config
st.set_page_config(
    page_title="ePurse Assistant",
    page_icon="💰",
    layout="centered"
)

# Amazon Q Integration - Test Users (Simulate App Login)
st.sidebar.header("🧪 Test Users (Simulate App Login)")

TEST_USERS = [
    {"user_id": "CUST0001", "name": "Umar", "gender": "male"},
    {"user_id": "CUST0002", "name": "Ayesha", "gender": "female"},
    {"user_id": "CUST0003", "name": "Fahad", "gender": "male"},
    {"user_id": "CUST0004", "name": "Zainab", "gender": "female"},
]

selected_user = st.sidebar.selectbox(
    "Select User",
    TEST_USERS,
    format_func=lambda u: f"{u['name']} ({u['user_id']})"
)

st.session_state.selected_user = selected_user

# Generate unique 32-digit customer ID for each user
if "customer_ids" not in st.session_state:
    st.session_state.customer_ids = {}

# Generate unique customer ID for selected user
user_key = st.session_state.selected_user["user_id"]
if user_key not in st.session_state.customer_ids:
    st.session_state.customer_ids[user_key] = uuid.uuid4().hex  # 32 hex chars

customer_id_32 = st.session_state.customer_ids[user_key]

# Previous Agent Chats
st.sidebar.subheader("💬 Previous Agent Chats")

sessions = get_user_sessions(st.session_state.selected_user["user_id"])

if sessions:
    st.sidebar.write(f"Found {len(sessions)} previous chats:")
    for s in sessions[:5]:  # Show last 5
        status_emoji = "🟢" if s.get('status') == 'ACTIVE' else "🔴"
        label = f"{status_emoji} {s.get('category', 'Support')[:15]}..."
        if st.sidebar.button(f"Resume: {label}", key=f"resume_{s.get('session_id', '')}"):
            st.session_state.support_session_id = str(s.get("session_id", ""))
            st.session_state.in_live_support = True
            st.success(f"Resumed chat: {s.get('category', 'Support')}")
            st.rerun()
else:
    st.sidebar.info("No previous support chats found.")

# Initialize session state - use selected user
if "customer_token" not in st.session_state:
    st.session_state.customer_token = "default_user_token"
    st.session_state.customer_id = st.session_state.selected_user["user_id"]
    st.session_state.customer_phone = None
    st.session_state.customer_email = None

# ePurse theme - Light green background, dark green accents
st.markdown("""
<style>
    .stApp {
        background-color: #e8f5e9;
        padding-top: 70px !important;
    }
    
    /* Chat input container */
    .stChatInputContainer {
        position: fixed !important;
        bottom: 5px !important;
        left: 50% !important;
        transform: translateX(-50%) !important;
        width: 90% !important;
        max-width: 800px !important;
        z-index: 1001 !important;
    }
    
    [data-testid="stChatInput"] {
        background: white !important;
        border-radius: 25px !important;
        border: 2px solid #2e7d32 !important;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15) !important;
    }
    
    [data-testid="stChatInput"] textarea {
        border: none !important;
        background: transparent !important;
        padding: 12px 20px !important;
        font-size: 15px !important;
    }
    
    [data-testid="stChatInput"] button {
        background: #2e7d32 !important;
        border-radius: 50% !important;
        width: 40px !important;
        height: 40px !important;
        margin-right: 5px !important;
    }
    
    /* Move entire button row to header */
    [data-testid="stHorizontalBlock"]:has([data-testid="column"] button[key="back_btn"]) {
        position: fixed !important;
        top: 12px !important;
        left: 0 !important;
        right: 0 !important;
        z-index: 1000 !important;
        margin: 0 !important;
        padding: 0 20px !important;
        pointer-events: none !important;
    }
    
    [data-testid="stHorizontalBlock"]:has([data-testid="column"] button[key="back_btn"]) > div {
        pointer-events: auto !important;
    }

    
    /* Chat messages container centered */
    .stChatMessage {
        max-width: 800px !important;
        margin-left: auto !important;
        margin-right: auto !important;
    }
    
    /* User messages - RIGHT side within container */
    div[data-testid="stChatMessage"]:has(img[alt="user"]) {
        display: flex !important;
        justify-content: flex-end !important;
    }
    
    div[data-testid="stChatMessage"]:has(img[alt="user"]) div[data-testid="stChatMessageContent"] {
        background-color: #B3E5FC !important;
        border-radius: 15px 15px 0px 15px !important;
        padding: 12px 16px !important;
        max-width: 70% !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.15) !important;
    }
    
    /* Bot messages - LEFT side within container */
    div[data-testid="stChatMessage"]:has(img[alt="assistant"]) {
        display: flex !important;
        justify-content: flex-start !important;
    }
    
    div[data-testid="stChatMessage"]:has(img[alt="assistant"]) div[data-testid="stChatMessageContent"] {
        background-color: #FFFFFF !important;
        border-radius: 15px 15px 15px 0px !important;
        padding: 12px 16px !important;
        max-width: 70% !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.15) !important;
    }
    
    .stButton>button {
        background-color: #2e7d32;
        color: white !important;
        border: none;
        padding: 8px 16px;
        border-radius: 8px;
        font-weight: 500;
        transition: all 0.3s;
    }
    
    .stButton>button:hover {
        background-color: #1b5e20;
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }
    
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Fixed Footer */
    footer {visibility: visible !important;}
    footer:after {
        content: '' !important;
        display: block !important;
        position: fixed !important;
        bottom: 0 !important;
        left: 0 !important;
        right: 0 !important;
        height: 35px !important;
        background: linear-gradient(135deg, #2e7d32 0%, #1b5e20 100%) !important;
        border-top: 2px solid #1b5e20 !important;
        box-shadow: 0 -2px 8px rgba(0,0,0,0.15) !important;
        z-index: 1000 !important;
    }
    
    /* Add padding to bottom of page */
    .main .block-container {
        padding-bottom: 45px !important;
    }
    
    /* Fix invisible text: Force readable colors inside chat bubbles */
    div[data-testid="stChatMessageContent"] * {
        color: #111111 !important;
    }
    
    /* Keep links readable */
    div[data-testid="stChatMessageContent"] a {
        color: #1b5e20 !important;
        font-weight: 600 !important;
    }
    
    /* Ensure bullet lists are visible */
    div[data-testid="stChatMessageContent"] ul,
    div[data-testid="stChatMessageContent"] ol,
    div[data-testid="stChatMessageContent"] li {
        color: #111111 !important;
    }
    
    /* Fix expander content text - make it black */
    div[data-testid="stExpander"] * {
        color: #111111 !important;
    }
    
    /* Fix expander header text */
    div[data-testid="stExpander"] summary {
        color: #111111 !important;
    }
</style>
""", unsafe_allow_html=True)

# Fix black UI components - make them white
st.markdown("""
<style>
/* Fix sidebar visibility */
.css-1d391kg, .css-1lcbmhc, .css-1y4p8pa {
    background-color: #ffffff !important;
    color: #111111 !important;
}

/* Sidebar content */
.css-17eq0hr {
    background-color: #ffffff !important;
    color: #111111 !important;
}

/* Sidebar text */
.css-1lcbmhc * {
    color: #111111 !important;
}

/* Fix dropdown/selectbox container */
div[data-baseweb="select"] > div {
    background-color: #ffffff !important;
    color: #111111 !important;
    border-radius: 10px !important;
}

/* Dropdown selected text */
div[data-baseweb="select"] span {
    color: #111111 !important;
}

/* Dropdown menu list */
ul[role="listbox"] {
    background-color: #ffffff !important;
    color: #111111 !important;
    border: 1px solid #c8e6c9 !important;
}

/* Dropdown menu items */
li[role="option"] {
    background-color: #ffffff !important;
    color: #111111 !important;
}
li[role="option"]:hover {
    background-color: #e8f5e9 !important;
}

/* Expander containers */
div[data-testid="stExpander"] {
    background-color: #ffffff !important;
    border-radius: 12px !important;
    border: 1px solid #c8e6c9 !important;
}

/* Footer area white */
footer:after {
    background: linear-gradient(135deg, #ffffff 0%, #f5f5f5 100%) !important;
    border-top: 2px solid #c8e6c9 !important;
    box-shadow: 0 -2px 10px rgba(0,0,0,0.08) !important;
}
</style>
""", unsafe_allow_html=True)

# Initialize bot in session state with selected user - FIXED for user-specific memory
if "bot" not in st.session_state or st.session_state.get("current_bot_user_id") != st.session_state.selected_user["user_id"]:
    # Create new bot instance for the selected user
    st.session_state.bot = ePurseAssistant(user_id=st.session_state.selected_user["user_id"])
    st.session_state.current_bot_user_id = st.session_state.selected_user["user_id"]
    st.session_state.lang_mgr = get_language_manager()
    st.session_state.user_language = "en"
    st.session_state.messages = []
    st.session_state.history_loaded = False
    st.session_state.support_session_id = None
    st.session_state.in_live_support = False
    st.session_state.support_messages = []
    st.session_state.last_message_count = 0

# Force reset history_loaded to show conversation choice when user changes
if "force_show_choice" not in st.session_state or st.session_state.get("last_selected_user_id") != st.session_state.selected_user["user_id"]:
    st.session_state.history_loaded = False
    st.session_state.force_show_choice = True
    st.session_state.last_selected_user_id = st.session_state.selected_user["user_id"]

# Support system functions
def start_live_support(category_num, description):
    """Start live support session using selected user"""
    try:
        response = requests.post("http://localhost:5050/support/start_inapp_chat", json={
            "user_id": st.session_state.selected_user["user_id"],
            "category": get_category_label(category_num),
            "description": description,
            "priority": "HIGH" if category_num in [1,2,3,13] else "MEDIUM"
        })
        if response.status_code == 200:
            data = response.json()
            st.session_state.support_session_id = data["session_id"]
            st.session_state.in_live_support = True
            st.session_state.support_messages = []
            st.session_state.last_message_count = 0
            return True, data["ticket_id"]
        return False, None
    except:
        return False, None

def get_support_messages():
    """Get messages from support session"""
    if not st.session_state.support_session_id:
        return []
    try:
        response = requests.get(f"http://localhost:5050/support/session/{st.session_state.support_session_id}")
        if response.status_code == 200:
            data = response.json()
            return data.get("messages", [])
        return []
    except Exception as e:
        print("Support API error:", e)
        return []

def send_support_message(message):
    """Send message to support session"""
    if not st.session_state.support_session_id:
        return False
    try:
        response = requests.post(f"http://localhost:5050/support/session/{st.session_state.support_session_id}/send", json={
            "sender": "user",
            "text": message
        })
        return response.status_code == 200
    except Exception as e:
        print("Support API error:", e)
        return False

def end_support_session():
    """End support session"""
    if st.session_state.support_session_id:
        try:
            requests.post(f"http://localhost:5050/support/session/{st.session_state.support_session_id}/close")
        except:
            pass
    st.session_state.support_session_id = None
    st.session_state.in_live_support = False
    st.session_state.support_messages = []
    st.session_state.last_message_count = 0

# Load past conversation on first run - ALWAYS show choice
if not st.session_state.history_loaded:
    past_history = st.session_state.bot.get_conversation_history()
    
    # Always show conversation choice dialog
    st.markdown("""
    <div style="text-align: center; padding: 20px; background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%); border-radius: 10px; margin-bottom: 20px;">
        <h2 style="color: #1b5e20; margin: 0;">💬 Choose Your Conversation Type</h2>
        <p style="color: #558b2f; margin: 10px 0 0 0;">Continue where you left off or start fresh</p>
    </div>
    """, unsafe_allow_html=True)
    
    if past_history:
        st.info(f"📚 Found {len(past_history)} past messages")
    else:
        st.info("📚 No previous conversation found")
        
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("✅ Continue Past Chat", use_container_width=True):
            if past_history:
                for msg in past_history:
                    role = "user" if msg["role"] == "user" else "assistant"
                    st.session_state.messages.append({"role": role, "content": msg["content"]})
            else:
                # No history, start with welcome message
                u = st.session_state.selected_user
                welcome_msg = build_welcome_msg(u["name"], u["gender"], customer_id_32)
                st.session_state.messages.append({"role": "assistant", "content": welcome_msg})
            st.session_state.history_loaded = True
            st.rerun()
    with col2:
        if st.button("🆕 Start New Chat", use_container_width=True):
            st.session_state.bot.clear_history()
            st.session_state.history_loaded = True
            u = st.session_state.selected_user
            welcome_msg = build_welcome_msg(u["name"], u["gender"], customer_id_32)
            st.session_state.messages.append({"role": "assistant", "content": welcome_msg})
            st.rerun()
    st.stop()

# Fixed Header with integrated controls
header_col1, header_col2, header_col3, header_col4, header_col5 = st.columns([0.6, 3, 1.5, 1.2, 0.6])

with header_col1:
    if st.button("←", key="back_btn", help="Go Back"):
        st.session_state.messages = st.session_state.messages[:-2] if len(st.session_state.messages) >= 2 else []
        st.rerun()

with header_col2:
    st.markdown("""
    <div style="padding-top: 8px;">
        <div style="font-size: 24px; font-weight: bold; color: #1b5e20; margin: 0; line-height: 1.2;">ePurse Assistant</div>
        <div style="font-size: 11px; color: #558b2f; margin: 0; line-height: 1.2;">Your AI-powered wallet companion</div>
    </div>
    """, unsafe_allow_html=True)

with header_col3:
    lang_option = st.selectbox(
        "Language",
        ["🌍 English", "🌍 العربية", "🌍 اردو"],
        key="lang_select",
        label_visibility="collapsed",
        index=0 if st.session_state.user_language == 'en' else (1 if st.session_state.user_language == 'ar' else 2)
    )
    lang_map = {"🌍 English": "en", "🌍 العربية": "ar", "🌍 اردو": "ur"}
    new_lang = lang_map[lang_option]
    if new_lang != st.session_state.user_language:
        old_lang = st.session_state.user_language
        st.session_state.user_language = new_lang
        st.session_state.lang_mgr.set_language(new_lang)
        
        # Translate all existing messages
        for msg in st.session_state.messages:
            if msg["role"] == "assistant":
                # Translate bot messages
                if new_lang == "en":
                    # Keep original if switching to English
                    continue
                else:
                    # Translate to new language
                    translated = st.session_state.lang_mgr.translate(msg["content"], new_lang)
                    msg["content"] = st.session_state.lang_mgr.format_response(translated)
        st.rerun()

with header_col4:
    if st.session_state.in_live_support:
        if st.button("🔴 End Support", key="end_support_btn", use_container_width=True):
            end_support_session()
            st.success("Support session ended")
            st.rerun()
    else:
        if st.button(st.session_state.lang_mgr.ui_text("tickets"), key="tickets_btn", use_container_width=True):
            st.session_state.show_tickets = not st.session_state.get("show_tickets", False)

with header_col5:
    if st.button("🔄", key="refresh_btn", help="Start New Chat"):
        st.session_state.messages = []
        st.session_state.bot.clear_history()
        u = st.session_state.selected_user
        welcome_msg = build_welcome_msg(u["name"], u["gender"], customer_id_32)
        st.session_state.messages.append({"role": "assistant", "content": welcome_msg})
        st.rerun()

st.markdown("""
<style>
    /* Position header row at top */
    div[data-testid="stHorizontalBlock"]:has(button[key="back_btn"]) {
        position: fixed !important;
        top: 0 !important;
        left: 0 !important;
        right: 0 !important;
        z-index: 999 !important;
        background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%) !important;
        padding: 12px 20px !important;
        margin: 0 !important;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1) !important;
        border-bottom: 3px solid #2e7d32 !important;
    }
    
    /* Style back button */
    button[key="back_btn"] {
        background: white !important;
        color: #2e7d32 !important;
        border: 2px solid #2e7d32 !important;
        border-radius: 8px !important;
        width: 45px !important;
        height: 45px !important;
        font-size: 20px !important;
    }
    
    /* Style tickets button */
    button[key="tickets_btn"] {
        background: #2e7d32 !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 10px 18px !important;
        font-weight: 500 !important;
    }
    
    /* Style refresh button */
    button[key="refresh_btn"] {
        background: white !important;
        border: 2px solid #2e7d32 !important;
        color: #2e7d32 !important;
        border-radius: 8px !important;
        width: 45px !important;
        height: 45px !important;
        font-size: 20px !important;
    }
    
    /* Make all service/option button text white */
    button[key*="svc_"], button[key*="btn_"], button[key*="persistent_svc_"] {
        background: #2e7d32 !important;
        color: white !important;
        border: none !important;
    }
</style>
""", unsafe_allow_html=True)

st.divider()

# Service buttons in sidebar
if not st.session_state.in_live_support:
    with st.sidebar:
        st.subheader("🎯 Quick Services")
        
        lm = st.session_state.lang_mgr
        
        if st.session_state.user_language == "en":
            services = [
                ("📝 Registration", "register"),
                ("🔐 KYC", "kyc"),
                ("💰 Send Money", "send money"),
                ("💎 Receive Money", "receive"),
                ("💎 Balance", "balance"),
                ("💳 Bills", "bills"),
                ("📱 Recharge", "recharge"),
                ("🏦 Banking", "banking"),
                ("👤 Profile", "profile"),
                ("👤 Nominee", "nominee"),
                ("📈 History", "history"),
                ("🔐 PIN", "pin"),
                ("🆘 Support", "support"),
                ("🎫 Raise Ticket", "raise ticket"),
                ("🔴 Live Support", "live support"),
                ("🅰 Account Types", "account"),
                ("💳 Prepaid", "prepaid"),
                ("📝 Personal Info", "personal info"),
                ("💰 Financial Info", "financial info"),
                ("🏠 Address", "address"),
                ("🏛 PEP", "pep"),
                ("📷 Scan QR", "scan"),
                ("🧾 Receipts", "receipts"),
                ("⚠ Disputes", "disputes"),
                ("🔐 MFA", "mfa"),
                ("🛡 Security Tips", "best practices"),
                ("🤲 Donate", "donate"),
                ("💳 Card Transfer", "card transfer"),
                ("🅿 Privacy", "privacy"),
                ("🎁 Voucher", "voucher")
            ]
        else:
            services = [
                ("📝 " + lm.translate("Registration"), "register"),
                ("🔐 " + lm.translate("KYC"), "kyc"),
                ("💰 " + lm.translate("Send Money"), "send money"),
                ("💎 " + lm.translate("Receive Money"), "receive"),
                ("💎 " + lm.translate("Balance"), "balance"),
                ("💳 " + lm.translate("Bills"), "bills"),
                ("📱 " + lm.translate("Recharge"), "recharge"),
                ("🏦 " + lm.translate("Banking"), "banking"),
                ("👤 " + lm.translate("Profile"), "profile"),
                ("👤 " + lm.translate("Nominee"), "nominee"),
                ("📈 " + lm.translate("History"), "history"),
                ("🔐 " + lm.translate("PIN"), "pin"),
                ("🆘 " + lm.translate("Support"), "support"),
                ("🎫 " + lm.translate("Raise Ticket"), "raise ticket"),
                ("🔴 Live Support", "live support"),
                ("🅰 " + lm.translate("Account Types"), "account"),
                ("💳 " + lm.translate("Prepaid"), "prepaid"),
                ("📝 " + lm.translate("Personal Info"), "personal info"),
                ("💰 " + lm.translate("Financial Info"), "financial info"),
                ("🏠 " + lm.translate("Address"), "address"),
                ("🏛 " + lm.translate("PEP"), "pep"),
                ("📷 " + lm.translate("Scan QR"), "scan"),
                ("🧾 " + lm.translate("Receipts"), "receipts"),
                ("⚠ " + lm.translate("Disputes"), "disputes"),
                ("🔐 " + lm.translate("MFA"), "mfa"),
                ("🛡 " + lm.translate("Security Tips"), "best practices"),
                ("🤲 " + lm.translate("Donate"), "donate"),
                ("💳 " + lm.translate("Card Transfer"), "card transfer"),
                ("🅿 " + lm.translate("Privacy"), "privacy"),
                ("🎁 " + lm.translate("Voucher"), "voucher")
            ]
        
        for label, cmd in services:
            if st.button(label, key=f"sidebar_svc_{cmd}", use_container_width=True):
                if cmd == "live support":
                    st.session_state.show_support_form = True
                    st.rerun()
                else:
                    st.session_state.messages.append({"role": "user", "content": cmd, "time": get_time()})
                    st.rerun()

# Tickets panel
if st.session_state.get("show_tickets", False):
    with st.expander("📋 My Tickets", expanded=True):
        tickets = st.session_state.bot.get_user_tickets()
        if tickets:
            for ticket in tickets:
                st.markdown(f"**🎫 Ticket #{ticket['ticket_id']}**")
                st.write(f"📋 Category: {ticket.get('category', 'N/A')}")
                st.write(f"📊 Status: {ticket['status']}")
                st.write(f"⚡ Priority: {ticket.get('priority', 'N/A')}")
                st.write(f"📝 Issue: {ticket.get('description', 'N/A')}")
                if ticket.get('transaction_id'):
                    st.write(f"🔗 Transaction ID: {ticket['transaction_id']}")
                if ticket.get('amount'):
                    st.write(f"💰 Amount: {ticket['amount']} SAR")
                if ticket.get('contact_method'):
                    st.write(f"📞 Contact: {ticket['contact_method']}")
                st.write(f"📅 Created: {ticket['created_at'][:16]}")
                st.divider()
        else:
            st.info("No tickets found. Raise a ticket to get started!")

# Chat container
if st.session_state.in_live_support:
    st.info("📞 **Live Support Active** - You're connected to our support team")
    
    # Get fresh support messages
    current_messages = get_support_messages()
    
    # Always update session state with fresh messages
    st.session_state.support_messages = current_messages
    
    # Show all support messages
    if st.session_state.get('support_messages', []):
        for msg in st.session_state.support_messages:
            # Handle system notifications separately
            if msg.get("sender") == "system":
                st.info(f"ℹ️ {msg['text']}")
                continue
                
            role = "user" if msg["sender"] == "user" else "assistant"
            with st.chat_message(role):
                if msg["sender"] == "operator":
                    st.markdown(f"👨💼 **Agent**: {msg['text']}")
                elif msg["sender"] == "assistant":
                    st.markdown(f"🤖 **System**: {msg['text']}")
                else:
                    st.markdown(msg["text"])
    
    # Add refresh button for manual refresh
    if st.button("🔄 Refresh Messages", key="refresh_support"):
        pass  # Let natural rerun handle refresh
else:
    # Support ticket creation interface
    if st.session_state.get("show_support_form", False):
        with st.expander("🎆 **Start Live Support Chat**", expanded=True):
            st.write("Select your issue category:")
            
            categories = []
            for num, data in COMPLAINT_RAG_MAPPING.items():
                categories.append(f"{num}. {data['label']}")
            
            selected = st.selectbox("Issue Category", categories)
            category_num = int(selected.split(".")[0])
            
            description = st.text_area("Describe your issue:", placeholder="Please provide details about your problem...")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🚀 Start Live Chat", use_container_width=True):
                    if description.strip():
                        success, ticket_id = start_live_support(category_num, description)
                        if success:
                            st.success(f"Support ticket created: {ticket_id}")
                            st.session_state.show_support_form = False
                        else:
                            st.error("Failed to start support. Make sure support system is running.")
                    else:
                        st.error("Please describe your issue")
            
            with col2:
                if st.button("Cancel", use_container_width=True):
                    st.session_state.show_support_form = False

# Chat container
for i, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        
        # Timestamp
        msg_time = msg.get("time", "")
        if msg_time:
            align = "right" if msg["role"] == "user" else "left"
            st.markdown(
                f"<div style='font-size:12px; color:gray; text-align:{align}; margin-top:4px;'>{msg_time}</div>",
                unsafe_allow_html=True
            )
        
        # TTS button for bot messages
        if msg["role"] == "assistant":
            if st.button(st.session_state.lang_mgr.ui_text("listen"), key=f"tts_{i}"):
                audio_bytes = speak_text(msg["content"], st.session_state.user_language)
                if audio_bytes:
                    st.audio(audio_bytes, format="audio/wav")
                else:
                    st.error("Audio generation failed")
        
        # Add action buttons for bot responses with options
        if msg["role"] == "assistant" and i == len(st.session_state.messages) - 1:
            content = msg["content"].lower()
            
            # Bills options
            if "electricity" in content and "water" in content and "telecom" in content:
                st.write("")
                cols = st.columns(3)
                with cols[0]:
                    if st.button("⚡ Electricity", key=f"btn_elec_{i}"):
                        st.session_state.messages.append({"role": "user", "content": "open electricity"})
                        response = st.session_state.bot.chat("open electricity")
                        st.session_state.messages.append({"role": "assistant", "content": response})
                with cols[1]:
                    if st.button("💧 Water", key=f"btn_water_{i}"):
                        st.session_state.messages.append({"role": "user", "content": "open water"})
                        response = st.session_state.bot.chat("open water")
                        st.session_state.messages.append({"role": "assistant", "content": response})
                with cols[2]:
                    if st.button("📱 Telecom", key=f"btn_telecom_{i}"):
                        st.session_state.messages.append({"role": "user", "content": "open stc bill"})
                        response = st.session_state.bot.chat("open stc bill")
                        st.session_state.messages.append({"role": "assistant", "content": response})
            
            # Recharge options
            elif "stc recharge" in content and "mobily recharge" in content:
                st.write("")
                cols = st.columns(4)
                with cols[0]:
                    if st.button("🔵 STC", key=f"btn_stc_{i}"):
                        st.session_state.messages.append({"role": "user", "content": "open stc recharge"})
                        response = st.session_state.bot.chat("open stc recharge")
                        st.session_state.messages.append({"role": "assistant", "content": response})
                with cols[1]:
                    if st.button("🟢 Mobily", key=f"btn_mobily_{i}"):
                        st.session_state.messages.append({"role": "user", "content": "open mobily recharge"})
                        response = st.session_state.bot.chat("open mobily recharge")
                        st.session_state.messages.append({"role": "assistant", "content": response})
                with cols[2]:
                    if st.button("🟡 Zain", key=f"btn_zain_{i}"):
                        st.session_state.messages.append({"role": "user", "content": "open zain recharge"})
                        response = st.session_state.bot.chat("open zain recharge")
                        st.session_state.messages.append({"role": "assistant", "content": response})
                with cols[3]:
                    if st.button("🔴 Virgin", key=f"btn_virgin_{i}"):
                        st.session_state.messages.append({"role": "user", "content": "open virgin recharge"})
                        response = st.session_state.bot.chat("open virgin recharge")
                        st.session_state.messages.append({"role": "assistant", "content": response})

# Manual refresh for live support
if st.session_state.in_live_support:
    if st.button("🔄 Refresh Messages", key="refresh_support_main"):
        pass  # Let natural rerun handle refresh

# Chat input
if st.session_state.in_live_support:
    # Support chat input
    prompt = st.chat_input("💬 Type your message to support...")
    if prompt:
        # Send to backend
        if not send_support_message(prompt):
            st.error("Failed to send message")
else:
    # Regular chat input
    prompt = st.chat_input(st.session_state.lang_mgr.ui_text("placeholder"))
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt, "time": get_time()})

# Process bot response if last message is from user (only in regular chat mode)
if not st.session_state.in_live_support and st.session_state.messages and st.session_state.messages[-1]["role"] == "user":
    last_user_msg = st.session_state.messages[-1]["content"]
    
    prompt_en = st.session_state.lang_mgr.translate_from_user(last_user_msg, st.session_state.user_language)
    
    with st.spinner(st.session_state.lang_mgr.ui_text("processing") if st.session_state.user_language != "en" else "Processing..."):
        response_en = st.session_state.bot.chat(prompt_en)
    
    response = st.session_state.lang_mgr.translate(response_en, st.session_state.user_language)
    response = st.session_state.lang_mgr.format_response(response)
    
    st.session_state.messages.append({"role": "assistant", "content": response, "time": get_time()})