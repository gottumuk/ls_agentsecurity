-- Aurora PostgreSQL Schema for AI Agent Database Security Demo
-- Requirements: 6.1, 6.2
-- 
-- This schema creates the user_records table with row-level security support.
-- The table stores user data with a user_id column for RLS policy enforcement.

-- Create user_records table
CREATE TABLE IF NOT EXISTS user_records (
    record_id SERIAL PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    email VARCHAR(255),
    data JSONB NOT NULL,
    pii_fields JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    record_type VARCHAR(50) NOT NULL DEFAULT 'general'
);

-- Create index on user_id for performance
-- This index is critical for RLS policy performance
CREATE INDEX IF NOT EXISTS idx_user_id ON user_records(user_id);

-- Create index on email for demo queries
CREATE INDEX IF NOT EXISTS idx_email ON user_records(email);

-- Create index on created_at for time-based queries
CREATE INDEX IF NOT EXISTS idx_created_at ON user_records(created_at);

-- Add comments for documentation
COMMENT ON TABLE user_records IS 'User records table with row-level security support';
COMMENT ON COLUMN user_records.record_id IS 'Auto-incrementing primary key';
COMMENT ON COLUMN user_records.user_id IS 'User identifier for RLS policy enforcement';
COMMENT ON COLUMN user_records.email IS 'User email address';
COMMENT ON COLUMN user_records.data IS 'JSONB column for flexible business data';
COMMENT ON COLUMN user_records.pii_fields IS 'JSONB column for sensitive personally identifiable information';
COMMENT ON COLUMN user_records.created_at IS 'Timestamp when record was created';
COMMENT ON COLUMN user_records.record_type IS 'Classification for query filtering (e.g., order, profile, activity)';
