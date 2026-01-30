"""
FAQ Cache System - Instant responses for common questions
Reduces latency by caching frequent queries
"""

import json
from typing import Optional, Dict
from difflib import SequenceMatcher

class FAQCache:
    def __init__(self, cache_file: str = "faq_cache.json"):
        self.cache_file = cache_file
        self.cache = self._load_cache()
        self.similarity_threshold = 0.85
        
    def _load_cache(self) -> Dict[str, str]:
        """Load FAQ cache from file"""
        try:
            with open(self.cache_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return self._get_default_cache()
    
    def _get_default_cache(self) -> Dict[str, str]:
        """Default FAQ responses for common banking queries"""
        return {
            "how do i send money": "To send money: 1) Tap 'Send' on home screen 2) Enter recipient's mobile number 3) Enter amount in SAR 4) Add optional message 5) Confirm with PIN. Limits: 10,000 SAR per transaction, 20,000 SAR daily. FREE service.",
            
            "how to receive money": "To receive money: Share your registered mobile number with the sender. Money arrives instantly in your wallet. No action needed from your side. FREE service.",
            
            "what is my balance": "To check balance: Open ePurse app, your balance is displayed on the home screen. Or tap 'Balance' in menu for detailed view including pending transactions.",
            
            "how to pay bills": "To pay bills: 1) Tap 'Bills' on home screen 2) Select bill type (Electricity/Water/Telecom) 3) Enter account number 4) Confirm amount 5) Pay with PIN. Instant payment confirmation.",
            
            "how to reset pin": "To reset PIN: 1) Tap 'Forgot PIN' on login screen 2) Verify with OTP sent to registered mobile 3) Enter new 4-digit PIN 4) Confirm new PIN. Keep PIN secure and don't share.",
            
            "what is kyc": "KYC (Know Your Customer) is identity verification required by Saudi banking regulations. Upload: National ID/Iqama, selfie photo. Verification takes 24-48 hours. Required for full wallet features.",
            
            "transaction limits": "Daily limits: Send 20,000 SAR, Receive unlimited, Bills 10,000 SAR per bill. Transaction limits: Send 10,000 SAR per transaction. Limits increase with KYC verification.",
            
            "transaction fees": "ePurse fees: Send money FREE, Receive money FREE, Bill payments FREE, Cash out to bank 2 SAR per transaction, International transfer 15 SAR + 2% of amount.",
            
            "how to register": "To register: 1) Download ePurse app 2) Enter mobile number 3) Verify OTP 4) Create 4-digit PIN 5) Add personal details 6) Complete KYC (optional). Registration takes 5 minutes.",
            
            "customer support": "Contact ePurse support: In-app chat available 8AM-10PM.",
            
            "is it safe": "ePurse security: Bank-grade encryption, PIN protection, Biometric login, Transaction alerts, Saudi Central Bank regulated. Your money is safe and insured.",
            
            "supported banks": "Supported banks for cash out: All Saudi banks including Al Rajhi, SNB, Riyad Bank, SABB, BSF, Alinma, ANB, and more. Instant transfer to any Saudi bank account.",
            
            "mobile recharge": "To recharge mobile: 1) Tap 'Recharge' 2) Select operator (STC/Mobily/Zain/Virgin) 3) Enter mobile number 4) Select amount 5) Confirm with PIN. Instant recharge.",
            
            "add nominee": "To add nominee: 1) Go to Profile > Nominee 2) Enter nominee details (Name, ID, Relation) 3) Upload documents 4) Submit for verification. Nominee can claim wallet in case of emergency.",
            
            "transaction failed": "If transaction failed: 1) Check your balance 2) Verify recipient details 3) Check internet connection 4) Money auto-refunded within 24 hours if deducted 5) Contact support with transaction ID if issue persists."
        }
    
    def get_cached_response(self, query: str) -> Optional[str]:
        """Get cached response if query matches FAQ"""
        query_lower = query.lower().strip()
        
        # Exact match
        if query_lower in self.cache:
            return self.cache[query_lower]
        
        # Fuzzy match
        for cached_query, response in self.cache.items():
            similarity = SequenceMatcher(None, query_lower, cached_query).ratio()
            if similarity >= self.similarity_threshold:
                return response
        
        return None
    
    def add_to_cache(self, query: str, response: str):
        """Add new FAQ to cache"""
        self.cache[query.lower().strip()] = response
        self._save_cache()
    
    def _save_cache(self):
        """Save cache to file"""
        try:
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.cache, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[FAQ Cache] Error saving: {e}")
    
    def is_common_query(self, query: str) -> bool:
        """Check if query is a common FAQ"""
        return self.get_cached_response(query) is not None


# Test
if __name__ == "__main__":
    cache = FAQCache()
    
    test_queries = [
        "how do i send money",
        "how to send money?",
        "send money",
        "what is kyc",
        "transaction limits",
        "is it secure?"
    ]
    
    print("Testing FAQ Cache:\n")
    for q in test_queries:
        response = cache.get_cached_response(q)
        if response:
            print(f"✅ {q}")
            print(f"   → {response[:80]}...\n")
        else:
            print(f"❌ {q} - No cache\n")
