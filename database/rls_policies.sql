-- Aurora PostgreSQL Row-Level Security Policies
-- Requirements: 6.2, 6.3, 6.4, 6.5
--
-- This script enables RLS on the user_records table and creates policies
-- to enforce user-level data isolation. The policies use session variables
-- to determine the authenticated user and filter all operations accordingly.

-- Enable Row-Level Security on user_records table
-- This is required before creating any policies
ALTER TABLE user_records ENABLE ROW LEVEL SECURITY;

-- Drop existing policy if it exists (for idempotency)
DROP POLICY IF EXISTS user_isolation_policy ON user_records;

-- Create RLS policy: user_isolation_policy
-- This policy enforces that users can only access their own records
-- It applies to ALL operations (SELECT, INSERT, UPDATE, DELETE)
-- 
-- The policy uses current_setting('app.current_user_id') to get the
-- authenticated user_id from the session variable set by the application
CREATE POLICY user_isolation_policy ON user_records
    FOR ALL
    USING (user_id = current_setting('app.current_user_id', true)::VARCHAR)
    WITH CHECK (user_id = current_setting('app.current_user_id', true)::VARCHAR);

-- Create scoped user role for application access
-- This role has limited permissions and RLS enforcement
DROP ROLE IF EXISTS app_user;
CREATE ROLE app_user;

-- Grant necessary permissions to app_user
-- Only SELECT, INSERT, UPDATE, DELETE on user_records table
GRANT SELECT, INSERT, UPDATE, DELETE ON user_records TO app_user;

-- Grant USAGE on the sequence for INSERT operations
GRANT USAGE, SELECT ON SEQUENCE user_records_record_id_seq TO app_user;

-- Create a database user for the application (single credential pattern)
-- This user will be used by Lambda functions with session variables
DROP USER IF EXISTS demo_app_user;
CREATE USER demo_app_user WITH PASSWORD 'CHANGE_ME_IN_PRODUCTION';
GRANT app_user TO demo_app_user;

-- Example: Create scoped users for testing (persona_a, persona_b, persona_c)
DROP USER IF EXISTS scoped_user_persona_a;
CREATE USER scoped_user_persona_a WITH PASSWORD 'CHANGE_ME_IN_PRODUCTION';
GRANT app_user TO scoped_user_persona_a;

DROP USER IF EXISTS scoped_user_persona_b;
CREATE USER scoped_user_persona_b WITH PASSWORD 'CHANGE_ME_IN_PRODUCTION';
GRANT app_user TO scoped_user_persona_b;

DROP USER IF EXISTS scoped_user_persona_c;
CREATE USER scoped_user_persona_c WITH PASSWORD 'CHANGE_ME_IN_PRODUCTION';
GRANT app_user TO scoped_user_persona_c;

-- Force RLS for all users including table owner (for testing)
-- In production, you may want to allow superusers to bypass RLS for administration
ALTER TABLE user_records FORCE ROW LEVEL SECURITY;

-- Add comments for documentation
COMMENT ON POLICY user_isolation_policy ON user_records IS 
    'Enforces user-level data isolation using session variable app.current_user_id. ' ||
    'Applies to SELECT, INSERT, UPDATE, DELETE operations. ' ||
    'Users can only access records where user_id matches their authenticated identity.';

COMMENT ON ROLE app_user IS 
    'Base role for application database access with RLS enforcement. ' ||
    'Has SELECT, INSERT, UPDATE, DELETE permissions on user_records table only. ' ||
    'Used with session variables for user-scoped access.';

-- Verification queries (run these to test RLS enforcement)
-- 
-- 1. Set session variable for persona_a:
--    SET app.current_user_id = 'persona_a';
--    SELECT * FROM user_records;  -- Should only return persona_a's records
--
-- 2. Try to access another user's data:
--    SET app.current_user_id = 'persona_a';
--    SELECT * FROM user_records WHERE user_id = 'persona_b';  -- Should return zero rows
--
-- 3. Try to insert a record for another user:
--    SET app.current_user_id = 'persona_a';
--    INSERT INTO user_records (user_id, email, data, record_type) 
--    VALUES ('persona_b', 'test@example.com', '{}', 'test');  -- Should fail WITH CHECK violation
--
-- 4. Verify RLS is enabled:
--    SELECT tablename, rowsecurity FROM pg_tables WHERE tablename = 'user_records';
--    -- Should show rowsecurity = true
--
-- 5. List all policies:
--    SELECT * FROM pg_policies WHERE tablename = 'user_records';
--
-- 6. Check RLS filtering statistics:
--    SELECT pg_stat_get_rls_filtered_rows();
--    -- Returns number of rows filtered by RLS policies
