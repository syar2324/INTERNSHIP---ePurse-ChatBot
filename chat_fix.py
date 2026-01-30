# Chat container - Live Support Mode
if st.session_state.in_live_support:
    st.info("📞 **Live Support Active** - You're connected to our support team")
    
    # Get fresh support messages
    current_messages = get_support_messages()
    
    # Show all support messages in proper chat format
    for msg in current_messages:
        if msg["sender"] == "user":
            with st.chat_message("user"):
                st.markdown(msg["text"])
        else:
            with st.chat_message("assistant"):
                if msg["sender"] == "operator":
                    st.markdown(f"👨💼 **Support Agent**: {msg['text']}")
                else:
                    st.markdown(f"🤖 **System**: {msg['text']}")
    
    # Auto refresh every 3 seconds for live support
    if len(current_messages) != st.session_state.get("last_msg_count", 0):
        st.session_state.last_msg_count = len(current_messages)
        time.sleep(0.1)
        st.rerun()
    
    # Manual refresh button
    if st.button("🔄 Refresh", key="refresh_support"):
        st.rerun()

else:
    # Regular chat mode - show bot conversation
    for i, msg in enumerate(st.session_state.messages):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])