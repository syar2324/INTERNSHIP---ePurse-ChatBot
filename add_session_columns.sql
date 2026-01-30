-- Add session management columns to existing chat_sessions table
-- Run this in your database to add the new columns

-- Add the new columns
ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS session_name VARCHAR(100);
ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS conversation_topic VARCHAR(50);
ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS parent_session_id VARCHAR(100);

-- Create indexes
CREATE INDEX IF NOT EXISTS idx_chat_sessions_user_topic ON chat_sessions(user_id, conversation_topic);
CREATE INDEX IF NOT EXISTS idx_chat_sessions_parent ON chat_sessions(user_id, parent_session_id);

-- Set default values for existing records
UPDATE chat_sessions 
SET session_name = COALESCE(session_name, 'Session_' || session_id),
    conversation_topic = COALESCE(conversation_topic, 'general')
WHERE session_name IS NULL OR conversation_topic IS NULL;