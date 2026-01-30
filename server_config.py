# Server Configuration
# Update these IP addresses based on where you're running your servers

# Your server IP address
SERVER_IP = "192.168.1.26"

# API Endpoints
SUPPORT_BACKEND_URL = f"http://{SERVER_IP}:5050"
CUSTOMER_API_URL = f"http://{SERVER_IP}:8001"
AGENT_API_URL = f"http://{SERVER_IP}:8002"
STREAMLIT_APP_URL = f"http://{SERVER_IP}:8501"

# Access URLs for your team:
# Customer API: http://192.168.1.26:8001
# Agent API: http://192.168.1.26:8002
# Streamlit App: http://192.168.1.26:8501
# Support Backend: http://192.168.1.26:5050 (internal use only)