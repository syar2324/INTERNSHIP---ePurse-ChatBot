#!/usr/bin/env python3
"""
Setup script for customer authentication system
Run this to add customer tables to your existing PostgreSQL database
"""

import psycopg2
import os

def setup_customer_auth():
    """Setup customer authentication tables"""
    
    # Database connection parameters
    DB_CONFIG = {
        'host': 'localhost',
        'database': 'epurse_support',
        'user': 'postgres',
        'password': 'Bmt@216a'
    }
    
    # SQL to create customer authentication tables
    CUSTOMER_SCHEMA_SQL = """
    -- Enable UUID extension
    CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

    -- Customers (Phone/Email based identity)
    CREATE TABLE IF NOT EXISTS customers (
      customer_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
      phone VARCHAR(20) UNIQUE,
      email VARCHAR(120) UNIQUE,
      name VARCHAR(80),
      created_at TIMESTAMP DEFAULT NOW()
    );

    -- OTP requests (simple OTP login)
    CREATE TABLE IF NOT EXISTS customer_otps (
      otp_id SERIAL PRIMARY KEY,
      phone VARCHAR(20),
      email VARCHAR(120),
      otp_code VARCHAR(10) NOT NULL,
      created_at TIMESTAMP DEFAULT NOW(),
      expires_at TIMESTAMP NOT NULL,
      is_used BOOLEAN DEFAULT FALSE
    );

    -- Customer sessions (token auth)
    CREATE TABLE IF NOT EXISTS customer_sessions (
      session_token VARCHAR(120) PRIMARY KEY,
      customer_id UUID REFERENCES customers(customer_id),
      created_at TIMESTAMP DEFAULT NOW(),
      expires_at TIMESTAMP NOT NULL,
      is_active BOOLEAN DEFAULT TRUE
    );

    -- Helpful indexes
    CREATE INDEX IF NOT EXISTS idx_customer_sessions_customer ON customer_sessions(customer_id);
    CREATE INDEX IF NOT EXISTS idx_customer_otps_phone ON customer_otps(phone);
    CREATE INDEX IF NOT EXISTS idx_customer_otps_email ON customer_otps(email);
    
    -- Insert test customer data
    INSERT INTO customers (phone, name) VALUES ('+966501234567', 'Test Customer') 
    ON CONFLICT (phone) DO NOTHING;
    
    INSERT INTO customers (email, name) VALUES ('test@example.com', 'Email Customer') 
    ON CONFLICT (email) DO NOTHING;
    """
    
    try:
        # Connect to database
        print("🔗 Connecting to PostgreSQL database...")
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Execute schema creation
        print("📋 Creating customer authentication tables...")
        cursor.execute(CUSTOMER_SCHEMA_SQL)
        conn.commit()
        
        print("✅ Customer authentication system setup complete!")
        print("\n📊 Summary:")
        print("   ✅ customers table created")
        print("   ✅ customer_otps table created") 
        print("   ✅ customer_sessions table created")
        print("   ✅ Indexes created")
        print("   ✅ Test data inserted")
        
        print("\n🚀 Next steps:")
        print("   1. Start your support API: python support_system_pg/api_pg.py")
        print("   2. Run the new app: streamlit run app_with_auth.py")
        print("   3. Test login with phone: +966501234567 or email: test@example.com")
        print("   4. OTP will be printed in the API console")
        
        cursor.close()
        conn.close()
        
    except psycopg2.Error as e:
        print(f"❌ Database error: {e}")
        print("\n💡 Make sure:")
        print("   - PostgreSQL is running")
        print("   - Database 'epurse_support' exists")
        print("   - User 'postgres' has access")
        
    except Exception as e:
        print(f"❌ Setup error: {e}")

if __name__ == "__main__":
    setup_customer_auth()