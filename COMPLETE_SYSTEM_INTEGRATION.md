# ePurse Complete System Integration

## 🏗️ **Complete System Architecture**

### **5 Integrated Components:**

1. **📱 Mobile Chatbot API** (Port 8001) - For mobile app team
2. **🌐 Website Chatbot API** (Port 8002) - For website team  
3. **🤖 Main Chatbot App** (Port 8501) - Streamlit interface with your test users
4. **🎯 Support Backend** (Port 5050) - Core support system
5. **👨💼 Agent Dashboard** (Port 8502) - Agent interface with your operators

## 🔗 **How They Work Together:**

### **Data Flow:**
```
Mobile App → Mobile API (8001) → Simple Chatbot → Ticket System
Website → Website API (8002) → Simple Chatbot → Support Backend (5050)
Main App (8501) → Simple Chatbot → Support Backend (5050)
Agent Dashboard (8502) → Support Backend (5050)
```

### **User Integration:**
- **Your Test Users**: CUST0001 (Umar), CUST0002 (Ayesha), CUST0003 (Fahad), CUST0004 (Zainab)
- **Your Agents**: OP1 (Ahmed), OP2 (Yusuf), OP3 (Omar), OP4 (Bilal), OP5 (Hamza), OP6 (Salman)

## 🚀 **Complete System Startup:**

### **Single Command Start:**
```cmd
cd "C:\Users\SYED MOHAMMED UMAR\OneDrive\Desktop\bot api"
start_complete_system.bat
```

### **Individual System Start:**
```cmd
# Terminal 1: Mobile API
python mobile_chatbot_api.py

# Terminal 2: Website API  
python website_chatbot_api.py

# Terminal 3: Main Chatbot App
python -m streamlit run app.py --server.address 0.0.0.0 --server.port 8501

# Terminal 4: Support Backend
cd support_system_pg
python api_pg.py

# Terminal 5: Agent Dashboard
cd support_system_pg
python -m streamlit run agent_dashboard.py --server.address 0.0.0.0 --server.port 8502
```

## 🌐 **All Access URLs:**

### **For Development Teams:**
- **Mobile Team**: `http://192.168.1.26:8001/docs`
- **Website Team**: `http://192.168.1.26:8002/docs`

### **For Testing & Management:**
- **Main Chatbot**: `http://192.168.1.26:8501` (Test with CUST0001-CUST0004)
- **Agent Dashboard**: `http://192.168.1.26:8502` (Login as OP1-OP6)
- **Support Backend**: `http://192.168.1.26:5050`

## 🎯 **Complete Testing Workflow:**

### **Step 1: Start All Systems**
```cmd
start_complete_system.bat
```

### **Step 2: Test Customer Journey**
1. **Open Main App**: `http://192.168.1.26:8501`
2. **Select User**: CUST0001 (Umar)
3. **Start Chat**: Type "talk to agent"
4. **Create Support Session**: Fill category and description

### **Step 3: Test Agent Response**
1. **Open Agent Dashboard**: `http://192.168.1.26:8502`
2. **Login as Agent**: Select Ahmed (OP1)
3. **Check Queue**: See waiting customer
4. **Join Session**: Click JOIN button
5. **Respond to Customer**: Type response

### **Step 4: Test API Integration**
```powershell
# Test mobile API with your users
$body = @{ user_id = "CUST0001"; message = "help" } | ConvertTo-Json
$response = Invoke-RestMethod -Uri "http://192.168.1.26:8001/chat" -Method POST -Headers @{"Content-Type"="application/json"} -Body $body
Write-Host $response.response

# Test website API with agent support
$body = @{ user_id = "CUST0002"; message = "talk to agent" } | ConvertTo-Json
$response = Invoke-RestMethod -Uri "http://192.168.1.26:8002/chat" -Method POST -Headers @{"Content-Type"="application/json"} -Body $body
Write-Host $response.response
```

## 📋 **Integration Features:**

### **✅ What Works Together:**
- APIs use same chatbot logic as main app
- Agent dashboard connects to same backend as APIs
- Test users (CUST0001-CUST0004) work across all systems
- Agents (OP1-OP6) can handle sessions from any source
- Tickets created via API appear in main app
- Support sessions from main app appear in agent dashboard

### **✅ Team Separation:**
- **Mobile Team**: Gets API without agent features
- **Website Team**: Gets API with full agent support
- **Management**: Can test everything via main app and agent dashboard

## 🎯 **Complete System Ready:**

All 5 components now work together as one integrated ePurse support system with proper team separation and full functionality!

**Start with: `start_complete_system.bat` 🚀**