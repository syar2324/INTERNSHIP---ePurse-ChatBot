"""
Quick Start Script - Verify RAG Bot Installation
Run this to check if everything is set up correctly
"""

import sys
import os

def check_dependencies():
    """Check if all dependencies are installed"""
    print("="*70)
    print("CHECKING DEPENDENCIES")
    print("="*70)
    
    required = {
        'sentence_transformers': 'sentence-transformers',
        'faiss': 'faiss-cpu',
        'ollama': 'ollama',
        'numpy': 'numpy'
    }
    
    missing = []
    
    for module, package in required.items():
        try:
            __import__(module)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - MISSING")
            missing.append(package)
    
    if missing:
        print(f"\n⚠️ Missing packages: {', '.join(missing)}")
        print(f"\nInstall with: pip install {' '.join(missing)}")
        return False
    
    print("\n✅ All dependencies installed!")
    return True

def check_ollama():
    """Check if Ollama is running and model is available"""
    print("\n" + "="*70)
    print("CHECKING OLLAMA")
    print("="*70)
    
    try:
        import ollama
        
        # Check if Ollama is running
        try:
            models = ollama.list()
            print("✅ Ollama is running")
        except Exception as e:
            print("❌ Ollama is not running")
            print("\nStart Ollama:")
            print("  Windows: Run Ollama from Start Menu")
            print("  Or: ollama serve")
            return False
        
        # Check if llama3 is available
        model_names = [m['name'] for m in models.get('models', [])]
        
        if 'llama3' in model_names or 'llama3:latest' in model_names:
            print("✅ LLaMA 3 model available")
        else:
            print("❌ LLaMA 3 model not found")
            print("\nDownload with: ollama pull llama3")
            return False
        
        print("\n✅ Ollama ready!")
        return True
    
    except ImportError:
        print("❌ Ollama package not installed")
        print("\nInstall with: pip install ollama")
        return False

def check_kb():
    """Check if knowledge base exists"""
    print("\n" + "="*70)
    print("CHECKING KNOWLEDGE BASE")
    print("="*70)
    
    if os.path.exists("saudi_wallet_kb.json"):
        print("✅ Knowledge base found")
        
        # Check size
        size = os.path.getsize("saudi_wallet_kb.json")
        print(f"   Size: {size:,} bytes")
        
        return True
    else:
        print("❌ Knowledge base not found")
        print("\nMake sure saudi_wallet_kb.json is in the current directory")
        return False

def check_faiss_index():
    """Check if FAISS index exists"""
    print("\n" + "="*70)
    print("CHECKING FAISS INDEX")
    print("="*70)
    
    if os.path.exists("faiss_index.pkl") and os.path.exists("kb_metadata.pkl"):
        print("✅ FAISS index found")
        
        # Check sizes
        index_size = os.path.getsize("faiss_index.pkl")
        meta_size = os.path.getsize("kb_metadata.pkl")
        
        print(f"   Index: {index_size:,} bytes")
        print(f"   Metadata: {meta_size:,} bytes")
        
        return True
    else:
        print("⚠️ FAISS index not found")
        print("\nBuild index with: python rag_engine.py")
        return False

def test_rag():
    """Test RAG engine"""
    print("\n" + "="*70)
    print("TESTING RAG ENGINE")
    print("="*70)
    
    try:
        from rag_engine import RAGEngine
        
        print("Loading RAG engine...")
        rag = RAGEngine()
        
        print(f"✅ RAG engine loaded ({len(rag.kb_chunks)} chunks)")
        
        # Test search
        print("\nTesting search...")
        results = rag.search("How to send money?", top_k=1)
        
        if results:
            print(f"✅ Search working (score: {results[0]['score']:.3f})")
            print(f"   Result: {results[0]['text'][:100]}...")
        else:
            print("⚠️ No search results")
        
        return True
    
    except Exception as e:
        print(f"❌ RAG engine error: {e}")
        return False

def test_llm():
    """Test LLM manager"""
    print("\n" + "="*70)
    print("TESTING LLM MANAGER")
    print("="*70)
    
    try:
        from llm_manager import LLMManager
        
        print("Loading LLM manager...")
        llm = LLMManager()
        
        print("✅ LLM manager loaded")
        
        # Test small talk
        print("\nTesting small talk...")
        response = llm.generate_small_talk("Hi!")
        
        if response:
            print(f"✅ LLM working")
            print(f"   Response: {response[:100]}...")
        else:
            print("⚠️ No response")
        
        return True
    
    except Exception as e:
        print(f"❌ LLM manager error: {e}")
        return False

def test_bot():
    """Test conversational bot"""
    print("\n" + "="*70)
    print("TESTING CONVERSATIONAL BOT")
    print("="*70)
    
    try:
        from conversational_bot import ConversationalBot
        
        print("Loading conversational bot...")
        bot = ConversationalBot(user_id="QUICKSTART_TEST")
        
        print("✅ Bot loaded")
        
        # Test chat
        print("\nTesting chat...")
        response = bot.chat("How to send money?")
        
        if response:
            print(f"✅ Chat working")
            print(f"   Response: {response[:150]}...")
        else:
            print("⚠️ No response")
        
        return True
    
    except Exception as e:
        print(f"❌ Bot error: {e}")
        return False

def main():
    """Run all checks"""
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*15 + "ePURSE RAG BOT - QUICK START" + " "*25 + "║")
    print("╚" + "="*68 + "╝")
    print()
    
    checks = [
        ("Dependencies", check_dependencies),
        ("Ollama", check_ollama),
        ("Knowledge Base", check_kb),
        ("FAISS Index", check_faiss_index),
        ("RAG Engine", test_rag),
        ("LLM Manager", test_llm),
        ("Conversational Bot", test_bot)
    ]
    
    results = {}
    
    for name, check_func in checks:
        try:
            results[name] = check_func()
        except Exception as e:
            print(f"\n❌ {name} check failed: {e}")
            results[name] = False
    
    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    
    for name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {name}")
    
    all_passed = all(results.values())
    
    print("\n" + "="*70)
    
    if all_passed:
        print("🎉 ALL CHECKS PASSED!")
        print("="*70)
        print("\nYour bot is ready to use!")
        print("\nNext steps:")
        print("  1. Run GUI: python test_gui.py")
        print("  2. Or integrate with your app")
        print("  3. Read README_RAG.md for details")
    else:
        print("⚠️ SOME CHECKS FAILED")
        print("="*70)
        print("\nPlease fix the issues above and run again.")
        print("\nQuick fixes:")
        print("  • Missing packages: pip install -r requirements_rag.txt")
        print("  • Ollama not running: ollama serve")
        print("  • Model missing: ollama pull llama3")
        print("  • Index missing: python rag_engine.py")
    
    print("\n" + "="*70)
    print()

if __name__ == "__main__":
    main()
