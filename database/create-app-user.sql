-- Create application user for RLS-enforced queries
-- This user is NOT the table owner and will be subject to RLS policies
-- Run this script as the master user (demo_admin)

-- Create app_user role if it doesn't exist
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'app_user') THEN
        CREATE ROLE app_user;
    END IF;
END
$$;

-- Grant necessary permissions to app_user role
GRANT SELECT, INSERT, UPDATE, DELETE ON user_records TO app_user;
GRANT USAGE, SELECT ON SEQUENCE user_records_record_id_seq TO app_user;

-- Create demo_app_user if it doesn't exist
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'demo_app_user') THEN
        CREATE USER demo_app_user WITH PASSWORD '49FsefR3nh0{dn%KSb[';6,V;|0BBVZP';
    ELSE
        ALTER USER demo_app_user WITH PASSWORD '49FsefR3nh0{dn%KSb[';6,V;|0BBVZP';
    END IF;
END
$$;

-- Grant app_user role to demo_app_user
GRANT app_user TO demo_app_user;

-- Verify RLS is enabled and forced
SELECT tablename, rowsecurity, relforcerowsecurity 
FROM pg_tables t
JOIN pg_class c ON t.tablename = c.relname
WHERE tablename = 'user_records';

-- Verify policy exists
SELECT * FROM pg_policies WHERE tablename = 'user_records';

-- Test RLS enforcement with demo_app_user
-- This should return 0 rows because no session variable is set
SET ROLE demo_app_user;
SELECT COUNT(*) as count_without_session_var FROM user_records;

-- Set session variable and test again
SET app.current_user_id = 'persona_a';
SELECT COUNT(*) as count_with_persona_a FROM user_records;

-- Reset role
RESET ROLE;
