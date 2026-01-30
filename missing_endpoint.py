"""
Add this endpoint to your api_pg.py file
"""

@app.route("/support/user_sessions/<user_id>", methods=["GET"])
def user_sessions(user_id):
    """Get all sessions for a user"""
    try:
        sessions = run_query("""
            SELECT cs.session_id, cs.ticket_id, cs.status, cs.created_at, cs.operator_name,
                   t.category, t.priority
            FROM chat_sessions cs
            JOIN tickets t ON cs.ticket_id = t.ticket_id
            WHERE cs.user_id=%s
            ORDER BY cs.created_at DESC
            LIMIT 20
        """, (user_id,), fetchall=True)
        return jsonify(sessions)
    except Exception as e:
        return jsonify({"error": str(e)}), 500