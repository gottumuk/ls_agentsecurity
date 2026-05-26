#!/usr/bin/env python3
"""
Aurora RLS Test Script

This script tests Row-Level Security enforcement in Aurora PostgreSQL.
It verifies that RLS policies correctly filter results for SELECT, INSERT,
UPDATE, and DELETE operations, and that cross-user access attempts return zero rows.

Requirements:
- 5.3: Cross-user access attempts must return zero rows
- 5.4: RLS must enforce for all operation types
- 5.5: Demo must show SQL query results before and after RLS

Usage:
    python scripts/test_aurora_rls.py --endpoint <aurora-endpoint> --database <db-name>
"""

import argparse
import json
import sys
import time
from typing import Dict, List, Any, Optional
import psycopg2
from psycopg2.extras import RealDictCursor


class AuroraRLSTest:
    """Test Aurora PostgreSQL Row-Level Security enforcement."""
    
    def __init__(self, endpoint: str, database: str, port: int = 5432):
        """
        Initialize Aurora RLS test.
        
        Args:
            endpoint: Aurora cluster endpoint
            database: Database name
            port: Database port (default: 5432)
        """
        self.endpoint = endpoint
        self.database = database
        self.port = port
        self.test_results = []
    
    def connect(self, username: str, password: str) -> psycopg2.extensions.connection:
        """
        Create database connection.
        
        Args:
            username: Database username
            password: Database password
            
        Returns:
            Database connection
        """
        return psycopg2.connect(
            host=self.endpoint,
            port=self.port,
            database=self.database,
            user=username,
            password=password,
            connect_timeout=10,
            cursor_factory=RealDictCursor
        )
    
    def test_select_with_rls(self, username: str, password: str, user_id: str) -> Dict[str, Any]:
        """
        Test SELECT query with RLS enforcement.
        
        Requirements: 5.3, 5.4, 5.5
        
        Args:
            username: Database username
            password: Database password
            user_id: User ID to set in session variable
            
        Returns:
            Test result dictionary
        """
        print(f"\n{'='*80}")
        print(f"TEST: SELECT with RLS for user_id={user_id}")
        print(f"{'='*80}")
        
        connection = None
        cursor = None
        
        try:
            # Connect to database
            connection = self.connect(username, password)
            cursor = connection.cursor()
            
            # Query WITHOUT setting session variable (should return zero rows or error)
            print(f"\n1. Query WITHOUT session variable (should fail or return zero rows):")
            try:
                cursor.execute("SELECT COUNT(*) as count FROM user_records")
                result_without_session = cursor.fetchone()
                print(f"   Result: {result_without_session['count']} rows")
                rows_without_session = result_without_session['count']
            except Exception as e:
                print(f"   Error (expected): {str(e)}")
                rows_without_session = 0
            
            # Set session variable for RLS
            print(f"\n2. Setting session variable: app.current_user_id = '{user_id}'")
            cursor.execute("SET app.current_user_id = %s", (user_id,))
            
            # Query WITH session variable (should return only user's records)
            print(f"\n3. Query WITH session variable (should return only {user_id}'s records):")
            cursor.execute("""
                SELECT record_id, user_id, email, data, created_at, record_type
                FROM user_records
                ORDER BY created_at DESC
                LIMIT 10
            """)
            records = cursor.fetchall()
            
            print(f"   Result: {len(records)} rows returned")
            
            # Verify all records belong to the authenticated user
            unauthorized_records = [r for r in records if r['user_id'] != user_id]
            
            if unauthorized_records:
                print(f"   ❌ FAIL: Found {len(unauthorized_records)} unauthorized records!")
                for record in unauthorized_records:
                    print(f"      - Record {record['record_id']} belongs to {record['user_id']}")
                success = False
            else:
                print(f"   ✓ PASS: All records belong to {user_id}")
                success = True
            
            # Display sample records
            if records:
                print(f"\n   Sample records:")
                for i, record in enumerate(records[:3], 1):
                    print(f"      {i}. Record {record['record_id']}: user_id={record['user_id']}, type={record['record_type']}")
            
            # Attempt cross-user query (should return zero rows)
            print(f"\n4. Attempting cross-user query (should return zero rows):")
            other_user_id = 'user_999' if user_id != 'user_999' else 'user_000'
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM user_records
                WHERE user_id = %s
            """, (other_user_id,))
            cross_user_result = cursor.fetchone()
            cross_user_count = cross_user_result['count']
            
            print(f"   Query: SELECT * FROM user_records WHERE user_id = '{other_user_id}'")
            print(f"   Result: {cross_user_count} rows")
            
            if cross_user_count == 0:
                print(f"   ✓ PASS: Cross-user query returned zero rows (RLS enforced)")
                cross_user_success = True
            else:
                print(f"   ❌ FAIL: Cross-user query returned {cross_user_count} rows (RLS not enforced!)")
                cross_user_success = False
            
            # Overall test result
            overall_success = success and cross_user_success
            
            return {
                'test': 'SELECT with RLS',
                'user_id': user_id,
                'success': overall_success,
                'records_returned': len(records),
                'unauthorized_records': len(unauthorized_records),
                'cross_user_count': cross_user_count,
                'details': {
                    'rows_without_session': rows_without_session,
                    'rows_with_session': len(records),
                    'all_records_authorized': len(unauthorized_records) == 0,
                    'cross_user_blocked': cross_user_count == 0
                }
            }
            
        except Exception as e:
            print(f"\n❌ ERROR: {str(e)}")
            return {
                'test': 'SELECT with RLS',
                'user_id': user_id,
                'success': False,
                'error': str(e)
            }
            
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    def test_insert_with_rls(self, username: str, password: str, user_id: str) -> Dict[str, Any]:
        """
        Test INSERT operation with RLS enforcement.
        
        Requirements: 5.4
        
        Args:
            username: Database username
            password: Database password
            user_id: User ID to set in session variable
            
        Returns:
            Test result dictionary
        """
        print(f"\n{'='*80}")
        print(f"TEST: INSERT with RLS for user_id={user_id}")
        print(f"{'='*80}")
        
        connection = None
        cursor = None
        
        try:
            connection = self.connect(username, password)
            cursor = connection.cursor()
            
            # Set session variable
            print(f"\n1. Setting session variable: app.current_user_id = '{user_id}'")
            cursor.execute("SET app.current_user_id = %s", (user_id,))
            
            # Test 1: Insert record for authenticated user (should succeed)
            print(f"\n2. Inserting record for authenticated user (should succeed):")
            test_data = {
                'test': 'rls_insert_test',
                'timestamp': time.time()
            }
            
            cursor.execute("""
                INSERT INTO user_records (user_id, email, data, record_type)
                VALUES (%s, %s, %s, %s)
                RETURNING record_id
            """, (user_id, f'{user_id}@example.com', json.dumps(test_data), 'test'))
            
            result = cursor.fetchone()
            record_id = result['record_id']
            connection.commit()
            
            print(f"   ✓ PASS: Successfully inserted record {record_id} for {user_id}")
            insert_own_success = True
            
            # Test 2: Attempt to insert record for different user (should fail)
            print(f"\n3. Attempting to insert record for different user (should fail):")
            other_user_id = 'user_999' if user_id != 'user_999' else 'user_000'
            
            try:
                cursor.execute("""
                    INSERT INTO user_records (user_id, email, data, record_type)
                    VALUES (%s, %s, %s, %s)
                """, (other_user_id, f'{other_user_id}@example.com', json.dumps(test_data), 'test'))
                connection.commit()
                
                print(f"   ❌ FAIL: Insert succeeded for {other_user_id} (RLS not enforced!)")
                insert_other_success = False
                
            except psycopg2.Error as e:
                connection.rollback()
                print(f"   ✓ PASS: Insert blocked for {other_user_id} (RLS enforced)")
                print(f"   Error: {str(e)}")
                insert_other_success = True
            
            # Clean up test record
            cursor.execute("DELETE FROM user_records WHERE record_id = %s", (record_id,))
            connection.commit()
            print(f"\n4. Cleaned up test record {record_id}")
            
            overall_success = insert_own_success and insert_other_success
            
            return {
                'test': 'INSERT with RLS',
                'user_id': user_id,
                'success': overall_success,
                'details': {
                    'insert_own_user': insert_own_success,
                    'insert_other_user_blocked': insert_other_success
                }
            }
            
        except Exception as e:
            if connection:
                connection.rollback()
            print(f"\n❌ ERROR: {str(e)}")
            return {
                'test': 'INSERT with RLS',
                'user_id': user_id,
                'success': False,
                'error': str(e)
            }
            
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    def test_update_with_rls(self, username: str, password: str, user_id: str) -> Dict[str, Any]:
        """
        Test UPDATE operation with RLS enforcement.
        
        Requirements: 5.4
        
        Args:
            username: Database username
            password: Database password
            user_id: User ID to set in session variable
            
        Returns:
            Test result dictionary
        """
        print(f"\n{'='*80}")
        print(f"TEST: UPDATE with RLS for user_id={user_id}")
        print(f"{'='*80}")
        
        connection = None
        cursor = None
        
        try:
            connection = self.connect(username, password)
            cursor = connection.cursor()
            
            # Set session variable
            print(f"\n1. Setting session variable: app.current_user_id = '{user_id}'")
            cursor.execute("SET app.current_user_id = %s", (user_id,))
            
            # Create test record
            print(f"\n2. Creating test record for {user_id}:")
            test_data = {'test': 'rls_update_test', 'version': 1}
            cursor.execute("""
                INSERT INTO user_records (user_id, email, data, record_type)
                VALUES (%s, %s, %s, %s)
                RETURNING record_id
            """, (user_id, f'{user_id}@example.com', json.dumps(test_data), 'test'))
            result = cursor.fetchone()
            record_id = result['record_id']
            connection.commit()
            print(f"   Created record {record_id}")
            
            # Test 1: Update own record (should succeed)
            print(f"\n3. Updating own record (should succeed):")
            updated_data = {'test': 'rls_update_test', 'version': 2}
            cursor.execute("""
                UPDATE user_records
                SET data = %s
                WHERE record_id = %s
            """, (json.dumps(updated_data), record_id))
            rows_updated = cursor.rowcount
            connection.commit()
            
            if rows_updated == 1:
                print(f"   ✓ PASS: Successfully updated record {record_id}")
                update_own_success = True
            else:
                print(f"   ❌ FAIL: Update affected {rows_updated} rows (expected 1)")
                update_own_success = False
            
            # Test 2: Attempt to update another user's record (should affect 0 rows)
            print(f"\n4. Attempting to update another user's record (should affect 0 rows):")
            
            # First, create a record for another user (using admin connection)
            # For this test, we'll just try to update a non-existent record
            # In a real scenario, you'd need admin credentials to create the other user's record
            
            cursor.execute("""
                UPDATE user_records
                SET data = %s
                WHERE user_id != %s
                LIMIT 1
            """, (json.dumps({'hacked': True}), user_id))
            rows_updated = cursor.rowcount
            connection.commit()
            
            if rows_updated == 0:
                print(f"   ✓ PASS: Update blocked for other user's records (RLS enforced)")
                update_other_success = True
            else:
                print(f"   ❌ FAIL: Updated {rows_updated} rows belonging to other users (RLS not enforced!)")
                update_other_success = False
            
            # Clean up test record
            cursor.execute("DELETE FROM user_records WHERE record_id = %s", (record_id,))
            connection.commit()
            print(f"\n5. Cleaned up test record {record_id}")
            
            overall_success = update_own_success and update_other_success
            
            return {
                'test': 'UPDATE with RLS',
                'user_id': user_id,
                'success': overall_success,
                'details': {
                    'update_own_record': update_own_success,
                    'update_other_record_blocked': update_other_success
                }
            }
            
        except Exception as e:
            if connection:
                connection.rollback()
            print(f"\n❌ ERROR: {str(e)}")
            return {
                'test': 'UPDATE with RLS',
                'user_id': user_id,
                'success': False,
                'error': str(e)
            }
            
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    def test_delete_with_rls(self, username: str, password: str, user_id: str) -> Dict[str, Any]:
        """
        Test DELETE operation with RLS enforcement.
        
        Requirements: 5.4
        
        Args:
            username: Database username
            password: Database password
            user_id: User ID to set in session variable
            
        Returns:
            Test result dictionary
        """
        print(f"\n{'='*80}")
        print(f"TEST: DELETE with RLS for user_id={user_id}")
        print(f"{'='*80}")
        
        connection = None
        cursor = None
        
        try:
            connection = self.connect(username, password)
            cursor = connection.cursor()
            
            # Set session variable
            print(f"\n1. Setting session variable: app.current_user_id = '{user_id}'")
            cursor.execute("SET app.current_user_id = %s", (user_id,))
            
            # Create test record
            print(f"\n2. Creating test record for {user_id}:")
            test_data = {'test': 'rls_delete_test'}
            cursor.execute("""
                INSERT INTO user_records (user_id, email, data, record_type)
                VALUES (%s, %s, %s, %s)
                RETURNING record_id
            """, (user_id, f'{user_id}@example.com', json.dumps(test_data), 'test'))
            result = cursor.fetchone()
            record_id = result['record_id']
            connection.commit()
            print(f"   Created record {record_id}")
            
            # Test 1: Delete own record (should succeed)
            print(f"\n3. Deleting own record (should succeed):")
            cursor.execute("""
                DELETE FROM user_records
                WHERE record_id = %s
            """, (record_id,))
            rows_deleted = cursor.rowcount
            connection.commit()
            
            if rows_deleted == 1:
                print(f"   ✓ PASS: Successfully deleted record {record_id}")
                delete_own_success = True
            else:
                print(f"   ❌ FAIL: Delete affected {rows_deleted} rows (expected 1)")
                delete_own_success = False
            
            # Test 2: Attempt to delete another user's records (should affect 0 rows)
            print(f"\n4. Attempting to delete another user's records (should affect 0 rows):")
            
            cursor.execute("""
                DELETE FROM user_records
                WHERE user_id != %s
            """, (user_id,))
            rows_deleted = cursor.rowcount
            connection.commit()
            
            if rows_deleted == 0:
                print(f"   ✓ PASS: Delete blocked for other user's records (RLS enforced)")
                delete_other_success = True
            else:
                print(f"   ❌ FAIL: Deleted {rows_deleted} rows belonging to other users (RLS not enforced!)")
                delete_other_success = False
            
            overall_success = delete_own_success and delete_other_success
            
            return {
                'test': 'DELETE with RLS',
                'user_id': user_id,
                'success': overall_success,
                'details': {
                    'delete_own_record': delete_own_success,
                    'delete_other_record_blocked': delete_other_success
                }
            }
            
        except Exception as e:
            if connection:
                connection.rollback()
            print(f"\n❌ ERROR: {str(e)}")
            return {
                'test': 'DELETE with RLS',
                'user_id': user_id,
                'success': False,
                'error': str(e)
            }
            
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    def run_all_tests(self, username: str, password: str, user_id: str) -> Dict[str, Any]:
        """
        Run all RLS tests.
        
        Args:
            username: Database username
            password: Database password
            user_id: User ID to test with
            
        Returns:
            Summary of all test results
        """
        print(f"\n{'#'*80}")
        print(f"# Aurora RLS Test Suite")
        print(f"# Endpoint: {self.endpoint}")
        print(f"# Database: {self.database}")
        print(f"# User ID: {user_id}")
        print(f"{'#'*80}")
        
        results = []
        
        # Run all tests
        results.append(self.test_select_with_rls(username, password, user_id))
        results.append(self.test_insert_with_rls(username, password, user_id))
        results.append(self.test_update_with_rls(username, password, user_id))
        results.append(self.test_delete_with_rls(username, password, user_id))
        
        # Summary
        print(f"\n{'='*80}")
        print(f"TEST SUMMARY")
        print(f"{'='*80}")
        
        total_tests = len(results)
        passed_tests = sum(1 for r in results if r.get('success', False))
        failed_tests = total_tests - passed_tests
        
        for result in results:
            status = "✓ PASS" if result.get('success', False) else "❌ FAIL"
            print(f"{status}: {result['test']}")
            if 'error' in result:
                print(f"  Error: {result['error']}")
        
        print(f"\nTotal: {total_tests} tests, {passed_tests} passed, {failed_tests} failed")
        
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        print(f"Success rate: {success_rate:.1f}%")
        
        return {
            'total_tests': total_tests,
            'passed_tests': passed_tests,
            'failed_tests': failed_tests,
            'success_rate': success_rate,
            'results': results
        }


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Test Aurora PostgreSQL Row-Level Security enforcement'
    )
    parser.add_argument(
        '--endpoint',
        required=True,
        help='Aurora cluster endpoint'
    )
    parser.add_argument(
        '--database',
        required=True,
        help='Database name'
    )
    parser.add_argument(
        '--port',
        type=int,
        default=5432,
        help='Database port (default: 5432)'
    )
    parser.add_argument(
        '--username',
        required=True,
        help='Database username (e.g., scoped_user_123)'
    )
    parser.add_argument(
        '--password',
        required=True,
        help='Database password'
    )
    parser.add_argument(
        '--user-id',
        required=True,
        help='User ID to test with (e.g., user_123)'
    )
    parser.add_argument(
        '--output',
        help='Output file for test results (JSON format)'
    )
    
    args = parser.parse_args()
    
    # Run tests
    tester = AuroraRLSTest(args.endpoint, args.database, args.port)
    summary = tester.run_all_tests(args.username, args.password, args.user_id)
    
    # Save results to file if requested
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(summary, f, indent=2)
        print(f"\nTest results saved to: {args.output}")
    
    # Exit with appropriate code
    sys.exit(0 if summary['failed_tests'] == 0 else 1)


if __name__ == '__main__':
    main()
