#!/usr/bin/env python3
"""
Setup Customer Authentication System
Applies the customer schema to your PostgreSQL database
"""

import psycopg2
import os

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'database': 'epurse_support',
    'user': 'postgres',
    'password': 'Bmt@216a'
}

def setup_customer_auth():
    """Apply customer authentication schema"""
    try:
        # Connect to database
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        
        print("Connected to PostgreSQL database")
        
        # Read and execute schema
        schema_path = os.path.join("support_system_pg", "customers_schema.sql")
        with open(schema_path, 'r') as f:
            schema_sql = f.read()
        
        cur.execute(schema_sql)
        conn.commit()
        
        print("Customer authentication schema applied successfully!")
        print("\nTables created:")
        print("   - customers (phone/email identity)")
        print("   - customer_otps (OTP verification)")
        print("   - customer_sessions (login tokens)")
        
        # Test the setup
        cur.execute("SELECT COUNT(*) FROM customers")
        customer_count = cur.fetchone()[0]
        print(f"\nCurrent customers: {customer_count}")
        
        cur.close()
        conn.close()
        
        print("\nSetup complete! You can now:")
        print("   1. Run: python support_system_pg/api_pg.py")
        print("   2. Run: streamlit run app.py")
        print("   3. Login with phone/email + OTP")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        print("\nMake sure:")
        print("   - PostgreSQL is running")
        print("   - Database 'epurse_support' exists")
        print("   - Credentials in DB_CONFIG are correct")
        return False

if __name__ == "__main__":
    print("ePurse Customer Authentication Setup")
    print("=" * 40)
    setup_customer_auth()