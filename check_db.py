import psycopg2
import psycopg2.extras

def check_tables():
    conn = psycopg2.connect(
        host="localhost",
        port="5432", 
        database="chatbot_db",
        user="",
        password="Inno@21014"
    )
    
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    
    print("=== CUSTOMER PROFILES ===")
    cur.execute("SELECT * FROM customer_profile")
    for row in cur.fetchall():
        print(dict(row))
    
    print("\n=== SESSION LOGS ===")
    cur.execute("SELECT * FROM session_logs ORDER BY created_at DESC LIMIT 5")
    for row in cur.fetchall():
        print(dict(row))
    
    print("\n=== CHAT MESSAGES ===")
    cur.execute("SELECT * FROM chat_messages ORDER BY created_at DESC LIMIT 10")
    for row in cur.fetchall():
        print(dict(row))
    
    print("\n=== API SYNC LOGS ===")
    cur.execute("SELECT * FROM api_sync_logs ORDER BY created_at DESC LIMIT 5")
    for row in cur.fetchall():
        print(dict(row))
    
    cur.close()
    conn.close()

if __name__ == "__main__":
    check_tables()