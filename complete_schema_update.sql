-- Complete database schema for your bot project
-- This includes your existing tables + session management updates

-- Users table (if not exists)
CREATE TABLE IF NOT EXISTS users (
  user_id VARCHAR(50) PRIMARY KEY,
  name VARCHAR(100),
  email VARCHAR(120),
  phone VARCHAR(20),
  created_at TIMESTAMP DEFAULT NOW()
);

-- Customer profile table (if not exists) 
CREATE TABLE IF NOT EXISTS customer_profile (
  profile_id SERIAL PRIMARY KEY,
  user_id VARCHAR(50),
  profile_data TEXT,
  created_at TIMESTAMP DEFAULT NOW()
);

-- Chat sessions table with session management columns
CREATE TABLE IF NOT EXISTS chat_sessions (
  session_id VARCHAR(100) PRIMARY KEY,
  user_id VARCHAR(50) NOT NULL,
  ticket_id VARCHAR(12),
  operator_id VARCHAR(10),
  operator_name VARCHAR(50),
  status VARCHAR(20) DEFAULT 'WAITING',
  created_at TIMESTAMP DEFAULT NOW(),
  assigned_at TIMESTAMP DEFAULT NULL,
  last_user_message_at TIMESTAMP DEFAULT NULL,
  last_operator_message_at TIMESTAMP DEFAULT NULL,
  -- NEW SESSION MANAGEMENT COLUMNS
  session_name VARCHAR(100),
  conversation_topic VARCHAR(50),
  parent_session_id VARCHAR(100)
);

-- Chat messages table (if not exists)
CREATE TABLE IF NOT EXISTS chat_messages (
  msg_id SERIAL PRIMARY KEY,
  session_id VARCHAR(100),
  sender VARCHAR(20) NOT NULL,
  text TEXT NOT NULL,
  ts TIMESTAMP DEFAULT NOW()
);

-- Session logs table (if not exists)
CREATE TABLE IF NOT EXISTS session_logs (
  log_id SERIAL PRIMARY KEY,
  session_id VARCHAR(100),
  event_type VARCHAR(50),
  message TEXT,
  created_at TIMESTAMP DEFAULT NOW()
);

-- API sync logs table (if not exists)
CREATE TABLE IF NOT EXISTS api_sync_logs (
  sync_id SERIAL PRIMARY KEY,
  api_endpoint VARCHAR(200),
  request_data TEXT,
  response_data TEXT,
  status VARCHAR(20),
  created_at TIMESTAMP DEFAULT NOW()
);

-- Add indexes for better performance
CREATE INDEX IF NOT EXISTS idx_chat_sessions_user_id ON chat_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_chat_sessions_topic ON chat_sessions(user_id, conversation_topic);
CREATE INDEX IF NOT EXISTS idx_chat_messages_session ON chat_messages(session_id);
CREATE INDEX IF NOT EXISTS idx_session_logs_session ON session_logs(session_id);

-- Update existing chat_sessions records with default values
UPDATE chat_sessions 
SET session_name = 'Session ' || EXTRACT(EPOCH FROM created_at)::INTEGER,
    conversation_topic = 'general'
WHERE session_name IS NULL OR conversation_topic IS NULL;