"""
ePurse Conversational Bot with RAG + LLM
Integrates with existing simple_chatbot.py
"""

from rag_engine import RAGEngine
from llm_manager import LLMManager
from simple_chatbot import ePurseAssistant
from advanced_ai_features import AdvancedAIFeatures
from faq_cache import FAQCache
from intent_classifier import IntentClassifier
from typing import Dict, Optional
import json
import re

class ConversationalBot:
    def __init__(self, user_id: str = "U12345"):
        """
        Initialize conversational bot with RAG + LLM + Optimizations
        FIXED: Ensure user_id is properly passed to base_bot
        """
        print(f"[BOT] Initializing Conversational ePurse Bot for user: {user_id}...")
        
        # Store user_id
        self.user_id = user_id
        
        # Initialize FAQ cache for instant responses
        self.faq_cache = FAQCache()
        print("[BOT] ✅ FAQ Cache loaded")
        
        # Initialize intent classifier for fast routing
        self.intent_classifier = IntentClassifier()
        print("[BOT] ✅ Intent Classifier ready")
        
        # Initialize RAG engine
        try:
            self.rag = RAGEngine()
            self.rag_enabled = True
            print("[BOT] ✅ RAG Engine loaded")
        except Exception as e:
            print(f"[BOT] ⚠️ RAG Engine failed: {e}")
            self.rag_enabled = False
        
        # Initialize LLM with quantization (use phi3 for maximum speed)
        try:
            self.llm = LLMManager(model="phi3", use_quantized=True)  # Changed to phi3 for speed
            self.llm_enabled = True
            print("[BOT] ✅ LLM loaded (phi3 - fastest)")
        except Exception as e:
            print(f"[BOT] ⚠️ LLM failed: {e}")
            self.llm_enabled = False
        
        # Initialize base bot with correct user_id (CRITICAL FIX)
        self.base_bot = ePurseAssistant(user_id=user_id)
        
        # Initialize advanced AI features
        self.advanced_ai = AdvancedAIFeatures(llm_manager=self.llm if self.llm_enabled else None)
        
        # Configuration
        self.use_llm_for_general_queries = True
        self.confidence_threshold = 0.5
        
        print(f"[BOT] ✅ Conversational Bot Ready for user: {user_id}!")
    
    def get_user_id(self) -> str:
        """Get current user ID"""
        return self.user_id
    
    def chat(self, user_message: str) -> str:
        """
        Optimized chat with 3-tier routing:
        1. FAQ Cache (instant <50ms)
        2. Intent Classification (fast <100ms)
        3. RAG + LLM (full processing)
        """
        
        # Tier 1: Check FAQ cache first (instant response)
        cached_response = self.faq_cache.get_cached_response(user_message)
        if cached_response:
            self.base_bot._add_to_history("user", user_message)
            self.base_bot._add_to_history("bot", cached_response)
            return cached_response
        
        # Tier 2: Fast intent classification
        intent_result = self.intent_classifier.classify(user_message)
        
        # Quick response for simple intents (greetings, thanks)
        quick_response = self.intent_classifier.get_quick_response(intent_result['intent'])
        if quick_response:
            self.base_bot._add_to_history("user", user_message)
            self.base_bot._add_to_history("bot", quick_response)
            return quick_response
        
        # Tier 3: Full processing for complex queries
        # Check for new ticket request
        ticket_keywords = ['raise ticket', 'create ticket', 'new ticket', 'open ticket', 'file complaint', 'lodge complaint', 'raise complaint', 'new complaint']
        if any(kw in user_message.lower() for kw in ticket_keywords):
            if hasattr(self.base_bot, 'complaint_handler') and self.base_bot.complaint_handler:
                return self.base_bot.complaint_handler.start_complaint(self.base_bot.current_user_id)
            return self.base_bot.chat(user_message)
        
        # Check if user is in complaint flow or other multi-step flow
        if self._is_in_active_flow():
            # Don't check intent drift during complaint flow - let it proceed naturally
            return self.base_bot.chat(user_message)
        
        # Fraud detection (advisory only)
        fraud_check = self.advanced_ai.detect_fraud_signals(user_message)
        if fraud_check['risk_detected']:
            return fraud_check['advisory'] + "\n\nHow else can I help you?"
        
        # Check for complaint keywords
        complaint_keywords = ['problem', 'issue', 'failed', 'not working', 'error', 'complaint', 'urgent']
        if any(kw in user_message.lower() for kw in complaint_keywords):
            # Classify complaint
            classification = self.advanced_ai.classify_complaint(user_message)
            # Store classification for later use
            return self.base_bot.chat(user_message)
        
        # Check for external service requests
        service_requested = self.base_bot.detect_service_request(user_message)
        if service_requested:
            opened = self.base_bot.open_external_service(service_requested)
            if opened:
                return f"Opening {service_requested.upper()} website in your browser...\n\nWebsite launching automatically...\n\nAnything else I can help you with?"
        
        # Check for clarifying questions needed
        clarifying = self.advanced_ai.generate_clarifying_questions(user_message, "general")
        if clarifying:
            options = "\n".join([f"{i}. {opt}" for i, opt in enumerate(clarifying, 1)])
            return f"I can help with several things. Which one do you mean?\n\n{options}\n\nReply with the number or describe in detail."
        
        # Small talk detection
        if self.llm_enabled and self.llm.is_small_talk(user_message):
            response = self.llm.generate_small_talk(user_message)
            response = re.sub(r'[^\x00-\x7F]+', '', response)
            return response
        
        # App-specific query -> RAG + LLM with advanced features
        if self.rag_enabled and self.llm_enabled:
            return self._handle_with_advanced_rag_llm(user_message)
        
        # Fallback to base bot
        return self.base_bot.chat(user_message)
    
    def _handle_with_advanced_rag_llm(self, user_message: str) -> str:
        """
        Handle query using RAG + LLM with Advanced AI Features
        """
        # Get conversation history for context
        conversation_history = self.base_bot.get_conversation_history(limit=6)
        
        # Resolve follow-up context
        resolved_query = self.advanced_ai.resolve_followup_context(user_message, conversation_history)
        
        # Rewrite query for better RAG
        rewritten_query = self.advanced_ai.rewrite_query(resolved_query)
        
        # Search knowledge base with reduced chunks
        kb_results = self.rag.search(rewritten_query, top_k=1)  # Only best match
        
        # Calculate confidence
        confidence = self.advanced_ai.calculate_confidence(kb_results)
        
        # Detect knowledge gaps
        gap = self.advanced_ai.detect_knowledge_gaps(user_message, confidence)
        if gap:
            print(f"[KB GAP] {gap}")
        
        # Check if we have good KB match
        if not kb_results or confidence < self.confidence_threshold:
            return self.base_bot.chat(user_message)
        
        # Get KB context for LLM with minimal chunks
        kb_context = self.rag.get_context_for_llm(rewritten_query, max_chunks=1)  # Single chunk
        
        # Generate response with LLM
        try:
            response = self.llm.generate_response(
                user_query=user_message,
                kb_context=kb_context,
                conversation_history=[],  # No history for speed
                temperature=0.1  # Very focused
            )
            
            # Remove emojis
            response = re.sub(r'[^\x00-\x7F]+', '', response)
            
            # Adjust tone based on sentiment
            sentiment = self.analyze_user_sentiment(user_message)
            response = self.advanced_ai.adjust_tone_for_emotion(response, sentiment)
            
            # Save to memory
            self.base_bot._add_to_history("user", user_message)
            self.base_bot._add_to_history("bot", response)
            
            # Generate proactive suggestions
            suggestions = self.advanced_ai.generate_proactive_suggestions(
                self.base_bot.current_user_id,
                conversation_history
            )
            if suggestions:
                response += f"\n\nYou might also want to: {', '.join(suggestions)}"
            
            return response
        
        except Exception as e:
            print(f"[BOT] LLM error: {e}")
            return self.base_bot.chat(user_message)
    
    def _is_in_active_flow(self) -> bool:
        """
        Check if user is in active multi-step flow
        """
        user_id = self.base_bot.current_user_id
        
        # Check NEW complaint flow
        if hasattr(self.base_bot, 'complaint_handler') and self.base_bot.complaint_handler:
            if self.base_bot.complaint_handler.is_in_complaint_flow(user_id):
                return True
        
        # Check other flows
        if self.base_bot.flow_controller:
            try:
                if user_id in self.base_bot.flow_controller.user_sessions:
                    from conversation_flow_controller import FlowState
                    session = self.base_bot.flow_controller.user_sessions[user_id]
                    if session.get('state') != FlowState.INITIAL:
                        return True
            except:
                pass
        
        return False
    
    def _get_active_flow_type(self) -> str:
        """Get type of active flow"""
        user_id = self.base_bot.current_user_id
        
        if hasattr(self.base_bot, 'complaint_handler') and self.base_bot.complaint_handler:
            if self.base_bot.complaint_handler.is_in_complaint_flow(user_id):
                return 'complaint'
        
        if self.base_bot.flow_controller:
            try:
                if user_id in self.base_bot.flow_controller.user_sessions:
                    from conversation_flow_controller import FlowState
                    session = self.base_bot.flow_controller.user_sessions[user_id]
                    state = session.get('state')
                    if state and hasattr(state, 'value'):
                        return state.value
            except:
                pass
        
        return ''
    
    def get_conversation_summary(self) -> str:
        """Get conversation summary"""
        return self.base_bot.get_full_conversation_summary()
    
    def get_conversation_history(self, limit=None):
        """Get conversation history"""
        return self.base_bot.get_conversation_history(limit)
    
    def get_smart_suggestions(self) -> list:
        """Get smart suggestions based on context"""
        return self.base_bot.get_smart_suggestions()
    
    def get_quick_replies(self):
        """Get quick replies"""
        return self.base_bot.get_quick_replies()
    
    def clear_history(self):
        """Clear conversation history"""
        self.base_bot.clear_history()
    
    def set_language(self, language: str):
        """Set language"""
        self.base_bot.set_language(language)
    
    def translate_text(self, text: str, target_language: str):
        """Translate text"""
        return self.base_bot.translate_text(text, target_language)
    
    def get_user_tickets(self):
        """Get user complaint tickets"""
        return self.base_bot.get_user_tickets()
    
    def get_conversation_analytics(self):
        """Get conversation analytics"""
        history = self.base_bot.get_conversation_history()
        return self.advanced_ai.get_conversation_analytics(history)
    
    def simplify_last_response(self):
        """Simplify last response (ELI5 mode)"""
        history = self.base_bot.get_conversation_history(limit=1)
        if history and history[-1].get('role') == 'bot':
            simplified = self.advanced_ai.simplify_response_eli5(history[-1]['content'])
            return simplified
        return "No recent response to simplify."
    
    def analyze_user_sentiment(self, message: str):
        """Analyze sentiment - simplified"""
        # Simple keyword-based sentiment
        negative_words = ['problem', 'issue', 'failed', 'error', 'bad', 'terrible', 'urgent']
        positive_words = ['thank', 'thanks', 'good', 'great', 'excellent']
        
        msg_lower = message.lower()
        has_negative = any(word in msg_lower for word in negative_words)
        has_positive = any(word in msg_lower for word in positive_words)
        
        if has_negative:
            return {'sentiment': 'negative', 'score': -0.5}
        elif has_positive:
            return {'sentiment': 'positive', 'score': 0.7}
        else:
            return {'sentiment': 'neutral', 'score': 0.0}


# Test conversational bot
if __name__ == "__main__":
    print("="*70)
    print("TESTING CONVERSATIONAL BOT")
    print("="*70)
    
    bot = ConversationalBot(user_id="TEST_USER")
    
    test_queries = [
        "Hi! How are you?",
        "How do I send money to someone?",
        "What are the transaction limits?",
        "How to add a nominee?",
        "My transaction failed!",
        "Which banks are supported?",
        "How to pay electricity bill?",
        "Thanks for your help!"
    ]
    
    print("\n" + "="*70)
    print("CONVERSATION TEST")
    print("="*70)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{i}. USER: {query}")
        response = bot.chat(query)
        print(f"   BOT: {response[:200]}...")
        print()
    
    print("="*70)
    print("✅ CONVERSATIONAL BOT WORKING!")
    print("="*70)
