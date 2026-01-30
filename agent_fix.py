            try:
                session_data = requests.get(f"{BACKEND}/support/session/{session_id}").json()

                # Show ticket info
                if "session" in session_data and session_data["session"]["ticket_id"]:
                    try:
                        headers = {'X-ADMIN-KEY': ADMIN_KEY}
                        ticket = requests.get(f"{BACKEND}/support/admin/ticket/{session_data['session']['ticket_id']}", headers=headers).json()
                        if ticket:
                            st.info(f"📋 **{ticket.get('category', 'N/A')}** | Priority: {ticket.get('priority', 'MEDIUM')}")
                            st.info(f"📝 Description: {ticket.get('description', 'N/A')}")
                    except:
                        pass

                st.write("### 💬 Full Conversation")
                
                # Display all messages with proper formatting
                if "messages" in session_data and session_data["messages"]:
                    for msg in session_data["messages"]:
                        sender = msg['sender']
                        text = msg['text']
                        timestamp = msg.get('created_at', '')[:16] if msg.get('created_at') else ''
                        
                        if sender == "user":
                            st.markdown(f"""
                            <div style='background: #e3f2fd; padding: 10px; border-radius: 10px; margin: 5px 0;'>
                            👤 <strong>Customer</strong> <small>({timestamp})</small><br>
                            {text}
                            </div>
                            """, unsafe_allow_html=True)
                        elif sender == "operator":
                            st.markdown(f"""
                            <div style='background: #f3e5f5; padding: 10px; border-radius: 10px; margin: 5px 0;'>
                            🧑💻 <strong>Agent</strong> <small>({timestamp})</small><br>
                            {text}
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.markdown(f"""
                            <div style='background: #f5f5f5; padding: 10px; border-radius: 10px; margin: 5px 0;'>
                            🤖 <strong>System</strong> <small>({timestamp})</small><br>
                            {text}
                            </div>
                            """, unsafe_allow_html=True)
                else:
                    st.info("No messages yet in this conversation.")

                # Agent reply input
                msg = st.text_input("Type reply", key="reply_input")

                c1, c2, c3 = st.columns(3)

                with c1:
                    if st.button("Send Reply"):
                        if msg.strip():
                            try:
                                requests.post(f"{BACKEND}/support/session/{session_id}/send", json={
                                    "sender": "operator",
                                    "text": msg
                                })
                                st.rerun()
                            except Exception as e:
                                st.error(f"Error sending: {e}")

                with c2:
                    if st.button("🤖 AI Suggest"):
                        try:
                            sug = requests.post(f"{BACKEND}/support/session/{session_id}/ai_suggest", json={
                                "question": msg if msg else "User needs help, suggest best reply"
                            }).json()
                            st.info(sug["suggested_reply"])
                        except Exception as e:
                            st.error(f"Error getting suggestion: {e}")

                with c3:
                    if st.button("Close Chat"):
                        try:
                            requests.post(f"{BACKEND}/support/session/{session_id}/close")
                            st.session_state.active_session = None
                            st.success("Chat closed ✅")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error closing: {e}")

                # Auto refresh every 3 seconds
                time.sleep(3)
                st.rerun()

            except Exception as e:
                st.error(f"Error loading session: {e}")
                st.session_state.active_session = None