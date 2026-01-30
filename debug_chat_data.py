import psycopg2
import psycopg2.extras

def debug_chat_data():
    conn = psycopg2.connect(
        host="localhost",
        port="5432", 
        database="postgres",
        user="postgres",
        password="Bmt@216a"
    )
    
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    
    print("=== ALL CHAT SESSIONS ===")
    cur.execute("SELECT * FROM chat_sessions ORDER BY created_at DESC")
    for row in cur.fetchall():
        print(dict(row))
    
    print("\n=== ALL CHAT MESSAGES ===")
    cur.execute("SELECT * FROM chat_messages ORDER BY created_at DESC LIMIT 10")
    for row in cur.fetchall():
        print(dict(row))
    
    print("\n=== USERS ===")
    cur.execute("SELECT * FROM users")
    for row in cur.fetchall():
        print(dict(row))
    
    cur.close()
    conn.close()

if __name__ == "__main__":
    debug_chat_data()