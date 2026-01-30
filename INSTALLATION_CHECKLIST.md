# ✅ Installation Checklist

## Pre-Installation

- [ ] Python 3.8+ installed
- [ ] 8GB+ RAM available
- [ ] 10GB+ free disk space
- [ ] Internet connection (for downloads)

---

## Step 1: Install Ollama

### Windows
- [ ] Download from https://ollama.ai/download
- [ ] Run installer
- [ ] Verify: `ollama --version`

### Verify Ollama is Running
```bash
ollama list
```

Should show available models (may be empty initially).

---

## Step 2: Download LLaMA 3

```bash
ollama pull llama3
```

- [ ] Command executed
- [ ] Download completed (~4.7GB)
- [ ] Verify: `ollama list` shows `llama3`

**Expected output:**
```
NAME            ID              SIZE    MODIFIED
llama3:latest   abc123def456    4.7 GB  X minutes ago
```

---

## Step 3: Install Python Dependencies

```bash
pip install -r requirements_rag.txt
```

- [ ] Command executed
- [ ] All packages installed successfully

**Packages installed:**
- [ ] sentence-transformers
- [ ] faiss-cpu
- [ ] ollama
- [ ] numpy

**Verify:**
```bash
pip list | grep -E "sentence-transformers|faiss|ollama|numpy"
```

---

## Step 4: Build FAISS Index

```bash
python rag_engine.py
```

- [ ] Script executed
- [ ] No errors
- [ ] Files created:
  - [ ] `faiss_index.pkl`
  - [ ] `kb_metadata.pkl`

**Expected output:**
```
[RAG] Initializing RAG Engine...
[RAG] Loading embedding model: all-MiniLM-L6-v2...
[RAG] Building FAISS index...
[RAG] Generating embeddings...
[RAG] ✅ Index built: 1234 vectors
[RAG] ✅ Ready! 1234 KB chunks indexed
```

---

## Step 5: Verify Installation

```bash
python quickstart.py
```

- [ ] All checks passed

**Expected output:**
```
✅ PASS - Dependencies
✅ PASS - Ollama
✅ PASS - Knowledge Base
✅ PASS - FAISS Index
✅ PASS - RAG Engine
✅ PASS - LLM Manager
✅ PASS - Conversational Bot

🎉 ALL CHECKS PASSED!
```

---

## Step 6: Test Components

### Test RAG Engine
```bash
python rag_engine.py
```
- [ ] Search test passed
- [ ] Results returned

### Test LLM Manager
```bash
python llm_manager.py
```
- [ ] LLM loaded
- [ ] Response generated

### Test Full Bot
```bash
python conversational_bot.py
```
- [ ] Bot initialized
- [ ] Conversation test passed

---

## Step 7: Test GUI

```bash
python test_gui.py
```

- [ ] GUI opened
- [ ] Bot initialized
- [ ] Can send messages
- [ ] Receives responses

---

## Step 8: Run Examples

```bash
python examples.py
```

- [ ] Examples menu displayed
- [ ] Can run examples
- [ ] All examples work

---

## Troubleshooting

### Issue: Ollama not running
**Solution:**
```bash
ollama serve
```

### Issue: Model not found
**Solution:**
```bash
ollama pull llama3
```

### Issue: FAISS index missing
**Solution:**
```bash
python rag_engine.py
```

### Issue: Out of memory
**Solution:** Use smaller model
```bash
ollama pull phi3
```
Edit `llm_manager.py`:
```python
llm = LLMManager(model="phi3")
```

### Issue: Slow responses
**Solutions:**
1. Use smaller model (phi3)
2. Reduce `top_k` in RAG search
3. Lower `num_predict` in LLM

---

## Post-Installation

- [ ] Read `README_RAG.md`
- [ ] Review `SETUP_GUIDE.md`
- [ ] Check `IMPLEMENTATION_SUMMARY.md`
- [ ] Test with your own queries
- [ ] Integrate with your app

---

## Final Verification

Run this command to verify everything:
```bash
python -c "from conversational_bot import ConversationalBot; bot = ConversationalBot(); print('✅ Bot ready!'); print(bot.chat('Hi!'))"
```

**Expected:** Bot initializes and responds to "Hi!"

---

## Success Criteria

✅ All checks in `quickstart.py` pass
✅ GUI test works
✅ Examples run successfully
✅ Bot responds to queries
✅ No errors in console

---

## Next Steps

1. **Integrate with your app**
   - Import `ConversationalBot`
   - Replace existing chat logic
   - Test thoroughly

2. **Customize**
   - Adjust confidence threshold
   - Change LLM model
   - Modify prompts

3. **Deploy**
   - Test with real users
   - Monitor performance
   - Collect feedback

---

## Support

If you encounter issues:

1. Check this checklist
2. Run `python quickstart.py`
3. Review console logs
4. Check `SETUP_GUIDE.md`
5. Verify Ollama: `ollama list`

---

## Estimated Time

- **Installation**: 15-20 minutes
- **Testing**: 5-10 minutes
- **Total**: 20-30 minutes

(Depends on internet speed for downloads)

---

## System Requirements Met?

- [ ] Python 3.8+: `python --version`
- [ ] RAM 8GB+: Check system info
- [ ] Disk 10GB+: Check free space
- [ ] Ollama installed: `ollama --version`
- [ ] LLaMA 3 downloaded: `ollama list`

---

## Ready to Go?

If all checkboxes are checked, you're ready! 🎉

Start using your bot:
```python
from conversational_bot import ConversationalBot

bot = ConversationalBot(user_id="YOUR_USER_ID")
response = bot.chat("How do I send money?")
print(response)
```

---

**Installation Date**: _____________

**Installed By**: _____________

**Status**: ✅ Complete / ⚠️ Pending / ❌ Issues

**Notes**:
_____________________________________________
_____________________________________________
_____________________________________________
