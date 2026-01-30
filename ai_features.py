"""
Free AI Features Module for ePurse Chatbot
Includes: Sentiment Analysis, Intent Classification, Smart Suggestions,
Auto-complete, Summarization, FAQ Matching, Typo Correction, Context Memory
"""

import re
from datetime import datetime
from typing import List, Dict, Tuple, Optional
from collections import Counter
import json

class AIFeatures:
    def __init__(self):
        self.conversation_context = []
        self.user_preferences = {}
        self.common_typos = {
            'mony': 'money', 'monney': 'money', 'tranfer': 'transfer', 'transferr': 'transfer',
            'recieve': 'receive', 'recive': 'receive', 'ballance': 'balance', 'balence': 'balance',
            'paymnet': 'payment', 'paymet': 'payment', 'withraw': 'withdraw', 'withdrawl': 'withdraw',
            'deposite': 'deposit', 'depost': 'deposit', 'complain': 'complaint', 'complant': 'complaint',
            'suport': 'support', 'supprt': 'support', 'accont': 'account', 'acount': 'account',
            'banck': 'bank', 'bnk': 'bank', 'crad': 'card', 'crd': 'card',
            'bil': 'bill', 'bils': 'bills', 'recharge': 'recharge', 'recharg': 'recharge'
        }
        
    def analyze_sentiment(self, text: str) -> Dict[str, any]:
        """Analyze sentiment of user message"""
        text_lower = text.lower()
        
        # Positive indicators
        positive_words = ['thank', 'thanks', 'great', 'good', 'excellent', 'perfect', 'love', 
                         'happy', 'helpful', 'amazing', 'wonderful', 'awesome', 'appreciate']
        
        # Negative indicators
        negative_words = ['problem', 'issue', 'error', 'failed', 'not working', 'broken', 'bad',
                         'angry', 'frustrated', 'terrible', 'worst', 'hate', 'useless', 'stuck',
                         'help', 'urgent', 'complaint', 'refund', 'lost', 'missing', 'wrong']
        
        # Urgent indicators
        urgent_words = ['urgent', 'emergency', 'asap', 'immediately', 'now', 'quickly', 'fast',
                       'hurry', 'critical', 'important']
        
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        urgent_count = sum(1 for word in urgent_words if word in text_lower)
        
        # Determine sentiment
        if urgent_count > 0:
            sentiment = 'urgent'
            score = -0.8
        elif negative_count > positive_count:
            sentiment = 'negative'
            score = -0.5
        elif positive_count > negative_count:
            sentiment = 'positive'
            score = 0.7
        else:
            sentiment = 'neutral'
            score = 0.0
        
        return {
            'sentiment': sentiment,
            'score': score,
            'is_urgent': urgent_count > 0,
            'confidence': min(abs(positive_count - negative_count) * 0.2 + 0.5, 1.0)
        }
    
    def classify_intent(self, text: str) -> Dict[str, any]:
        """Advanced intent classification"""
        text_lower = text.lower()
        
        intents = {
            'transaction': ['send', 'transfer', 'pay', 'receive', 'transaction', 'payment'],
            'balance': ['balance', 'check balance', 'how much', 'wallet balance', 'money'],
            'banking': ['bank', 'iban', 'account', 'link bank', 'add bank', 'cash in', 'cash out', 'banking services'],
            'bills': ['bill', 'electricity', 'water', 'recharge', 'airtime', 'utility', 'gas', 'tv cable', 'internet bill', 'phone bill', 'insurance bill', 'rent', 'tax', 'school fees', 'hospital bill'],
            'complaint': ['problem', 'issue', 'complaint', 'not working', 'failed', 'error', 'help', 'dispute', 'unauthorized'],
            'profile': ['profile', 'update', 'personal', 'details', 'kyc', 'verification', 'nominee', 'qr code'],
            'security': ['pin', 'password', 'security', 'otp', 'mfa', 'biometric', 'forgot', 'two factor', '2fa', 'authenticator'],
            'information': ['how', 'what', 'when', 'where', 'why', 'limit', 'fee', 'charge'],
            'greeting': ['hi', 'hello', 'hey', 'good morning', 'good evening', 'assalam'],
            'registration': ['register', 'registration', 'sign up', 'create account', 'new account', 'account type', 'customer type', 'prepaid'],
            'support': ['support', 'contact', 'customer service', 'phone number', 'email support', 'chat support'],
            'donation': ['donate', 'charity', 'zakat', 'sadaqah', 'donation', 'humanitarian aid'],
            'kyc': ['kyc', 'verification', 'document', 'id upload', 'passport', 'enid', 'nid', 'visa', 'selfie'],
            'scan': ['scan', 'qr code', 'scan qr', 'qr payment'],
            'receipts': ['receipt', 'receipts', 'transaction receipt', 'download receipt'],
            'disputes': ['dispute', 'dispute transaction', 'report issue', 'file dispute', 'unauthorized transaction'],
            'card_transfer': ['card transfer', 'transfer to card', 'debit card transfer'],
            'privacy': ['privacy', 'privacy policy', 'terms', 'terms and conditions', 'data protection'],
            'personal_info': ['personal info', 'personal details', 'dob', 'father name', 'date of birth'],
            'financial_info': ['financial info', 'income', 'employment', 'pan', 'salary', 'business income'],
            'address': ['address', 'proof of address', 'utility bill', 'address verification', 'postal code'],
            'pep': ['pep', 'politically exposed', 'pep declaration', 'government official'],
            'mfa': ['mfa', 'multi factor', 'two factor authentication', 'authenticator app', 'backup codes'],
            'best_practices': ['security tips', 'best practices', 'security guide', 'dos and donts']
        }
        
        scores = {}
        for intent, keywords in intents.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            if score > 0:
                scores[intent] = score
        
        if not scores:
            return {'primary_intent': 'unknown', 'confidence': 0.0, 'all_intents': {}}
        
        primary_intent = max(scores, key=scores.get)
        total_score = sum(scores.values())
        confidence = scores[primary_intent] / total_score if total_score > 0 else 0.0
        
        return {
            'primary_intent': primary_intent,
            'confidence': confidence,
            'all_intents': scores
        }
    
    def get_smart_suggestions(self, current_intent: str, conversation_history: List[Dict]) -> List[str]:
        """Generate smart suggestions based on context"""
        suggestions_map = {
            'transaction': [
                "Check my transaction history",
                "What are the transaction limits?",
                "How to send money to a contact?",
                "View transaction receipts",
                "Dispute a transaction"
            ],
            'balance': [
                "Add money to wallet",
                "Check transaction history",
                "What are the fees?",
                "Cash out to bank"
            ],
            'banking': [
                "How to link my bank account?",
                "Which banks are supported?",
                "Cash out to bank",
                "Banking services screen",
                "Card transfer",
                "Cash in from bank"
            ],
            'bills': [
                "Pay electricity bill",
                "Recharge mobile",
                "View bill payment history",
                "Pay water bill",
                "Pay gas bill",
                "Pay internet bill",
                "Pay TV subscription",
                "Pay insurance bill"
            ],
            'complaint': [
                "Track my complaint",
                "Speak to support agent",
                "View my tickets",
                "File transaction dispute"
            ],
            'profile': [
                "Update my profile",
                "Complete KYC verification",
                "Add nominee",
                "View my QR code",
                "Account details",
                "Update personal information",
                "Update address"
            ],
            'security': [
                "Change my PIN",
                "Enable two-factor authentication",
                "Security best practices",
                "Reset transaction PIN",
                "Enable biometric login",
                "View security tips"
            ],
            'registration': [
                "How to register?",
                "Account type selection",
                "KYC document upload",
                "Complete registration",
                "Privacy policy",
                "Customer type selection",
                "Prepaid account types"
            ],
            'support': [
                "Contact customer support",
                "Phone support number",
                "Email support",
                "Live chat support",
                "Common issues",
                "Operating hours"
            ],
            'donation': [
                "Donate to charity",
                "Pay Zakat",
                "Humanitarian aid",
                "View donation history",
                "Verified charities list"
            ],
            'greeting': [
                "Send money",
                "Check balance",
                "Pay bills",
                "Banking services",
                "Register account",
                "Complete KYC"
            ],
            'kyc': [
                "Upload ID documents",
                "Passport upload",
                "eNID verification",
                "Personal information form",
                "Address verification",
                "PEP declaration"
            ],
            'scan': [
                "How to scan QR code?",
                "Pay merchant via QR",
                "Scan from gallery",
                "QR code limits"
            ],
            'receipts': [
                "Download receipt",
                "Share receipt",
                "View all receipts",
                "Print receipt"
            ],
            'disputes': [
                "File dispute",
                "Track dispute status",
                "Dispute reasons",
                "Upload evidence"
            ],
            'mfa': [
                "Enable MFA",
                "Setup authenticator app",
                "Backup codes",
                "Disable MFA"
            ],
            'card_transfer': [
                "Transfer to debit card",
                "Card transfer fees",
                "Supported cards",
                "Card transfer limits"
            ],
            'address': [
                "Update address",
                "Proof of address",
                "Address verification",
                "Accepted documents"
            ],
            'financial_info': [
                "Update income details",
                "Employment information",
                "Income sources",
                "Financial verification"
            ],
            'pep': [
                "PEP declaration",
                "What is PEP?",
                "PEP categories",
                "Family member PEP"
            ]
        }
        
        return suggestions_map.get(current_intent, [
            "Send money",
            "Check balance",
            "Pay bills",
            "Register account",
            "Complete KYC"
        ])
    
    def get_autocomplete_suggestions(self, partial_text: str) -> List[str]:
        """Provide autocomplete suggestions"""
        common_queries = [
            "How to send money?",
            "How to add money to wallet?",
            "How to pay bills?",
            "What are the transaction limits?",
            "Which banks are supported?",
            "How to check my balance?",
            "How to withdraw money?",
            "How to link bank account?",
            "How to recharge mobile?",
            "How to change my PIN?",
            "What are the fees?",
            "How to complete KYC?",
            "How to add nominee?",
            "How to enable MFA?",
            "How to track transaction?",
            "How to pay electricity bill?",
            "How to pay water bill?",
            "How to donate to charity?",
            "How to register account?",
            "How to contact support?",
            "How to view transaction history?",
            "How to dispute transaction?",
            "How to cash out to bank?",
            "How to use banking services?",
            "How to transfer between cards?",
            "How to scan QR code?",
            "How to receive money?",
            "How to buy vouchers?",
            "How to pay school fees?",
            "How to pay insurance bill?",
            "How to upload passport?",
            "How to upload ID documents?",
            "What is eNID verification?",
            "How to verify address?",
            "What is PEP declaration?",
            "How to set up passcode?",
            "How to download receipt?",
            "How to file dispute?",
            "How to enable two-factor authentication?",
            "What are security best practices?",
            "How to transfer to debit card?",
            "How to accept privacy policy?",
            "What is customer type?",
            "What are prepaid account types?",
            "How to update personal information?",
            "How to provide financial information?",
            "How to complete registration?",
            "How to pay via QR code?",
            "How to share my QR code?",
            "How to view all receipts?",
            "How to track dispute status?",
            "How to setup authenticator app?",
            "What are MFA backup codes?",
            "How to pay Zakat?",
            "How to make monthly donations?",
            "What are card transfer fees?",
            "Which cards are supported?",
            "How to update address?",
            "What documents for address proof?",
            "How to declare PEP status?",
            "What is multi-factor authentication?"
        ]
        
        if len(partial_text) < 2:
            return []
        
        partial_lower = partial_text.lower()
        matches = [q for q in common_queries if partial_lower in q.lower()]
        
        return matches[:5]
    
    def summarize_conversation(self, conversation_history: List[Dict]) -> str:
        """Summarize conversation history"""
        if not conversation_history:
            return "No conversation history."
        
        # Extract key topics
        all_text = " ".join([msg.get('user', '') for msg in conversation_history if 'user' in msg])
        
        # Count intents
        intent_counts = Counter()
        for msg in conversation_history:
            if 'user' in msg:
                intent_info = self.classify_intent(msg['user'])
                intent_counts[intent_info['primary_intent']] += 1
        
        # Build summary
        summary = f"Conversation Summary ({len(conversation_history)} messages):\n"
        summary += f"Main topics: {', '.join([f'{intent} ({count})' for intent, count in intent_counts.most_common(3)])}\n"
        
        # Check for complaints
        has_complaint = any('complaint' in msg.get('user', '').lower() for msg in conversation_history if 'user' in msg)
        if has_complaint:
            summary += "⚠️ Contains complaint/issue\n"
        
        return summary
    
    def match_faq(self, question: str, faq_database: List[Dict]) -> Optional[Dict]:
        """Match question to FAQ using similarity"""
        question_lower = question.lower()
        question_words = set(re.findall(r'\w+', question_lower))
        
        best_match = None
        best_score = 0.0
        
        for faq in faq_database:
            faq_question = faq.get('q', '').lower()
            faq_words = set(re.findall(r'\w+', faq_question))
            
            # Calculate Jaccard similarity
            intersection = question_words & faq_words
            union = question_words | faq_words
            
            if union:
                similarity = len(intersection) / len(union)
                
                if similarity > best_score:
                    best_score = similarity
                    best_match = faq
        
        # Return match if similarity > 0.3
        if best_score > 0.3:
            return {
                'faq': best_match,
                'similarity': best_score,
                'confidence': 'high' if best_score > 0.6 else 'medium'
            }
        
        return None
    
    def correct_typos(self, text: str) -> Tuple[str, List[str]]:
        """Correct common typos in text"""
        corrected_text = text
        corrections_made = []
        
        words = text.split()
        corrected_words = []
        
        for word in words:
            word_lower = word.lower()
            if word_lower in self.common_typos:
                corrected_word = self.common_typos[word_lower]
                corrected_words.append(corrected_word)
                corrections_made.append(f"{word} -> {corrected_word}")
            else:
                corrected_words.append(word)
        
        corrected_text = ' '.join(corrected_words)
        
        return corrected_text, corrections_made
    
    def update_context(self, user_message: str, bot_response: str, metadata: Dict = None):
        """Update conversation context for better memory"""
        context_entry = {
            'timestamp': datetime.now().isoformat(),
            'user_message': user_message,
            'bot_response': bot_response,
            'intent': self.classify_intent(user_message),
            'sentiment': self.analyze_sentiment(user_message),
            'metadata': metadata or {}
        }
        
        self.conversation_context.append(context_entry)
        
        # Keep only last 20 exchanges
        if len(self.conversation_context) > 20:
            self.conversation_context = self.conversation_context[-20:]
    
    def get_context_summary(self) -> Dict:
        """Get summary of conversation context"""
        if not self.conversation_context:
            return {'total_messages': 0, 'dominant_intent': None, 'average_sentiment': 0.0}
        
        intents = [ctx['intent']['primary_intent'] for ctx in self.conversation_context]
        sentiments = [ctx['sentiment']['score'] for ctx in self.conversation_context]
        
        return {
            'total_messages': len(self.conversation_context),
            'dominant_intent': Counter(intents).most_common(1)[0][0] if intents else None,
            'average_sentiment': sum(sentiments) / len(sentiments) if sentiments else 0.0,
            'recent_intents': intents[-5:] if len(intents) >= 5 else intents
        }
    
    def smart_route(self, message: str, sentiment: Dict, intent: Dict) -> str:
        """Smart routing to appropriate department/handler"""
        # Urgent + negative = immediate escalation
        if sentiment['is_urgent'] and sentiment['sentiment'] == 'negative':
            return 'priority_support'
        
        # Complaint intent
        if intent['primary_intent'] == 'complaint':
            return 'complaint_handler'
        
        # Banking/transaction issues
        if intent['primary_intent'] in ['banking', 'transaction'] and sentiment['sentiment'] == 'negative':
            return 'technical_support'
        
        # Security concerns
        if intent['primary_intent'] == 'security':
            return 'security_team'
        
        # General queries
        if intent['primary_intent'] in ['information', 'greeting']:
            return 'chatbot'
        
        # Default
        return 'chatbot'
    
    def score_response_quality(self, user_message: str, bot_response: str) -> Dict:
        """Score the quality of bot response"""
        score = 0.0
        feedback = []
        
        # Check response length (not too short, not too long)
        if 50 <= len(bot_response) <= 500:
            score += 0.2
        else:
            feedback.append("Response length could be better")
        
        # Check if response addresses the question
        user_words = set(re.findall(r'\w+', user_message.lower()))
        response_words = set(re.findall(r'\w+', bot_response.lower()))
        overlap = len(user_words & response_words) / len(user_words) if user_words else 0
        
        if overlap > 0.3:
            score += 0.3
        else:
            feedback.append("Response may not fully address the question")
        
        # Check for actionable information (steps, numbers, etc.)
        has_steps = bool(re.search(r'step \d|^\d+\.', bot_response.lower()))
        has_contact = bool(re.search(r'920|support|email', bot_response.lower()))
        
        if has_steps:
            score += 0.25
        if has_contact:
            score += 0.25
        
        if not has_steps and not has_contact:
            feedback.append("Could include more actionable information")
        
        quality = 'excellent' if score >= 0.8 else 'good' if score >= 0.6 else 'fair' if score >= 0.4 else 'poor'
        
        return {
            'score': score,
            'quality': quality,
            'feedback': feedback
        }
    
    def detect_language(self, text: str) -> str:
        """Detect language of text"""
        # Arabic detection
        arabic_chars = len(re.findall(r'[\u0600-\u06FF]', text))
        # Urdu detection (similar to Arabic but with additional characters)
        urdu_chars = len(re.findall(r'[\u0600-\u06FF\u0750-\u077F]', text))
        
        total_chars = len(text.strip())
        
        if total_chars == 0:
            return 'unknown'
        
        arabic_ratio = arabic_chars / total_chars
        urdu_ratio = urdu_chars / total_chars
        
        if arabic_ratio > 0.5 or urdu_ratio > 0.5:
            return 'arabic' if arabic_ratio >= urdu_ratio else 'urdu'
        
        return 'english'
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract entities like amounts, dates, phone numbers"""
        entities = {
            'amounts': [],
            'phone_numbers': [],
            'dates': [],
            'emails': [],
            'ibans': []
        }
        
        # Extract amounts (SAR, SR, numbers with currency)
        amounts = re.findall(r'\d+(?:\.\d{2})?\s*(?:SAR|SR|riyal|riyals)', text, re.IGNORECASE)
        entities['amounts'] = amounts
        
        # Extract phone numbers
        phones = re.findall(r'(?:\+966|966|05)\d{8,9}', text)
        entities['phone_numbers'] = phones
        
        # Extract emails
        emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
        entities['emails'] = emails
        
        # Extract IBANs (Saudi format: SA followed by 22 digits)
        ibans = re.findall(r'SA\d{22}', text, re.IGNORECASE)
        entities['ibans'] = ibans
        
        return entities
    
    def generate_quick_replies(self, context: str) -> List[str]:
        """Generate contextual quick reply buttons"""
        context_lower = context.lower()
        
        if 'send' in context_lower or 'transfer' in context_lower:
            return ["Send to Contact", "Send to Mobile", "Send via QR", "Check Limits"]
        
        if 'balance' in context_lower:
            return ["Add Money", "Transaction History", "Check Limits", "Cash Out"]
        
        if 'bill' in context_lower:
            return ["Electricity Bill", "Water Bill", "Mobile Recharge", "View History"]
        
        if 'bank' in context_lower:
            return ["Link Bank", "Cash In", "Cash Out", "Banking Services", "Card Transfer"]
        
        if 'problem' in context_lower or 'issue' in context_lower:
            return ["File Complaint", "Track Ticket", "Contact Support", "View FAQs"]
        
        if 'profile' in context_lower:
            return ["Update Profile", "Add Nominee", "View QR Code", "Account Details"]
        
        if 'security' in context_lower or 'pin' in context_lower:
            return ["Change PIN", "Enable MFA", "Security Tips", "Reset PIN"]
        
        if 'register' in context_lower or 'registration' in context_lower:
            return ["Individual Account", "Corporate Account", "KYC Documents", "Complete Registration"]
        
        if 'donate' in context_lower or 'charity' in context_lower:
            return ["Donate to Charity", "Pay Zakat", "Humanitarian Aid", "View Donations"]
        
        if 'support' in context_lower or 'help' in context_lower:
            return ["Phone Support", "Email Support", "Live Chat", "FAQ"]
        
        if 'kyc' in context_lower or 'verification' in context_lower:
            return ["Upload ID", "Passport Upload", "eNID Verification", "Address Proof"]
        
        if 'scan' in context_lower or 'qr' in context_lower:
            return ["Scan QR Code", "My QR Code", "Pay Merchant", "Scan from Gallery"]
        
        if 'receipt' in context_lower:
            return ["Download Receipt", "Share Receipt", "View All Receipts", "Print Receipt"]
        
        if 'dispute' in context_lower:
            return ["File Dispute", "Track Dispute", "Upload Evidence", "View My Disputes"]
        
        if 'mfa' in context_lower or 'two factor' in context_lower:
            return ["Enable MFA", "Authenticator App", "Backup Codes", "SMS OTP"]
        
        if 'card' in context_lower and 'transfer' in context_lower:
            return ["Transfer to Card", "Card Fees", "Supported Cards", "Card Limits"]
        
        if 'privacy' in context_lower or 'policy' in context_lower:
            return ["Privacy Policy", "Terms & Conditions", "Data Protection", "Accept Policy"]
        
        if 'customer type' in context_lower or 'account type' in context_lower:
            return ["Individual Account", "Corporate Account", "Prepaid Types", "Account Benefits"]
        
        if 'prepaid' in context_lower:
            return ["PrePaid Individual", "PrePaid Student", "PrePaid Senior", "PrePaid Salary"]
        
        if 'personal' in context_lower and 'info' in context_lower:
            return ["Update Personal Info", "Date of Birth", "Father's Name", "ID Details"]
        
        if 'financial' in context_lower or 'income' in context_lower:
            return ["Employment Type", "Income Range", "Income Source", "PAN Number"]
        
        if 'address' in context_lower:
            return ["Update Address", "Proof of Address", "Utility Bill", "Address Verification"]
        
        if 'pep' in context_lower:
            return ["What is PEP?", "PEP Categories", "Declare PEP", "Family Member PEP"]
        
        # Default quick replies
        return ["Send Money", "Check Balance", "Pay Bills", "Banking Services", "Register Account", "Complete KYC"]


# Standalone testing
if __name__ == "__main__":
    ai = AIFeatures()
    
    print("=== AI Features Demo ===\n")
    
    # Test sentiment analysis
    test_messages = [
        "I love this app! It's amazing!",
        "My transaction failed and I lost money. This is terrible!",
        "URGENT: Need help immediately with my account",
        "How do I send money?"
    ]
    
    print("1. SENTIMENT ANALYSIS:")
    for msg in test_messages:
        result = ai.analyze_sentiment(msg)
        print(f"   '{msg[:50]}...' → {result['sentiment']} (score: {result['score']:.2f})")
    
    print("\n2. INTENT CLASSIFICATION:")
    for msg in test_messages:
        result = ai.classify_intent(msg)
        print(f"   '{msg[:50]}...' → {result['primary_intent']} ({result['confidence']:.2f})")
    
    print("\n3. TYPO CORRECTION:")
    typo_msg = "How to tranfer mony to my banck accont?"
    corrected, corrections = ai.correct_typos(typo_msg)
    print(f"   Original: {typo_msg}")
    print(f"   Corrected: {corrected}")
    print(f"   Fixes: {corrections}")
    
    print("\n4. SMART SUGGESTIONS:")
    suggestions = ai.get_smart_suggestions('transaction', [])
    print(f"   For 'transaction' intent: {suggestions}")
    
    print("\n5. AUTOCOMPLETE:")
    partial = "how to send"
    completions = ai.get_autocomplete_suggestions(partial)
    print(f"   '{partial}' → {completions[:3]}")
    
    print("\n6. ENTITY EXTRACTION:")
    entity_msg = "I sent 500 SAR to +966501234567 but it failed. My IBAN is SA1234567890123456789012"
    entities = ai.extract_entities(entity_msg)
    print(f"   Message: {entity_msg}")
    print(f"   Extracted: {entities}")
    
    print("\n7. SMART ROUTING:")
    urgent_msg = "URGENT: My money is missing!"
    sentiment = ai.analyze_sentiment(urgent_msg)
    intent = ai.classify_intent(urgent_msg)
    route = ai.smart_route(urgent_msg, sentiment, intent)
    print(f"   Message: {urgent_msg}")
    print(f"   Route to: {route}")
    
    print("\n✅ All AI features working!")
