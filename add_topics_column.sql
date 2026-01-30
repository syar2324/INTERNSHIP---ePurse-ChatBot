-- Add conversation topics tracking to chat_sessions table
-- This will store all topics discussed in a single session

ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS conversation_topics TEXT DEFAULT '[]';
ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS session_name VARCHAR(100);

-- Create index for better performance
CREATE INDEX IF NOT EXISTS idx_chat_sessions_user_topics ON chat_sessions(user_id, conversation_topics);

-- Update existing records
UPDATE chat_sessions 
SET session_name = COALESCE(session_name, 'Session_' || session_id),
    conversation_topics = COALESCE(conversation_topics, '[]')
WHERE session_name IS NULL OR conversation_topics IS NULL;