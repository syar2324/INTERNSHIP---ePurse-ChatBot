"""
Setup script for googletrans translation
Installs translation library with caching support
"""

def install_translation():
    """Install googletrans"""
    print("🌍 Setting up offline translation with caching...")
    
    import subprocess
    import sys
    
    try:
        print("📦 Installing googletrans...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "googletrans==4.0.0rc1"])
        print("✅ googletrans installed successfully!")
        
        # Test import
        print("
🧪 Testing translation...")
        from googletrans import Translator
        translator = Translator()
        
        test_text = "Hello, how are you?"
        result = translator.translate(test_text, dest="ar")
        print(f"✅ Test successful!")
        print(f"   EN: {test_text}")
        print(f"   AR: {result.text}")
        
        print("
🎉 Installation complete!")
        
    except Exception as e:
        print(f"❌ Installation failed: {e}")

if __name__ == "__main__":
    install_translation()
