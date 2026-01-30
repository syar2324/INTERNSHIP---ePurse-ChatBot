# ⚡ Quick Reference Card - ePurse Banking Bot

## 🚀 Quick Start Commands

### Start Everything
```bash
# 1. Start Ollama (Terminal 1)
ollama serve

# 2. Start FastAPI (Terminal 2)
python fastapi_app.py

# 3. Start Streamlit (Terminal 3)
streamlit run app_fastapi.py
```

### Windows Quick Start
```bash
start_server.bat
```

---

## 🦙 Ollama Commands

```bash
# Install model
ollama pull llama3

# List models
ollama list

# Run model interactively
ollama run llama3

# Check if running
curl http://127.0.0.1:11434/api/tags
```

### Recommended Models
- **llama3** - Best quality (8GB RAM)
- **phi3** - Fastest (4GB RAM)
- **mistral** - Good balance (8GB RAM)

---

## 🌐 API Endpoints

### Base URL
```
http://127.0.0.1:8000
```

### Health Check
```bash
curl http://127.0.0.1:8000/health
```

### Chat
```bash
curl -X POST "http://127.0.0.1:8000/chat" \
  -H "Authorization: Bearer demo_token_123" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"USER123","message":"How do I send money?"}'
```

### Get History
```bash
curl -X POST "http://127.0.0.1:8000/chat/history" \
  -H "Authorization: Bearer demo_token_123" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"USER123","message":""}'
```

### Clear History
```bash
curl -X POST "http://127.0.0.1:8000/chat/clear" \
  -H "Authorization: Bearer demo_token_123" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"USER123","message":""}'
```

---

## 📊 Benchmarking

### Bot Performance
```bash
python benchmark_bot.py
```

### API Performance
```bash
# Start API first
python fastapi_app.py

# Run benchmark (new terminal)
python benchmark_api.py
```

---

## 🐳 Docker Commands

### Build & Run
```bash
docker-compose up -d
```

### View Logs
```bash
docker-compose logs -f
```

### Stop
```bash
docker-compose down
```

### Rebuild
```bash
docker-compose build --no-cache
docker-compose up -d
```

---

## 💻 Windows EXE

### Build
```bash
pip install pyinstaller
pyinstaller epurse_bot.spec
```

### Output
```
dist/ePurse_Banking_Bot.exe
```

---

## 🔑 Default Auth Tokens

```
demo_token_123      → demo_user
bank_client_token   → bank_client_001
```

**Change these in production!**

---

## 📁 Important Files

```
fastapi_app.py          - API server
conversational_bot.py   - Main bot logic
rag_engine.py           - RAG search
llm_manager.py          - Ollama interface
saudi_wallet_kb.json    - Knowledge base
faiss_index.pkl         - Vector index
app_fastapi.py          - Streamlit UI
```

---

## 🔧 Troubleshooting

### Ollama not running
```bash
ollama serve
```

### Model not found
```bash
ollama pull llama3
```

### API not responding
```bash
# Check if running
curl http://127.0.0.1:8000/health

# Restart
python fastapi_app.py
```

### Slow responses
- Switch to `phi3` model
- Reduce RAG `top_k` to 3
- Close heavy apps

---

## 📈 Performance Targets

- **Response Time:** < 1.5s average
- **Throughput:** 3-5 req/sec
- **Uptime:** 99.9%
- **Error Rate:** < 1%

---

## 🎯 Testing Queries

```
"How do I send money?"
"What are the transaction limits?"
"How to reset my PIN?"
"My transaction failed"
"How to add nominee?"
"What is KYC verification?"
"How to pay electricity bill?"
```

---

## 📞 URLs

- **API:** http://127.0.0.1:8000
- **Docs:** http://127.0.0.1:8000/docs
- **Streamlit:** http://127.0.0.1:8501
- **Ollama:** http://127.0.0.1:11434

---

## ✅ Pre-Deployment Checklist

- [ ] Ollama installed and running
- [ ] Model downloaded (llama3)
- [ ] Dependencies installed
- [ ] API starts successfully
- [ ] Health check passes
- [ ] Benchmark results acceptable
- [ ] Auth tokens configured
- [ ] Rate limits set
- [ ] Logs configured
- [ ] Backup strategy ready

---

**📚 Full docs: DEPLOYMENT_GUIDE.md**
**🎯 Client info: CLIENT_PRESENTATION.md**
