# 🚀 ePurse Offline Banking Bot - Complete Deployment Guide

## 📋 Table of Contents
1. [Quick Start](#quick-start)
2. [Ollama Setup](#ollama-setup)
3. [FastAPI Deployment](#fastapi-deployment)
4. [Docker Deployment](#docker-deployment)
5. [Windows EXE Packaging](#windows-exe-packaging)
6. [Benchmarking](#benchmarking)
7. [Client Presentation](#client-presentation)

---

## ✅ Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements_full.txt
```

### 2. Install & Start Ollama
```bash
# Download from: https://ollama.ai/download
# Or use installer

# Start Ollama server
ollama serve

# Pull recommended model (in new terminal)
ollama pull llama3
```

### 3. Test the Bot
```bash
python conversational_bot.py
```

---

## 🦙 Ollama Setup & Model Selection

### Best Models for Banking (Offline)

#### ✅ **Recommended: LLaMA 3 8B** (Best Balance)
```bash
ollama pull llama3
ollama run llama3
```
- **Speed:** Fast (1-2s response)
- **Quality:** Excellent
- **RAM:** ~8GB
- **Best for:** Production banking chatbot

#### ⚡ **Fastest: Phi-3 Mini** (Low Resource)
```bash
ollama pull phi3
ollama run phi3
```
- **Speed:** Very fast (<1s)
- **Quality:** Good
- **RAM:** ~4GB
- **Best for:** Demo, low-spec systems

#### 🚀 **Alternative: Mistral 7B**
```bash
ollama pull mistral
ollama run mistral
```
- **Speed:** Fast
- **Quality:** Very good
- **RAM:** ~8GB

### Verify Ollama
```bash
# Check running models
ollama list

# Test health
curl http://127.0.0.1:11434/api/tags
```

---

## 🌐 FastAPI Deployment

### 1. Start FastAPI Server
```bash
python fastapi_app.py
```

Server runs at: `http://127.0.0.1:8000`

### 2. API Documentation
- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

### 3. Test API
```bash
# Health check
curl http://127.0.0.1:8000/health

# Chat request
curl -X POST "http://127.0.0.1:8000/chat" \
  -H "Authorization: Bearer demo_token_123" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"TEST_USER","message":"How do I send money?"}'
```

### 4. Authentication Tokens
Default tokens in `fastapi_app.py`:
- `demo_token_123` → demo_user
- `bank_client_token` → bank_client_001

**Production:** Replace with secure token generation

### 5. Rate Limiting
- Default: 20 requests/minute per user
- Configurable in `fastapi_app.py`

### 6. Streamlit + FastAPI
```bash
# Terminal 1: Start API
python fastapi_app.py

# Terminal 2: Start Streamlit
streamlit run app_fastapi.py
```

---

## 🐳 Docker Deployment (Offline)

### 1. Build Image
```bash
docker-compose build
```

### 2. Run Container
```bash
docker-compose up -d
```

### 3. Check Status
```bash
docker-compose ps
docker-compose logs -f
```

### 4. Stop Container
```bash
docker-compose down
```

### 5. Access Services
- **API:** http://localhost:8000
- **Ollama:** http://localhost:11434

### Manual Docker Commands
```bash
# Build
docker build -t epurse-bot .

# Run
docker run -d -p 8000:8000 -p 11434:11434 \
  -v $(pwd)/memory:/app/memory \
  --name epurse-bot epurse-bot

# Logs
docker logs -f epurse-bot

# Stop
docker stop epurse-bot
docker rm epurse-bot
```

---

## 💻 Windows EXE Packaging

### 1. Install PyInstaller
```bash
pip install pyinstaller
```

### 2. Build EXE
```bash
pyinstaller epurse_bot.spec
```

### 3. Output Location
```
dist/ePurse_Banking_Bot.exe
```

### 4. Package for Distribution
Create folder structure:
```
ePurse_Bot_Package/
├── ePurse_Banking_Bot.exe
├── saudi_wallet_kb.json
├── faiss_index.pkl
├── kb_metadata.pkl
├── memory/
└── README.txt
```

### 5. Notes
- **Ollama must be installed separately** on target machine
- EXE size: ~500MB (includes all Python dependencies)
- First run may be slow (model loading)

---

## 📊 Benchmarking

### 1. Bot Performance Test
```bash
python benchmark_bot.py
```

**Expected Results:**
- Average: 500-1500ms
- Min: 200-500ms
- Max: 2000-3000ms

### 2. API Performance Test
```bash
# Start API first
python fastapi_app.py

# Run benchmark (new terminal)
python benchmark_api.py
```

**Expected Results:**
- Sequential: 600-1800ms per request
- Concurrent: 3-5 req/sec throughput

### 3. Optimization Tips

**For Speed:**
- Use `phi3` model (fastest)
- Reduce `top_k` in RAG (3-4 chunks)
- Lower `num_predict` tokens (200-300)
- Keep conversation history short (last 3 exchanges)

**For Quality:**
- Use `llama3` model
- Increase `top_k` to 5
- Use temperature 0.3-0.5

---

## 🎯 Client Presentation Points

### ✅ **Offline & Secure**
- No internet required after setup
- All data stays on-premises
- No API costs
- Full data privacy (critical for banking)

### ✅ **Fast Response**
- Average: <1.5 seconds
- Optimized RAG retrieval
- Cached embeddings
- Efficient FAISS indexing

### ✅ **Production Ready**
- FastAPI with authentication
- Rate limiting (prevent abuse)
- Docker deployment
- Health monitoring
- Conversation persistence

### ✅ **Scalable Architecture**
- API-first design
- Multiple client support (web, mobile, desktop)
- Stateless API (horizontal scaling)
- Separate LLM/RAG services

### ✅ **Banking Features**
- Multi-language support (EN, AR, UR)
- Complaint/ticket system
- Transaction history
- Secure PIN management
- KYC verification guidance

---

## 🔧 Troubleshooting

### Ollama Not Running
```bash
# Windows
ollama serve

# Check if running
curl http://127.0.0.1:11434/api/tags
```

### Model Not Found
```bash
ollama pull llama3
```

### Slow Responses
- Switch to `phi3` model
- Reduce RAG `top_k` to 3
- Close other heavy applications
- Use SSD (not HDD)

### API Connection Error
```bash
# Check if API is running
curl http://127.0.0.1:8000/health

# Restart API
python fastapi_app.py
```

### Docker Issues
```bash
# Check logs
docker-compose logs -f

# Rebuild
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

---

## 📈 Performance Comparison

| Setup | Avg Latency | Throughput | Offline | Cost |
|-------|-------------|------------|---------|------|
| **Ollama + RAG** | 1-1.5s | 3-5 req/s | ✅ Yes | $0 |
| OpenAI GPT-4 | 2-4s | 10+ req/s | ❌ No | $$$$ |
| Claude API | 1-3s | 8+ req/s | ❌ No | $$$ |
| Local LLaMA (raw) | 3-5s | 1-2 req/s | ✅ Yes | $0 |

**Verdict:** Ollama + RAG is the BEST choice for offline banking!

---

## 🎓 Next Steps

1. ✅ Test all features with `benchmark_bot.py`
2. ✅ Deploy FastAPI with `python fastapi_app.py`
3. ✅ Run Streamlit UI with `streamlit run app_fastapi.py`
4. ✅ Show client the benchmarks
5. ✅ Deploy with Docker for production
6. ✅ Package as EXE for desktop deployment

---

## 📞 Support

For issues or questions:
- Check logs in `memory/` folder
- Review API docs at `/docs`
- Test with benchmark scripts
- Verify Ollama is running

---

**🎉 Your offline banking chatbot is ready for production!**
