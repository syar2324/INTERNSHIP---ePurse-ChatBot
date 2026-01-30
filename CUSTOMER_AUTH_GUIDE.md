# 🚀 Customer Authentication System - Quick Start Guide

## ✅ What's New

Your ePurse bot now has **complete customer onboarding** with:

✅ **Phone/Email Login** - Customers enter phone or email  
✅ **OTP Verification** - 6-digit code for security  
✅ **Unique Customer IDs** - Each customer gets separate identity  
✅ **Session Management** - Secure token-based authentication  
✅ **Resume Chat** - Customers can continue previous support sessions  
✅ **Amazon Q Style** - Professional customer support workflow  

---

## 🏃‍♂️ Quick Setup (3 Steps)

### Step 1: Setup Database Tables
```bash
python setup_customer_auth.py
```

### Step 2: Start Support API
```bash
cd support_system_pg
python api_pg.py
```

### Step 3: Run New App
```bash
streamlit run app_with_auth.py
```

---

## 🧪 Test the System

### Test Customer 1 (Phone)
- **Phone**: `+966501234567`
- **Name**: `Test Customer`

### Test Customer 2 (Email)  
- **Email**: `test@example.com`
- **Name**: `Email Customer`

### OTP Process
1. Enter phone/email → Click "Send OTP"
2. Check API console for OTP code (e.g., `[OTP] phone=+966501234567 OTP=123456`)
3. Enter OTP → Click "Verify & Login"
4. ✅ You're logged in!

---

## 🔄 Customer Journey

### New Customer Flow
```
1. Open app → Login screen appears
2. Enter phone/email → OTP sent
3. Enter OTP → Customer created + logged in
4. Use bot normally with unique customer_id
5. Raise support tickets → Queue for operator
6. Chat with operator → Session saved
```

### Returning Customer Flow  
```
1. Open app → Login screen appears
2. Enter same phone/email → OTP sent
3. Enter OTP → Same customer_id retrieved
4. Sidebar shows "Resume Support Chat"
5. Click to continue previous sessions
6. Full chat history restored
```

---

## 🎯 Key Features

### 🔐 Secure Authentication
- Token-based sessions (24-hour expiry)
- OTP verification (5-minute expiry)
- Customer data isolation

### 💬 Session Management
- Resume active support chats
- View all customer tickets
- Operator context preserved

### 🏢 Amazon Q Ready
- Complete customer onboarding
- Professional support workflow
- Agent dashboard integration
- SLA monitoring ready

---

## 🔧 Configuration

### OTP Settings (api_pg.py)
```python
# OTP expiry time
expires_at = datetime.utcnow() + timedelta(minutes=5)

# Session expiry time  
def create_customer_session(customer_id, hours=24):
```

### Database Connection (setup_customer_auth.py)
```python
DB_CONFIG = {
    'host': 'localhost',
    'database': 'epurse_support', 
    'user': 'postgres',
    'password': 'password'
}
```

---

## 🚨 Troubleshooting

### "Backend connection failed"
- Make sure `python support_system_pg/api_pg.py` is running
- Check if port 5050 is available

### "Invalid OTP"
- Check API console for printed OTP
- OTP expires in 5 minutes
- Make sure phone/email matches exactly

### "Database error"
- Ensure PostgreSQL is running
- Database `epurse_support` must exist
- Run `python setup_customer_auth.py` first

---

## 📊 Database Schema

### New Tables Added
```sql
customers          -- Customer profiles (phone/email/name)
customer_otps      -- OTP verification codes  
customer_sessions  -- Login session tokens
```

### Existing Tables (unchanged)
```sql
tickets           -- Support tickets
chat_sessions     -- Live support sessions
chat_messages     -- Chat history
operators         -- Support agents
```

---

## 🎉 Success Indicators

✅ **Login works**: Customer can enter phone/email + OTP  
✅ **Unique identity**: Each customer has separate bot memory  
✅ **Resume chat**: Returning customers see "Resume Support Chat"  
✅ **Secure access**: Customers can only see their own tickets  
✅ **Operator ready**: Agents get full customer context  

---

## 🔄 Migration from Old System

### Before (Hardcoded)
```python
st.session_state.bot = ePurseAssistant(user_id="STREAMLIT_USER")
```

### After (Dynamic)  
```python
st.session_state.bot = ePurseAssistant(user_id=st.session_state.customer_id)
```

**Result**: Every customer now has separate identity and chat history!

---

## 🚀 Production Deployment

### SMS/Email Integration
Replace console OTP with real SMS/Email:
```python
# In api_pg.py, replace:
print(f"[OTP] phone={phone} OTP={otp}")

# With:
send_sms(phone, f"Your ePurse OTP: {otp}")
# or
send_email(email, f"Your ePurse OTP: {otp}")
```

### Security Enhancements
- Use HTTPS in production
- Implement rate limiting on OTP requests
- Add CAPTCHA for bot protection
- Monitor failed login attempts

---

**🎯 Your ePurse bot is now ready for enterprise deployment with complete customer authentication!**