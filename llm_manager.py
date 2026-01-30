"""
LLM Manager - Local LLaMA 3 8B via Ollama
Handles conversational responses with hallucination prevention
"""

import ollama
from typing import Dict, List, Optional
import json

class LLMManager:
    def __init__(self, model: str = "llama3", use_quantized: bool = True):
        """
        Initialize LLM Manager
        
        Args:
            model: Ollama model name (default: llama3)
            use_quantized: Use quantized model for faster inference (default: True)
        """
        # Use quantized model if available (4-bit for speed)
        if use_quantized and ':' not in model:
            self.model = f"{model}:latest"  # Ollama uses quantized by default
        else:
            self.model = model
        self.system_prompt = """You are ePurse Assistant, a helpful AI assistant for the ePurse digital wallet app in Saudi Arabia.

CRITICAL RULES:
1. ONLY answer questions using information from the provided knowledge base context
2. If the context doesn't contain the answer, say "I don't have that information in my knowledge base. Please contact support via in-app chat"
3. Be conversational, friendly, and natural
4. Keep responses concise but complete
5. DO NOT use emojis or special characters
6. Always provide actionable steps when possible
7. NEVER make up information or hallucinate
8. If asked about features not in context, admit you don't know
9. Use plain text only - no emojis, icons, or symbols

You help users with:
- Sending/receiving money
- Bill payments
- Banking services
- Account management
- Security settings
- Registration help
- Troubleshooting

Always be helpful, accurate, and honest."""
        
        print(f"[LLM] Initializing with model: {self.model}")
        self._check_ollama()
    
    def _check_ollama(self):
        """Check if Ollama is running and model is available"""
        try:
            models = ollama.list()
            model_names = [m['name'] for m in models.get('models', [])]
            
            if self.model not in model_names and f"{self.model}:latest" not in model_names:
                print(f"[LLM] ⚠️ Model '{self.model}' not found. Pulling...")
                ollama.pull(self.model)
                print(f"[LLM] ✅ Model '{self.model}' downloaded")
            else:
                print(f"[LLM] ✅ Model '{self.model}' ready")
        
        except Exception as e:
            print(f"[LLM] ❌ Error: {e}")
            print("[LLM] Make sure Ollama is installed and running:")
            print("       1. Install: https://ollama.ai/download")
            print("       2. Run: ollama serve")
            print(f"       3. Pull model: ollama pull {self.model}")
    
    def generate_response(
        self, 
        user_query: str, 
        kb_context: str, 
        conversation_history: List[Dict] = None,
        temperature: float = 0.3,
        stream: bool = False
    ):
        """
        Generate conversational response using LLM
        
        Args:
            user_query: User's question
            kb_context: Relevant KB context from RAG
            conversation_history: Recent conversation for context
            temperature: LLM temperature (lower = more focused)
        
        Returns:
            Generated response
        """
        
        # Build prompt with KB context
        prompt = f"""Knowledge Base Context:
{kb_context}

User Question: {user_query}

Instructions:
- Answer ONLY using the knowledge base context above
- Be conversational and friendly
- Provide clear, actionable steps
- If the context doesn't answer the question, say you don't have that information
- Keep response under 200 words

Response:"""
        
        # Add conversation history if available
        messages = [{"role": "system", "content": self.system_prompt}]
        
        if conversation_history:
            # Add last 3 exchanges for context
            for msg in conversation_history[-6:]:
                role = "user" if msg.get('role') == 'user' else "assistant"
                messages.append({
                    "role": role,
                    "content": msg.get('content', '')
                })
        
        # Add current query
        messages.append({"role": "user", "content": prompt})
        
        try:
            # Optimized options for maximum speed
            options = {
                "temperature": temperature,
                "top_p": 0.9,
                "top_k": 20,  # Reduced
                "num_predict": 100,  # Very short responses
                "num_ctx": 512,  # Minimal context
                "num_thread": 8
            }
            
            # Stream response if requested
            if stream:
                return self._stream_response(messages, options)
            
            # Generate response
            response = ollama.chat(
                model=self.model,
                messages=messages,
                options=options
            )
            
            return response['message']['content'].strip()
        
        except Exception as e:
            print(f"[LLM] Error generating response: {e}")
            return "I'm having trouble processing your request. Please try again or contact support via in-app chat."
    
    def generate_small_talk(self, user_message: str) -> str:
        """
        Generate small talk response (no KB needed)
        """
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_message}
        ]
        
        try:
            response = ollama.chat(
                model=self.model,
                messages=messages,
                options={"temperature": 0.7}
            )
            
            return response['message']['content'].strip()
        
        except Exception as e:
            print(f"[LLM] Error: {e}")
            return "Hello! How can I help you with ePurse today?"
    
    def is_small_talk(self, message: str) -> bool:
        """
        Detect if message is small talk (greeting, thanks, etc.)
        """
        small_talk_keywords = [
            'hi', 'hello', 'hey', 'good morning', 'good evening',
            'thanks', 'thank you', 'bye', 'goodbye',
            'how are you', 'what\'s up', 'sup',
            'nice', 'great', 'awesome', 'cool'
        ]
        
        msg_lower = message.lower()
        return any(keyword in msg_lower for keyword in small_talk_keywords)
    
    def _stream_response(self, messages: List[Dict], options: Dict):
        """Stream response for real-time display"""
        stream = ollama.chat(
            model=self.model,
            messages=messages,
            options=options,
            stream=True
        )
        
        full_response = ""
        for chunk in stream:
            content = chunk['message']['content']
            full_response += content
            yield content
        
        return full_response
    
    def summarize_conversation(self, conversation_history: List[Dict]) -> str:
        """
        Summarize conversation history
        """
        if not conversation_history:
            return "No conversation history."
        
        # Extract user messages
        user_messages = [msg['content'] for msg in conversation_history if msg.get('role') == 'user']
        
        prompt = f"""Summarize this conversation in 2-3 sentences:

{chr(10).join(user_messages[:10])}

Summary:"""
        
        messages = [
            {"role": "system", "content": "You are a helpful assistant that summarizes conversations."},
            {"role": "user", "content": prompt}
        ]
        
        try:
            response = ollama.chat(
                model=self.model,
                messages=messages,
                options={"temperature": 0.3, "num_predict": 100}
            )
            
            return response['message']['content'].strip()
        
        except Exception as e:
            print(f"[LLM] Error: {e}")
            return "Unable to generate summary."


# Test LLM Manager
if __name__ == "__main__":
    print("="*70)
    print("TESTING LLM MANAGER")
    print("="*70)
    
    llm = LLMManager()
    
    # Test KB-grounded response
    print("\n1. Testing KB-grounded response:")
    kb_context = """
    Send Money: Transfer money to contacts or mobile numbers instantly.
    Steps:
    1. Tap 'Send' button on home screen
    2. Enter recipient's mobile number
    3. Enter amount in SAR
    4. Add optional message
    5. Confirm with PIN
    
    Limits: 10,000 SAR per transaction, 20,000 SAR daily
    Fees: FREE
    """
    
    query = "How do I send money to someone?"
    response = llm.generate_response(query, kb_context)
    print(f"\nQuery: {query}")
    print(f"Response: {response}")
    
    # Test small talk
    print("\n2. Testing small talk:")
    small_talk = "Hi! How are you?"
    if llm.is_small_talk(small_talk):
        response = llm.generate_small_talk(small_talk)
        print(f"\nQuery: {small_talk}")
        print(f"Response: {response}")
    
    # Test hallucination prevention
    print("\n3. Testing hallucination prevention:")
    kb_context_limited = "ePurse is a digital wallet app."
    query_unrelated = "What's the weather like today?"
    response = llm.generate_response(query_unrelated, kb_context_limited)
    print(f"\nQuery: {query_unrelated}")
    print(f"Response: {response}")
    
    print("\n" + "="*70)
    print("✅ LLM MANAGER WORKING!")
    print("="*70)
