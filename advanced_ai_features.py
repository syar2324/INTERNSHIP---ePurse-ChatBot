"""
Advanced AI Features for ePurse Bot
Tier 1-3 Features (All FREE)
"""

from typing import Dict, List, Optional, Tuple
import re
from datetime import datetime

class AdvancedAIFeatures:
    def __init__(self, llm_manager=None):
        self.llm = llm_manager
        self.conversation_summaries = {}
        self.user_patterns = {}
    
    # TIER 1 FEATURES
    
    def rewrite_query(self, query: str, context: str = "") -> str:
        """1. Smart Query Rewriting - improves RAG accuracy"""
        if not self.llm:
            return query
        
        prompt = f"""Rewrite this vague query into a precise question for a banking knowledge base.

User query: {query}
Context: {context}

Rewritten query (one clear sentence):"""
        
        try:
            messages = [{"role": "user", "content": prompt}]
            response = self.llm.ollama.chat(
                model=self.llm.model,
                messages=messages,
                options={"temperature": 0.1, "num_predict": 50}
            )
            rewritten = response['message']['content'].strip()
            return rewritten if len(rewritten) > 10 else query
        except:
            return query
    
    def resolve_followup_context(self, current_query: str, history: List[Dict]) -> str:
        """2. Context-Aware Follow-Up Understanding"""
        if not history or len(history) < 2:
            return current_query
        
        # Get last bot response
        last_bot = next((m['content'] for m in reversed(history) if m.get('role') == 'bot'), "")
        
        # Check if current query is a follow-up
        followup_indicators = ['what about', 'and', 'also', 'how about', 'what if', 'limit', 'fee', 'cost']
        
        if any(ind in current_query.lower() for ind in followup_indicators):
            # Extract topic from last response
            if 'send money' in last_bot.lower():
                return f"{current_query} for sending money"
            elif 'bill' in last_bot.lower():
                return f"{current_query} for bill payment"
        
        return current_query
    
    def calculate_confidence(self, rag_results: List[Dict]) -> float:
        """3. Answer Confidence Scoring"""
        if not rag_results:
            return 0.0
        
        top_score = rag_results[0]['score']
        
        # Multiple high-scoring results = high confidence
        high_scores = [r for r in rag_results if r['score'] > 0.7]
        
        if top_score > 0.85 and len(high_scores) >= 2:
            return 0.9
        elif top_score > 0.7:
            return 0.75
        elif top_score > 0.5:
            return 0.6
        else:
            return 0.4
    
    def generate_clarifying_questions(self, query: str, intent: str) -> Optional[List[str]]:
        """4. Intelligent Clarifying Questions"""
        ambiguous_queries = {
            'money': [
                "Send money to someone",
                "Receive money from someone",
                "Check wallet balance",
                "Add money to wallet"
            ],
            'problem': [
                "Transaction failed",
                "Money deducted but service not received",
                "Account access issue",
                "Other problem"
            ],
            'bill': [
                "Pay electricity bill",
                "Pay water bill",
                "Pay internet/phone bill",
                "Other bill payment"
            ],
            'bank': [
                "Link bank account",
                "Transfer to bank",
                "Transfer from bank",
                "Banking services info"
            ]
        }
        
        query_lower = query.lower()
        for keyword, options in ambiguous_queries.items():
            if keyword in query_lower and len(query.split()) < 4:
                return options
        
        return None
    
    def detect_intent_drift(self, current_query: str, active_flow: str) -> bool:
        """5. User Intent Drift Detection"""
        if not active_flow:
            return False
        
        flow_keywords = {
            'send_money': ['send', 'transfer', 'mobile', 'amount'],
            'voucher': ['voucher', 'gift', 'nominee'],
            'complaint': ['problem', 'issue', 'failed']
        }
        
        current_keywords = set(current_query.lower().split())
        flow_kw = set(flow_keywords.get(active_flow, []))
        
        # If no overlap, user drifted
        if not (current_keywords & flow_kw):
            return True
        
        return False
    
    # TIER 2 FEATURES
    
    def summarize_conversation(self, history: List[Dict], user_id: str) -> str:
        """6. Conversational Memory Summarization"""
        if len(history) < 10:
            return ""
        
        # Extract key points
        user_messages = [m['content'] for m in history if m.get('role') == 'user']
        
        topics = set()
        for msg in user_messages:
            if 'send' in msg.lower():
                topics.add('send_money')
            if 'bill' in msg.lower():
                topics.add('bills')
            if 'balance' in msg.lower():
                topics.add('balance')
            if 'problem' in msg.lower() or 'issue' in msg.lower():
                topics.add('complaint')
        
        summary = f"User discussed: {', '.join(topics)}"
        self.conversation_summaries[user_id] = summary
        return summary
    
    def adjust_tone_for_emotion(self, response: str, sentiment: Dict) -> str:
        """7. Emotional Intelligence - Tone Control"""
        emotion = sentiment.get('sentiment', 'neutral')
        
        if emotion == 'negative':
            # Add empathetic prefix
            if not any(word in response.lower() for word in ['sorry', 'apologize', 'understand']):
                response = "I understand this is frustrating. " + response
        
        elif emotion == 'positive':
            # Keep friendly
            pass
        
        return response
    
    def classify_complaint(self, complaint_text: str) -> Dict:
        """8. Smart Complaint Auto-Classification"""
        categories = {
            'refund': ['refund', 'money back', 'return'],
            'failed_transaction': ['failed', 'not working', 'didn\'t go through'],
            'fraud': ['fraud', 'unauthorized', 'hacked', 'stolen'],
            'delay': ['delay', 'pending', 'waiting', 'slow'],
            'account_access': ['login', 'password', 'locked', 'access']
        }
        
        text_lower = complaint_text.lower()
        
        for category, keywords in categories.items():
            if any(kw in text_lower for kw in keywords):
                priority = 'high' if category == 'fraud' else 'medium'
                return {
                    'category': category,
                    'priority': priority,
                    'keywords_matched': [kw for kw in keywords if kw in text_lower]
                }
        
        return {'category': 'general', 'priority': 'low', 'keywords_matched': []}
    
    def detect_fraud_signals(self, message: str) -> Dict:
        """9. Fraud & Risk Signal Detection (Advisory)"""
        fraud_keywords = [
            'unauthorized', 'didn\'t make', 'not me', 'hacked',
            'stolen', 'fraud', 'scam', 'suspicious'
        ]
        
        msg_lower = message.lower()
        signals = [kw for kw in fraud_keywords if kw in msg_lower]
        
        if signals:
            return {
                'risk_detected': True,
                'signals': signals,
                'advisory': "This looks like a possible unauthorized transaction. I recommend contacting support immediately via in-app chat."
            }
        
        return {'risk_detected': False, 'signals': [], 'advisory': ''}
    
    def switch_language_context(self, new_language: str, context: Dict) -> Dict:
        """10. Multilingual AI with Context Preservation"""
        # Preserve context structure when switching language
        context['language'] = new_language
        context['language_switched_at'] = datetime.now().isoformat()
        return context
    
    # TIER 3 FEATURES
    
    def generate_proactive_suggestions(self, user_id: str, history: List[Dict]) -> List[str]:
        """11. Proactive Suggestions Engine"""
        if user_id not in self.user_patterns:
            self.user_patterns[user_id] = {'actions': []}
        
        # Analyze patterns
        recent_actions = [m['content'] for m in history[-5:] if m.get('role') == 'user']
        
        suggestions = []
        
        # Pattern: Often checks balance after transfer
        if any('send' in a.lower() for a in recent_actions):
            suggestions.append("Check your balance")
        
        # Pattern: Asks about bills
        if any('bill' in a.lower() for a in recent_actions):
            suggestions.append("View bill payment history")
        
        return suggestions[:3]
    
    def simplify_response_eli5(self, response: str) -> str:
        """12. Explain-Like-I'm-Five Mode"""
        # Remove jargon
        jargon_map = {
            'transaction': 'money transfer',
            'verification': 'checking your identity',
            'authentication': 'proving who you are',
            'KYC': 'identity check',
            'IBAN': 'bank account number',
            'OTP': 'security code'
        }
        
        simplified = response
        for jargon, simple in jargon_map.items():
            simplified = re.sub(jargon, simple, simplified, flags=re.IGNORECASE)
        
        return simplified
    
    def generate_step_guidance(self, kb_steps: List[str]) -> str:
        """13. AI-Generated Step-By-Step Visual Guidance"""
        if not kb_steps:
            return ""
        
        guidance = "Here's how to do it:\n\n"
        for i, step in enumerate(kb_steps, 1):
            guidance += f"Step {i}: {step}\n"
        
        guidance += "\nFollow these steps in order."
        return guidance
    
    def detect_knowledge_gaps(self, query: str, confidence: float) -> Optional[str]:
        """14. Auto Knowledge-Gap Detection"""
        if confidence < 0.4:
            return f"Low confidence query detected: {query[:50]}... - Consider adding to KB"
        return None
    
    def get_conversation_analytics(self, all_conversations: List[Dict]) -> Dict:
        """15. Conversation Analytics"""
        if not all_conversations:
            return {}
        
        user_messages = [m for m in all_conversations if m.get('role') == 'user']
        
        # Topic frequency
        topics = {}
        for msg in user_messages:
            content = msg['content'].lower()
            if 'send' in content:
                topics['send_money'] = topics.get('send_money', 0) + 1
            if 'bill' in content:
                topics['bills'] = topics.get('bills', 0) + 1
            if 'balance' in content:
                topics['balance'] = topics.get('balance', 0) + 1
            if 'problem' in content or 'issue' in content:
                topics['complaints'] = topics.get('complaints', 0) + 1
        
        return {
            'total_conversations': len(user_messages),
            'top_topics': sorted(topics.items(), key=lambda x: x[1], reverse=True)[:5],
            'avg_messages_per_session': len(all_conversations) / max(len(set(m.get('timestamp', '')[:10] for m in all_conversations)), 1)
        }


# Quick test
if __name__ == "__main__":
    ai = AdvancedAIFeatures()
    
    # Test clarifying questions
    questions = ai.generate_clarifying_questions("money", "transaction")
    print("Clarifying questions:", questions)
    
    # Test complaint classification
    complaint = ai.classify_complaint("My transaction failed and money was deducted")
    print("Complaint classification:", complaint)
    
    # Test fraud detection
    fraud = ai.detect_fraud_signals("Someone hacked my account")
    print("Fraud detection:", fraud)
    
    print("\nAll advanced AI features ready!")
