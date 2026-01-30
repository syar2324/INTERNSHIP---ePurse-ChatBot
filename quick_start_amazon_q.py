"""
Quick Start Script for Amazon Q Integration
Runs backend server and provides test interface
"""

import subprocess
import sys
import time
import requests
import json
from threading import Thread
import webbrowser

def install_requirements():
    """Install required packages"""
    print("📦 Installing requirements...")
    
    requirements = [
        "fastapi",
        "uvicorn", 
        "pydantic",
        "requests"
    ]
    
    for req in requirements:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", req])
        except subprocess.CalledProcessError:
            print(f"❌ Failed to install {req}")
            return False
    
    print("✅ Requirements installed")
    return True

def start_backend_server():
    """Start the backend API server"""
    print("🚀 Starting backend server...")
    
    try:
        # Start server in background
        process = subprocess.Popen([
            sys.executable, "amazon_q_backend.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Wait for server to start
        time.sleep(3)
        
        # Check if server is running
        response = requests.get("http://localhost:8001/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend server started successfully")
            return process
        else:
            print("❌ Backend server failed to start")
            return None
            
    except Exception as e:
        print(f"❌ Error starting backend: {e}")
        return None

def test_integration():
    """Run integration tests"""
    print("\n🧪 Running integration tests...")
    
    try:
        subprocess.run([sys.executable, "test_amazon_q_integration.py"], check=True)
        print("✅ All tests passed")
        return True
    except subprocess.CalledProcessError:
        print("❌ Some tests failed")
        return False

def demo_conversation():
    """Demo Amazon Q conversation flows"""
    print("\n🤖 Amazon Q Integration Demo")
    print("=" * 50)
    
    from amazon_q_integration import amazon_q_handler
    
    # Demo 1: Chat Start
    print("\n1️⃣ CHAT START DEMO")
    print("-" * 30)
    
    event = {
        "sessionAttributes": {
            "external_user_id": "demo_user_123",
            "name": "Ahmed",
            "gender": "male",
            "language": "en"
        },
        "inputTranscript": "",
        "currentIntent": {"name": "StartChat"}
    }
    
    result = amazon_q_handler(event, None)
    print("🤖 Bot Response:")
    print(result["message"])
    print(f"\n📋 Options: {[opt['text'] for opt in result.get('options', [])]}")
    
    # Demo 2: New Issue Flow
    print("\n2️⃣ NEW ISSUE DEMO")
    print("-" * 30)
    
    session_attrs = result["session_attributes"]
    
    event = {
        "sessionAttributes": session_attrs,
        "inputTranscript": "new_issue",
        "currentIntent": {"name": "NewIssue"}
    }
    
    result = amazon_q_handler(event, None)
    print("🤖 Bot Response:")
    print(result["message"])
    print(f"\n📋 Categories: {[opt['text'] for opt in result.get('options', [])]}")
    
    # Demo 3: Live Agent Request
    print("\n3️⃣ LIVE AGENT DEMO")
    print("-" * 30)
    
    event = {
        "sessionAttributes": session_attrs,
        "inputTranscript": "category_agent",
        "currentIntent": {"name": "LiveAgent"}
    }
    
    result = amazon_q_handler(event, None)
    print("🤖 Bot Response:")
    print(result["message"])
    
    print("\n✅ Demo completed successfully!")

def show_api_docs():
    """Open API documentation"""
    print("\n📖 Opening API documentation...")
    
    try:
        webbrowser.open("http://localhost:8001/docs")
        print("✅ API docs opened in browser")
    except Exception as e:
        print(f"❌ Could not open browser: {e}")
        print("📖 Manual URL: http://localhost:8001/docs")

def show_menu():
    """Show interactive menu"""
    print("\n🎯 Amazon Q Integration - Quick Start Menu")
    print("=" * 50)
    print("1. 🧪 Run Integration Tests")
    print("2. 🤖 Demo Conversation Flows") 
    print("3. 📖 Open API Documentation")
    print("4. 📊 Check System Status")
    print("5. 🔄 Restart Backend Server")
    print("6. ❌ Exit")
    print("-" * 50)
    
    choice = input("Select option (1-6): ").strip()
    return choice

def check_system_status():
    """Check system status"""
    print("\n📊 System Status Check")
    print("-" * 30)
    
    try:
        # Check backend health
        response = requests.get("http://localhost:8001/health", timeout=5)
        if response.status_code == 200:
            health = response.json()
            print("✅ Backend Server: HEALTHY")
            print(f"   Active Sessions: {health.get('active_sessions', 0)}")
            print(f"   Waiting Queue: {health.get('waiting_queue', 0)}")
        else:
            print("❌ Backend Server: UNHEALTHY")
            
        # Check agent queue
        response = requests.get("http://localhost:8001/agent/queue", timeout=5)
        if response.status_code == 200:
            queue = response.json()
            print("✅ Agent Queue: OPERATIONAL")
            print(f"   Available Operators: {sum(1 for status in queue['operator_status'].values() if status == 'FREE')}")
            print(f"   Queue Length: {queue['queue_length']}")
        else:
            print("❌ Agent Queue: ERROR")
            
    except requests.exceptions.ConnectionError:
        print("❌ Backend Server: NOT RUNNING")
        print("   Use option 5 to restart server")
    except Exception as e:
        print(f"❌ System Check Failed: {e}")

def main():
    """Main function"""
    print("🚀 Amazon Q Integration - Quick Start")
    print("=" * 60)
    
    # Install requirements
    if not install_requirements():
        print("❌ Failed to install requirements. Exiting.")
        return
    
    # Start backend server
    server_process = start_backend_server()
    if not server_process:
        print("❌ Failed to start backend server. Exiting.")
        return
    
    try:
        while True:
            choice = show_menu()
            
            if choice == "1":
                test_integration()
                
            elif choice == "2":
                demo_conversation()
                
            elif choice == "3":
                show_api_docs()
                
            elif choice == "4":
                check_system_status()
                
            elif choice == "5":
                print("🔄 Restarting backend server...")
                server_process.terminate()
                time.sleep(2)
                server_process = start_backend_server()
                
            elif choice == "6":
                print("👋 Goodbye!")
                break
                
            else:
                print("❌ Invalid choice. Please select 1-6.")
            
            input("\nPress Enter to continue...")
    
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    
    finally:
        # Cleanup
        if server_process:
            print("🛑 Stopping backend server...")
            server_process.terminate()

if __name__ == "__main__":
    main()