# 🏦 ePurse Customer Authentication System

**Amazon Q-style customer onboarding with phone/email + OTP + session resume**

---

## 🎯 What's New

✅ **Customer Identity Management** - No more "STREAMLIT_USER"  
✅ **Phone/Email Login** - OTP-based secure authentication  
✅ **Session Resume** - Continue previous support chats  
✅ **Secure Tokens** - All API calls use customer tokens  
✅ **Amazon Q Style** - Professional customer experience  

---

## 🚀 Quick Setup

### 1. Apply Database Schema
```bash
python setup_customer_auth_final.py
```

### 2. Start Backend
```bash
cd support_system_pg
python api_pg.py
```

### 3. Start Frontend
```bash
streamlit run app.py
```

### 4. Test System
```bash
python test_customer_auth.py
```

---

## 🔄 Customer Journey

### 🆕 New Customer Flow
```
1. Open app → Login screen appears
2. Enter phone/email → Click "Send OTP"
3. Check console for OTP → Enter OTP → Verify
4. ✅ Logged in with unique customer_id
5. Chat with bot OR start support ticket
6. Support ticket uses real customer identity
```

### 🔄 Returning Customer Flow
```
1. Open app → Login screen appears
2. Enter same phone/email → OTP verification
3. ✅ Logged in → Sidebar shows "Resume Support"
4. Click "Resume" → Continue previous chat
5. All history and context preserved
```

---

## 🎯 Key Features

### 🔐 Secure Authentication
- **OTP-based login** (phone/email)
- **Session tokens** (24-hour expiry)
- **Customer isolation** (no cross-access)
- **Token validation** on all API calls

### 💬 Amazon Q-Style Experience
- **Professional onboarding** flow
- **Resume previous chats** functionality
- **Complete session context** for agents
- **Secure customer identity** throughout

### 🎫 Enhanced Support System
- **Real customer IDs** in tickets
- **Session ownership** validation
- **Chat history** preservation
- **Multi-session** support per customer

---

## 📊 Database Schema

### `customers` Table
```sql
customer_id UUID PRIMARY KEY
phone VARCHAR(20) UNIQUE
email VARCHAR(120) UNIQUE  
name VARCHAR(80)
created_at TIMESTAMP
```

### `customer_otps` Table
```sql
otp_id SERIAL PRIMARY KEY
phone/email VARCHAR
otp_code VARCHAR(10)
expires_at TIMESTAMP
is_used BOOLEAN
```

### `customer_sessions` Table
```sql
session_token VARCHAR(120) PRIMARY KEY
customer_id UUID REFERENCES customers
expires_at TIMESTAMP
is_active BOOLEAN
```

---

## 🔧 API Endpoints

### Authentication
```bash
POST /auth/request_otp
POST /auth/verify_otp
GET /auth/me
POST /auth/logout
```

### Support (Token Required)
```bash
POST /support/start_inapp_chat
GET /support/session/<id>
POST /support/session/<id>/send
GET /support/my_sessions
```

### Headers Required
```
X-CUSTOMER-TOKEN: <session_token>
```

---

## 🧪 Testing

### Manual Test
```bash
python test_customer_auth.py
```

### Expected Flow
1. ✅ OTP request successful
2. ✅ OTP verification successful  
3. ✅ Profile fetch successful
4. ✅ Support chat created
5. ✅ Message sent successfully
6. ✅ Session resume working

---

## 🔍 Troubleshooting

### Backend Not Starting
```bash
# Check PostgreSQL
psql -U postgres -d epurse_support -c "SELECT 1;"

# Apply schema
python setup_customer_auth_final.py

# Start API
cd support_system_pg && python api_pg.py
```

### OTP Not Working
- Check backend console for OTP codes
- OTP expires in 5 minutes
- Each OTP can only be used once

### Token Errors
- Tokens expire in 24 hours
- Use exact token from login response
- Include `X-CUSTOMER-TOKEN` header

### Session Resume Not Working
- Customer must be logged in with same phone/email
- Only WAITING/ACTIVE sessions appear
- Check backend logs for errors

---

## 🎉 Success Indicators

### ✅ Login Working
- Customer sees login screen first
- OTP appears in backend console
- Login redirects to main chat

### ✅ Identity Working  
- Sidebar shows customer ID (truncated)
- Bot uses real customer_id (not STREAMLIT_USER)
- Each customer has separate chat history

### ✅ Resume Working
- Sidebar shows "Resume Support" section
- Active chats appear as buttons
- Clicking resumes the exact session

### ✅ Security Working
- Customers can't access other's sessions
- All API calls require valid tokens
- Expired tokens are rejected

---

## 🔄 Migration from Old System

### Before (Insecure)
```python
# Everyone was "STREAMLIT_USER"
user_id = "STREAMLIT_USER"
```

### After (Secure)
```python
# Each customer has unique ID
user_id = st.session_state.customer_id
token = st.session_state.customer_token
```

---

## 🚀 Production Deployment

### 1. SMS/Email Integration
Replace console OTP with real SMS/Email:
```python
# In api_pg.py auth_request_otp()
# Replace: print(f"[OTP] {otp}")
# With: send_sms(phone, otp) or send_email(email, otp)
```

### 2. Security Hardening
- Use HTTPS in production
- Implement rate limiting on OTP requests
- Add CAPTCHA for OTP requests
- Use stronger session tokens

### 3. Monitoring
- Log all authentication attempts
- Monitor failed OTP attempts
- Track session usage patterns
- Alert on suspicious activity

---

## 📞 Support

### Issues
- Check backend console for errors
- Verify PostgreSQL connection
- Test with `test_customer_auth.py`

### Success Metrics
- ✅ Unique customer identities
- ✅ Secure session management  
- ✅ Resume chat functionality
- ✅ Amazon Q-style experience

---

**🎉 Your ePurse bot now has enterprise-grade customer authentication!**