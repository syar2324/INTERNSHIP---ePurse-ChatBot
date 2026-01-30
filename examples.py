"""
Example Usage - Conversational Bot
Simple examples showing how to use the RAG-based bot
"""

from conversational_bot import ConversationalBot

def example_1_basic_chat():
    """Example 1: Basic chat"""
    print("="*70)
    print("EXAMPLE 1: BASIC CHAT")
    print("="*70)
    
    bot = ConversationalBot(user_id="EXAMPLE_USER_1")
    
    queries = [
        "Hi!",
        "How do I send money?",
        "What are the limits?",
        "Thanks!"
    ]
    
    for query in queries:
        print(f"\n👤 USER: {query}")
        response = bot.chat(query)
        print(f"🤖 BOT: {response}\n")
        print("-"*70)

def example_2_app_queries():
    """Example 2: App-specific queries"""
    print("\n" + "="*70)
    print("EXAMPLE 2: APP-SPECIFIC QUERIES")
    print("="*70)
    
    bot = ConversationalBot(user_id="EXAMPLE_USER_2")
    
    queries = [
        "How to add a nominee?",
        "Which banks are supported?",
        "How to pay electricity bill?",
        "What are the transaction fees?"
    ]
    
    for query in queries:
        print(f"\n👤 USER: {query}")
        response = bot.chat(query)
        print(f"🤖 BOT: {response}\n")
        print("-"*70)

def example_3_complaint_flow():
    """Example 3: Complaint handling"""
    print("\n" + "="*70)
    print("EXAMPLE 3: COMPLAINT FLOW")
    print("="*70)
    
    bot = ConversationalBot(user_id="EXAMPLE_USER_3")
    
    # Complaint flow
    messages = [
        "My transaction failed!",
        "Yes",  # Additional details?
        "No",   # Tried again?
        "Phone Call",  # Contact method
        "Evening"  # Preferred time
    ]
    
    for msg in messages:
        print(f"\n👤 USER: {msg}")
        response = bot.chat(msg)
        print(f"🤖 BOT: {response[:200]}...")
        print("-"*70)
    
    # Check tickets
    tickets = bot.get_user_tickets()
    print(f"\n📊 Tickets created: {len(tickets)}")
    if tickets:
        print(f"   Status: {tickets[0].get('status')}")
        print(f"   Contact: {tickets[0].get('contact_method')}")

def example_4_conversation_context():
    """Example 4: Context-aware conversation"""
    print("\n" + "="*70)
    print("EXAMPLE 4: CONTEXT-AWARE CONVERSATION")
    print("="*70)
    
    bot = ConversationalBot(user_id="EXAMPLE_USER_4")
    
    # Multi-turn conversation
    conversation = [
        "How do I send money?",
        "What if I don't know their mobile number?",
        "Can I send to multiple people?",
        "What are the fees for this?"
    ]
    
    for query in conversation:
        print(f"\n👤 USER: {query}")
        response = bot.chat(query)
        print(f"🤖 BOT: {response}\n")
        print("-"*70)

def example_5_smart_suggestions():
    """Example 5: Smart suggestions"""
    print("\n" + "="*70)
    print("EXAMPLE 5: SMART SUGGESTIONS")
    print("="*70)
    
    bot = ConversationalBot(user_id="EXAMPLE_USER_5")
    
    # Chat
    query = "How to check my balance?"
    print(f"\n👤 USER: {query}")
    response = bot.chat(query)
    print(f"🤖 BOT: {response}\n")
    
    # Get suggestions
    suggestions = bot.get_smart_suggestions()
    print("💡 SMART SUGGESTIONS:")
    for i, suggestion in enumerate(suggestions, 1):
        print(f"   {i}. {suggestion}")

def example_6_conversation_summary():
    """Example 6: Conversation summary"""
    print("\n" + "="*70)
    print("EXAMPLE 6: CONVERSATION SUMMARY")
    print("="*70)
    
    bot = ConversationalBot(user_id="EXAMPLE_USER_6")
    
    # Have a conversation
    queries = [
        "How to send money?",
        "What are the limits?",
        "How to add nominee?",
        "Which banks are supported?"
    ]
    
    for query in queries:
        print(f"\n👤 USER: {query}")
        response = bot.chat(query)
        print(f"🤖 BOT: {response[:100]}...")
    
    # Get summary
    print("\n" + "-"*70)
    summary = bot.get_conversation_summary()
    print(f"\n📊 SUMMARY:\n{summary}")

def example_7_multilingual():
    """Example 7: Language support"""
    print("\n" + "="*70)
    print("EXAMPLE 7: MULTILINGUAL SUPPORT")
    print("="*70)
    
    bot = ConversationalBot(user_id="EXAMPLE_USER_7")
    
    # English
    print("\n🇬🇧 ENGLISH:")
    bot.set_language('English')
    response = bot.chat("How to send money?")
    print(f"   {response[:100]}...")
    
    # Arabic (if translator available)
    print("\n🇸🇦 ARABIC:")
    bot.set_language('العربية')
    response = bot.chat("How to send money?")
    print(f"   {response[:100]}...")

def example_8_error_handling():
    """Example 8: Error handling"""
    print("\n" + "="*70)
    print("EXAMPLE 8: ERROR HANDLING")
    print("="*70)
    
    bot = ConversationalBot(user_id="EXAMPLE_USER_8")
    
    # Query not in KB
    query = "What's the weather today?"
    print(f"\n👤 USER: {query}")
    response = bot.chat(query)
    print(f"🤖 BOT: {response}\n")
    
    # Ambiguous query
    query = "How to do it?"
    print(f"👤 USER: {query}")
    response = bot.chat(query)
    print(f"🤖 BOT: {response}\n")

def main():
    """Run all examples"""
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*15 + "CONVERSATIONAL BOT - EXAMPLES" + " "*24 + "║")
    print("╚" + "="*68 + "╝")
    print()
    
    examples = [
        ("Basic Chat", example_1_basic_chat),
        ("App Queries", example_2_app_queries),
        ("Complaint Flow", example_3_complaint_flow),
        ("Context Awareness", example_4_conversation_context),
        ("Smart Suggestions", example_5_smart_suggestions),
        ("Conversation Summary", example_6_conversation_summary),
        ("Multilingual", example_7_multilingual),
        ("Error Handling", example_8_error_handling)
    ]
    
    print("Available examples:")
    for i, (name, _) in enumerate(examples, 1):
        print(f"  {i}. {name}")
    
    print("\nOptions:")
    print("  • Press Enter to run all examples")
    print("  • Enter number (1-8) to run specific example")
    print("  • Enter 'q' to quit")
    
    choice = input("\nYour choice: ").strip()
    
    if choice.lower() == 'q':
        print("\nGoodbye!")
        return
    
    if choice == '':
        # Run all
        for name, func in examples:
            try:
                func()
            except Exception as e:
                print(f"\n❌ Error in {name}: {e}")
    else:
        # Run specific
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(examples):
                name, func = examples[idx]
                func()
            else:
                print("Invalid choice!")
        except ValueError:
            print("Invalid input!")
    
    print("\n" + "="*70)
    print("✅ EXAMPLES COMPLETE!")
    print("="*70)
    print("\nNext steps:")
    print("  • Integrate with your app")
    print("  • Test with real users")
    print("  • Read README_RAG.md for more details")
    print()

if __name__ == "__main__":
    main()
