"""
Customer Type Selection Handler for ePurse Chatbot
Handles Individual vs Corporate account type selection
"""

from enum import Enum
from typing import Dict, Tuple

class CustomerType(Enum):
    INDIVIDUAL = "individual"
    CORPORATE = "corporate"
    NONE = "none"

class CustomerTypeHandler:
    def __init__(self, chatbot=None):
        self.user_sessions = {}
        self.chatbot = chatbot
    
    def get_customer_type_prompt(self) -> str:
        """Get the customer type selection prompt from chatbot KB"""
        return self.chatbot.get_customer_type_info() if hasattr(self, 'chatbot') else self._get_default_prompt()
    
    def _get_default_prompt(self) -> str:
        """Fallback prompt if KB not available"""
        prompt = """ACCOUNT TYPE SELECTION

Please select your account type:

1. INDIVIDUAL
   - For personal use
   - Single user managing own wallet
   - Personal transactions only

2. CORPORATE
   - For company or organization
   - Business-related transactions
   - Multiple users/departments

Reply with:
- Type '1' or 'Individual' for personal account
- Type '2' or 'Corporate' for business account"""
        return prompt
    
    def detect_customer_type(self, message: str) -> CustomerType:
        """Detect customer type from user response"""
        message_lower = message.lower().strip()
        
        # Individual indicators
        individual_keywords = ['1', 'individual', 'personal', 'myself', 'own', 'single']
        if any(keyword in message_lower for keyword in individual_keywords):
            return CustomerType.INDIVIDUAL
        
        # Corporate indicators
        corporate_keywords = ['2', 'corporate', 'company', 'business', 'organization', 'organisation']
        if any(keyword in message_lower for keyword in corporate_keywords):
            return CustomerType.CORPORATE
        
        return CustomerType.NONE
    
    def get_confirmation_message(self, customer_type: CustomerType) -> str:
        """Get confirmation message from chatbot KB"""
        if hasattr(self, 'chatbot'):
            if customer_type == CustomerType.INDIVIDUAL:
                return self.chatbot.get_customer_type_confirmation('individual')
            elif customer_type == CustomerType.CORPORATE:
                return self.chatbot.get_customer_type_confirmation('corporate')
        
        return self._get_default_confirmation(customer_type)
    
    def _get_default_confirmation(self, customer_type: CustomerType) -> str:
        """Fallback confirmation if KB not available"""
        if customer_type == CustomerType.INDIVIDUAL:
            return """[OK] INDIVIDUAL ACCOUNT SELECTED

Your account will be set up for:
- Personal use
- Individual wallet management
- Personal transactions

Next steps:
1. Verify your mobile number
2. Set up your transaction PIN
3. Complete KYC verification
4. Start using your wallet!

Type 'continue' to proceed with registration."""
        
        elif customer_type == CustomerType.CORPORATE:
            return """[OK] CORPORATE ACCOUNT SELECTED

Your account will be set up for:
- Business/Company use
- Corporate transactions
- Multi-user access (optional)

Additional requirements:
- Company registration documents
- Commercial registration number
- Authorized signatory details

Next steps:
1. Verify company mobile number
2. Upload company documents
3. Set up corporate PIN
4. Complete business KYC

Type 'continue' to proceed with corporate registration."""
        
        return "[ERROR] Invalid selection. Please choose 1 for Individual or 2 for Corporate."
    
    def handle_customer_type_query(self, user_id: str, message: str) -> Tuple[str, bool]:
        """
        Handle customer type selection flow
        Returns: (response_message, is_complete)
        """
        # Initialize session if not exists
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = {
                'customer_type': CustomerType.NONE,
                'awaiting_confirmation': False
            }
        
        session = self.user_sessions[user_id]
        
        # If no type selected yet, show prompt
        if session['customer_type'] == CustomerType.NONE:
            detected_type = self.detect_customer_type(message)
            
            if detected_type != CustomerType.NONE:
                session['customer_type'] = detected_type
                session['awaiting_confirmation'] = True
                return self.get_confirmation_message(detected_type), False
            else:
                return self.get_customer_type_prompt(), False
        
        # If awaiting confirmation
        if session['awaiting_confirmation']:
            if 'continue' in message.lower() or 'proceed' in message.lower() or 'yes' in message.lower():
                customer_type = session['customer_type']
                # Reset session
                self.user_sessions[user_id] = {
                    'customer_type': CustomerType.NONE,
                    'awaiting_confirmation': False
                }
                return f"[OK] Registration process started for {customer_type.value.upper()} account!", True
            else:
                # Allow changing selection
                detected_type = self.detect_customer_type(message)
                if detected_type != CustomerType.NONE:
                    session['customer_type'] = detected_type
                    return self.get_confirmation_message(detected_type), False
                else:
                    return "Type 'continue' to proceed or select a different account type (1 or 2).", False
        
        return self.get_customer_type_prompt(), False
    
    def reset_session(self, user_id: str):
        """Reset user session"""
        if user_id in self.user_sessions:
            del self.user_sessions[user_id]
    
    def get_user_customer_type(self, user_id: str) -> CustomerType:
        """Get current customer type for user"""
        if user_id in self.user_sessions:
            return self.user_sessions[user_id]['customer_type']
        return CustomerType.NONE


# Test function
if __name__ == "__main__":
    print("=== Customer Type Handler Demo ===\n")
    
    handler = CustomerTypeHandler()
    user_id = "TEST_USER_001"
    
    # Simulate conversation flow
    test_flow = [
        "I want to open an account",
        "1",
        "continue"
    ]
    
    print("Simulating account opening flow:\n")
    
    for i, message in enumerate(test_flow, 1):
        print(f"User: {message}")
        response, is_complete = handler.handle_customer_type_query(user_id, message)
        print(f"Bot: {response}\n")
        print("-" * 70 + "\n")
        
        if is_complete:
            print("✅ Customer type selection completed!")
            break
    
    print("\n=== Testing Corporate Selection ===\n")
    
    handler.reset_session(user_id)
    
    corporate_flow = [
        "I need a business account",
        "2",
        "continue"
    ]
    
    for message in corporate_flow:
        print(f"User: {message}")
        response, is_complete = handler.handle_customer_type_query(user_id, message)
        print(f"Bot: {response}\n")
        print("-" * 70 + "\n")
        
        if is_complete:
            print("✅ Corporate account selection completed!")
            break
