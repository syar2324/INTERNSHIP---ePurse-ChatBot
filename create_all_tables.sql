-- Create all 6 tables for PostgreSQL database

-- 1. api_sync_logs table
CREATE TABLE IF NOT EXISTS api_sync_logs (
    sync_id SERIAL PRIMARY KEY,
    cust_id VARCHAR(50),
    api_endpoint VARCHAR(200),
    status_code INTEGER,
    success BOOLEAN,
    response_time_ms INTEGER,
    error_text TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 2. chat_messages table
CREATE TABLE IF NOT EXISTS chat_messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL,
    cust_id TEXT NOT NULL,
    sender TEXT CHECK (sender IN ('user', 'bot')) NOT NULL,
    message_text TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 3. chat_sessions table
CREATE TABLE IF NOT EXISTS chat_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    cust_id TEXT NOT NULL,
    title TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 4. customer_profile table
CREATE TABLE IF NOT EXISTS customer_profile (
    profile_id SERIAL PRIMARY KEY,
    cust_id VARCHAR(50) UNIQUE NOT NULL,
    customer_name VARCHAR(100),
    gender VARCHAR(10),
    dob DATE,
    chat_history JSONB,
    recent_transactions JSONB,
    last_api_sync TIMESTAMP DEFAULT NOW()
);

-- 5. session_logs table
CREATE TABLE IF NOT EXISTS session_logs (
    log_id SERIAL PRIMARY KEY,
    session_id VARCHAR(100),
    event_type VARCHAR(50),
    message TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 6. users table
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    cust_id TEXT UNIQUE NOT NULL,
    name TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_chat_messages_session ON chat_messages(session_id);
CREATE INDEX IF NOT EXISTS idx_chat_sessions_cust ON chat_sessions(cust_id);
CREATE INDEX IF NOT EXISTS idx_customer_profile_cust ON customer_profile(cust_id);
CREATE INDEX IF NOT EXISTS idx_session_logs_session ON session_logs(session_id);
CREATE INDEX IF NOT EXISTS idx_users_cust ON users(cust_id);
CREATE INDEX IF NOT EXISTS idx_api_sync_cust ON api_sync_logs(cust_id);