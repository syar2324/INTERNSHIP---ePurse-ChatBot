"""
Intent Classifier - Fast intent detection using lightweight rules
Separates intent detection from response generation for speed
"""

from typing import Dict, Optional
import re

class IntentClassifier:
    def __init__(self):
        self.intents = {
            'send_money': ['send', 'transfer', 'pay someone', 'give money'],
            'receive_money': ['receive', 'get money', 'incoming'],
            'check_balance': ['balance', 'wallet', 'how much'],
            'pay_bills': ['bill', 'electricity', 'water', 'telecom', 'stc', 'mobily'],
            'mobile_recharge': ['recharge', 'top up', 'mobile credit'],
            'reset_pin': ['reset pin', 'forgot pin', 'change pin', 'pin'],
            'kyc': ['kyc', 'verification', 'verify', 'identity'],
            'register': ['register', 'sign up', 'create account', 'new account'],
            'transaction_issue': ['failed', 'error', 'problem', 'issue', 'not working', 'stuck'],
            'limits': ['limit', 'maximum', 'how much can'],
            'fees': ['fee', 'charge', 'cost', 'price'],
            'security': ['safe', 'secure', 'security', 'protect'],
            'support': ['help', 'support', 'contact', 'call'],
            'nominee': ['nominee', 'beneficiary'],
            'banks': ['bank', 'cash out', 'withdraw'],
            'greeting': ['hi', 'hello', 'hey', 'good morning', 'good evening'],
            'thanks': ['thank', 'thanks', 'appreciate'],
            'complaint': ['complaint', 'raise ticket', 'file complaint']
        }
        
        self.priority_intents = ['transaction_issue', 'complaint', 'reset_pin']
    
    def classify(self, query: str) -> Dict[str, any]:
        """
        Fast intent classification
        Returns: {intent: str, confidence: float, is_urgent: bool}
        """
        query_lower = query.lower()
        
        # Check for urgent intents first
        for intent in self.priority_intents:
            if self._matches_intent(query_lower, intent):
                return {
                    'intent': intent,
                    'confidence': 0.95,
                    'is_urgent': True,
                    'requires_llm': True
                }
        
        # Check other intents
        for intent, keywords in self.intents.items():
            if self._matches_intent(query_lower, intent):
                confidence = self._calculate_confidence(query_lower, keywords)
                return {
                    'intent': intent,
                    'confidence': confidence,
                    'is_urgent': False,
                    'requires_llm': intent not in ['greeting', 'thanks']
                }
        
        # Unknown intent
        return {
            'intent': 'unknown',
            'confidence': 0.0,
            'is_urgent': False,
            'requires_llm': True
        }
    
    def _matches_intent(self, query: str, intent: str) -> bool:
        """Check if query matches intent keywords"""
        keywords = self.intents.get(intent, [])
        return any(keyword in query for keyword in keywords)
    
    def _calculate_confidence(self, query: str, keywords: list) -> float:
        """Calculate confidence score based on keyword matches"""
        matches = sum(1 for kw in keywords if kw in query)
        return min(0.9, 0.6 + (matches * 0.15))
    
    def requires_rag(self, intent: str) -> bool:
        """Check if intent requires RAG search"""
        no_rag_intents = ['greeting', 'thanks']
        return intent not in no_rag_intents
    
    def get_quick_response(self, intent: str) -> Optional[str]:
        """Get instant response for simple intents"""
        quick_responses = {
            'greeting': "Hello! I'm ePurse Assistant. How can I help you today?",
            'thanks': "You're welcome! Feel free to ask if you need anything else."
        }
        return quick_responses.get(intent)


# Test
if __name__ == "__main__":
    classifier = IntentClassifier()
    
    test_queries = [
        "How do I send money?",
        "My transaction failed",
        "What is KYC?",
        "Hi there",
        "Thanks for your help",
        "I want to raise a complaint",
        "Check my balance"
    ]
    
    print("Testing Intent Classifier:\n")
    for query in test_queries:
        result = classifier.classify(query)
        print(f"Query: {query}")
        print(f"  Intent: {result['intent']}")
        print(f"  Confidence: {result['confidence']:.2f}")
        print(f"  Urgent: {result['is_urgent']}")
        print(f"  Requires LLM: {result['requires_llm']}")
        
        quick = classifier.get_quick_response(result['intent'])
        if quick:
            print(f"  Quick Response: {quick}")
        print()
