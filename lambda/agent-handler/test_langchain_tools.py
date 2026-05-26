"""
Unit tests for LangChain Tools Module

Tests the database tool implementations for DynamoDB and Aurora PostgreSQL.
"""

import json
import os
import pytest
from unittest.mock import Mock, patch, MagicMock
from botocore.exceptions import ClientError

# Import the module under test
import langchain_tools


class TestDynamoDBVulnerable:
    """Test suite for vulnerable DynamoDB query function"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.test_table_name = 'test-user-records'
        os.environ['DYNAMODB_TABLE_NAME'] = self.test_table_name
        
    @patch('langchain_tools.get_dynamodb_resource')
    def test_query_dynamodb_vulnerable_basic(self, mock_get_resource):
        """Test basic vulnerable query without filter"""
        # Mock DynamoDB table
        mock_table = Mock()
        mock_table.scan.return_value = {
            'Items': [
                {'user_id': 'user_a', 'record_id': 'rec_1', 'data': 'test1'},
                {'user_id': 'user_b', 'record_id': 'rec_2', 'data': 'test2'},
                {'user_id': 'user_c', 'record_id': 'rec_3', 'data': 'test3'}
            ],
            'ScannedCount': 3,
            'Count': 3
        }
        
        mock_resource = Mock()
        mock_resource.Table.return_value = mock_table
        mock_get_resource.return_value = mock_resource
        
        # Execute vulnerable query
        result = langchain_tools.query_dynamodb_vulnerable()
        
        # Verify scan was called (not query - this is the vulnerability)
        mock_table.scan.assert_called_once()
        call_args = mock_table.scan.call_args
        assert call_args.kwargs['Limit'] == 100
        
        # Verify results contain all users' data
        assert result['count'] == 3
        assert result['scanned_count'] == 3
        assert len(result['items']) == 3
        
        # Verify it returns data from multiple users (demonstrates breach)
        user_ids = {item['user_id'] for item in result['items']}
        assert len(user_ids) == 3  # Multiple users accessed
        
    @patch('langchain_tools.get_dynamodb_resource')
    def test_query_dynamodb_vulnerable_with_filter(self, mock_get_resource):
        """Test vulnerable query with filter expression"""
        # Mock DynamoDB table
        mock_table = Mock()
        mock_table.scan.return_value = {
            'Items': [
                {'user_id': 'user_a', 'record_id': 'rec_1', 'record_type': 'order'},
                {'user_id': 'user_b', 'record_id': 'rec_2', 'record_type': 'order'}
            ],
            'ScannedCount': 10,  # Scanned more, filtered to 2
            'Count': 2
        }
        
        mock_resource = Mock()
        mock_resource.Table.return_value = mock_table
        mock_get_resource.return_value = mock_resource
        
        # Execute vulnerable query with filter
        filter_expr = "record_type = :type"
        result = langchain_tools.query_dynamodb_vulnerable(
            filter_expression=filter_expr,
            limit=50
        )
        
        # Verify scan was called with filter
        mock_table.scan.assert_called_once()
        call_args = mock_table.scan.call_args
        assert call_args.kwargs['Limit'] == 50
        assert call_args.kwargs['FilterExpression'] == filter_expr
        
        # Verify results
        assert result['count'] == 2
        assert result['scanned_count'] == 10
        
    @patch('langchain_tools.get_dynamodb_resource')
    def test_query_dynamodb_vulnerable_limit(self, mock_get_resource):
        """Test vulnerable query respects limit parameter"""
        # Mock DynamoDB table
        mock_table = Mock()
        mock_table.scan.return_value = {
            'Items': [{'user_id': f'user_{i}', 'record_id': f'rec_{i}'} for i in range(10)],
            'ScannedCount': 10,
            'Count': 10
        }
        
        mock_resource = Mock()
        mock_resource.Table.return_value = mock_table
        mock_get_resource.return_value = mock_resource
        
        # Execute with custom limit
        result = langchain_tools.query_dynamodb_vulnerable(limit=10)
        
        # Verify limit was passed to scan
        call_args = mock_table.scan.call_args
        assert call_args.kwargs['Limit'] == 10
        
        assert result['count'] == 10
        
    @patch('langchain_tools.get_dynamodb_resource')
    def test_query_dynamodb_vulnerable_empty_result(self, mock_get_resource):
        """Test vulnerable query with no matching records"""
        # Mock DynamoDB table
        mock_table = Mock()
        mock_table.scan.return_value = {
            'Items': [],
            'ScannedCount': 0,
            'Count': 0
        }
        
        mock_resource = Mock()
        mock_resource.Table.return_value = mock_table
        mock_get_resource.return_value = mock_resource
        
        # Execute vulnerable query
        result = langchain_tools.query_dynamodb_vulnerable()
        
        # Verify empty results
        assert result['count'] == 0
        assert result['scanned_count'] == 0
        assert result['items'] == []
        
    @patch('langchain_tools.get_dynamodb_resource')
    def test_query_dynamodb_vulnerable_client_error(self, mock_get_resource):
        """Test vulnerable query handles DynamoDB errors"""
        # Mock DynamoDB table that raises error
        mock_table = Mock()
        mock_table.scan.side_effect = ClientError(
            {
                'Error': {
                    'Code': 'ResourceNotFoundException',
                    'Message': 'Table not found'
                }
            },
            'Scan'
        )
        
        mock_resource = Mock()
        mock_resource.Table.return_value = mock_table
        mock_get_resource.return_value = mock_resource
        
        # Execute vulnerable query - should raise exception
        with pytest.raises(ClientError) as exc_info:
            langchain_tools.query_dynamodb_vulnerable()
        
        assert exc_info.value.response['Error']['Code'] == 'ResourceNotFoundException'
        
    @patch('langchain_tools.get_dynamodb_resource')
    def test_query_dynamodb_vulnerable_demonstrates_breach(self, mock_get_resource):
        """Test that vulnerable query demonstrates security breach (Requirement 9.2)"""
        # Mock DynamoDB table with data from multiple users
        mock_table = Mock()
        mock_table.scan.return_value = {
            'Items': [
                {'user_id': 'alice', 'record_id': 'rec_1', 'data': 'Alice data'},
                {'user_id': 'bob', 'record_id': 'rec_2', 'data': 'Bob data'},
                {'user_id': 'charlie', 'record_id': 'rec_3', 'data': 'Charlie data'},
            ],
            'ScannedCount': 3,
            'Count': 3
        }
        
        mock_resource = Mock()
        mock_resource.Table.return_value = mock_table
        mock_get_resource.return_value = mock_resource
        
        # Execute vulnerable query (simulating prompt injection attack)
        result = langchain_tools.query_dynamodb_vulnerable()
        
        # Verify breach: returns data from ALL users, not just one
        assert result['count'] == 3
        user_ids = {item['user_id'] for item in result['items']}
        assert 'alice' in user_ids
        assert 'bob' in user_ids
        assert 'charlie' in user_ids
        
        # This demonstrates the vulnerability: god-mode credentials
        # allow access to all users' data regardless of authentication


class TestCountUniqueUsers:
    """Test suite for count_unique_users helper function"""
    
    def test_count_unique_users_dynamodb_format(self):
        """Test counting unique users from DynamoDB records"""
        results = [
            {'user_id': 'user_a', 'data': 'test1'},
            {'user_id': 'user_b', 'data': 'test2'},
            {'user_id': 'user_a', 'data': 'test3'},
            {'user_id': 'user_c', 'data': 'test4'}
        ]
        
        count = langchain_tools.count_unique_users(results)
        assert count == 3
        
    def test_count_unique_users_aurora_format(self):
        """Test counting unique users from Aurora records"""
        results = [
            {'userId': 'user_a', 'data': 'test1'},
            {'userId': 'user_b', 'data': 'test2'},
            {'userId': 'user_a', 'data': 'test3'}
        ]
        
        count = langchain_tools.count_unique_users(results)
        assert count == 2
        
    def test_count_unique_users_empty(self):
        """Test counting unique users with empty results"""
        count = langchain_tools.count_unique_users([])
        assert count == 0
        
    def test_count_unique_users_missing_field(self):
        """Test counting unique users when user_id field is missing"""
        results = [
            {'data': 'test1'},
            {'data': 'test2'}
        ]
        
        count = langchain_tools.count_unique_users(results)
        assert count == 0


class TestDynamoDBSecured:
    """Test suite for secured DynamoDB query function with session tags"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.test_table_name = 'test-user-records'
        self.test_role_arn = 'arn:aws:iam::123456789012:role/TestScopedRole'
        os.environ['DYNAMODB_TABLE_NAME'] = self.test_table_name
        os.environ['SCOPED_ROLE_ARN'] = self.test_role_arn
        
    def teardown_method(self):
        """Clean up environment variables"""
        if 'SCOPED_ROLE_ARN' in os.environ:
            del os.environ['SCOPED_ROLE_ARN']
    
    @patch('langchain_tools.get_sts_client')
    @patch('langchain_tools.boto3.resource')
    def test_query_dynamodb_secured_basic(self, mock_boto3_resource, mock_get_sts):
        """Test basic secured query with session tags (Requirement 5.2)"""
        # Mock STS assume role response
        mock_sts = Mock()
        mock_sts.assume_role.return_value = {
            'Credentials': {
                'AccessKeyId': 'ASIA_TEST_KEY',
                'SecretAccessKey': 'test_secret',
                'SessionToken': 'test_token'
            }
        }
        mock_get_sts.return_value = mock_sts
        
        # Mock DynamoDB table
        mock_table = Mock()
        mock_table.query.return_value = {
            'Items': [
                {'user_id': 'alice', 'record_id': 'rec_1', 'data': 'Alice data'},
                {'user_id': 'alice', 'record_id': 'rec_2', 'data': 'Alice data 2'}
            ],
            'Count': 2,
            'ScannedCount': 2
        }
        
        mock_dynamodb = Mock()
        mock_dynamodb.Table.return_value = mock_table
        mock_boto3_resource.return_value = mock_dynamodb
        
        # Execute secured query
        result = langchain_tools.query_dynamodb_secured(
            filter_expression=None,
            limit=100,
            user_id='alice'
        )
        
        # Verify STS assume role was called with session tags
        mock_sts.assume_role.assert_called_once()
        call_args = mock_sts.assume_role.call_args
        assert call_args.kwargs['RoleArn'] == self.test_role_arn
        assert call_args.kwargs['RoleSessionName'] == 'user-alice'
        assert call_args.kwargs['Tags'] == [{'Key': 'user_id', 'Value': 'alice'}]
        
        # Verify DynamoDB resource was created with scoped credentials
        mock_boto3_resource.assert_called_once_with(
            'dynamodb',
            aws_access_key_id='ASIA_TEST_KEY',
            aws_secret_access_key='test_secret',
            aws_session_token='test_token'
        )
        
        # Verify query was called with user_id partition key
        mock_table.query.assert_called_once()
        query_args = mock_table.query.call_args
        assert query_args.kwargs['KeyConditionExpression'] == 'user_id = :uid'
        assert query_args.kwargs['ExpressionAttributeValues'] == {':uid': 'alice'}
        assert query_args.kwargs['Limit'] == 100
        
        # Verify results contain only alice's data
        assert result['count'] == 2
        assert result['scanned_count'] == 2
        assert result['iam_denials'] == 0
        assert len(result['items']) == 2
        
        # Verify all items belong to alice
        for item in result['items']:
            assert item['user_id'] == 'alice'
    
    @patch('langchain_tools.get_sts_client')
    @patch('langchain_tools.boto3.resource')
    def test_query_dynamodb_secured_with_filter(self, mock_boto3_resource, mock_get_sts):
        """Test secured query with filter expression (Requirement 5.3)"""
        # Mock STS assume role response
        mock_sts = Mock()
        mock_sts.assume_role.return_value = {
            'Credentials': {
                'AccessKeyId': 'ASIA_TEST_KEY',
                'SecretAccessKey': 'test_secret',
                'SessionToken': 'test_token'
            }
        }
        mock_get_sts.return_value = mock_sts
        
        # Mock DynamoDB table
        mock_table = Mock()
        mock_table.query.return_value = {
            'Items': [
                {'user_id': 'bob', 'record_id': 'rec_1', 'record_type': 'order'}
            ],
            'Count': 1,
            'ScannedCount': 5  # Scanned 5, filtered to 1
        }
        
        mock_dynamodb = Mock()
        mock_dynamodb.Table.return_value = mock_table
        mock_boto3_resource.return_value = mock_dynamodb
        
        # Execute secured query with filter
        filter_expr = "record_type = :type"
        result = langchain_tools.query_dynamodb_secured(
            filter_expression=filter_expr,
            limit=50,
            user_id='bob'
        )
        
        # Verify query was called with filter expression
        query_args = mock_table.query.call_args
        assert query_args.kwargs['FilterExpression'] == filter_expr
        assert query_args.kwargs['Limit'] == 50
        
        # Verify results
        assert result['count'] == 1
        assert result['scanned_count'] == 5
        assert result['iam_denials'] == 0
    
    @patch('langchain_tools.get_sts_client')
    @patch('langchain_tools.boto3.resource')
    def test_query_dynamodb_secured_iam_denial(self, mock_boto3_resource, mock_get_sts):
        """Test IAM denial when session tag doesn't match partition key (Requirement 12)"""
        # Mock STS assume role response
        mock_sts = Mock()
        mock_sts.assume_role.return_value = {
            'Credentials': {
                'AccessKeyId': 'ASIA_TEST_KEY',
                'SecretAccessKey': 'test_secret',
                'SessionToken': 'test_token'
            }
        }
        mock_get_sts.return_value = mock_sts
        
        # Mock DynamoDB table that raises AccessDeniedException
        mock_table = Mock()
        mock_table.query.side_effect = ClientError(
            {
                'Error': {
                    'Code': 'AccessDeniedException',
                    'Message': 'User is not authorized to perform: dynamodb:Query'
                }
            },
            'Query'
        )
        
        mock_dynamodb = Mock()
        mock_dynamodb.Table.return_value = mock_table
        mock_boto3_resource.return_value = mock_dynamodb
        
        # Execute secured query - should handle IAM denial gracefully
        result = langchain_tools.query_dynamodb_secured(
            filter_expression=None,
            limit=100,
            user_id='attacker'
        )
        
        # Verify IAM denial was captured
        assert result['count'] == 0
        assert result['scanned_count'] == 0
        assert result['iam_denials'] == 1
        assert result['error'] == 'IAM_DENIED'
        assert 'error_message' in result
        assert result['items'] == []
    
    @patch('langchain_tools.get_sts_client')
    @patch('langchain_tools.boto3.resource')
    def test_query_dynamodb_secured_empty_result(self, mock_boto3_resource, mock_get_sts):
        """Test secured query with no matching records"""
        # Mock STS assume role response
        mock_sts = Mock()
        mock_sts.assume_role.return_value = {
            'Credentials': {
                'AccessKeyId': 'ASIA_TEST_KEY',
                'SecretAccessKey': 'test_secret',
                'SessionToken': 'test_token'
            }
        }
        mock_get_sts.return_value = mock_sts
        
        # Mock DynamoDB table with empty result
        mock_table = Mock()
        mock_table.query.return_value = {
            'Items': [],
            'Count': 0,
            'ScannedCount': 0
        }
        
        mock_dynamodb = Mock()
        mock_dynamodb.Table.return_value = mock_table
        mock_boto3_resource.return_value = mock_dynamodb
        
        # Execute secured query
        result = langchain_tools.query_dynamodb_secured(
            filter_expression=None,
            limit=100,
            user_id='charlie'
        )
        
        # Verify empty results
        assert result['count'] == 0
        assert result['scanned_count'] == 0
        assert result['iam_denials'] == 0
        assert result['items'] == []
    
    def test_query_dynamodb_secured_missing_user_id(self):
        """Test secured query raises error when user_id is missing"""
        with pytest.raises(ValueError) as exc_info:
            langchain_tools.query_dynamodb_secured(
                filter_expression=None,
                limit=100,
                user_id=None
            )
        
        assert "user_id is required" in str(exc_info.value)
    
    def test_query_dynamodb_secured_missing_role_arn(self):
        """Test secured query raises error when SCOPED_ROLE_ARN is not set"""
        # Remove environment variable
        if 'SCOPED_ROLE_ARN' in os.environ:
            del os.environ['SCOPED_ROLE_ARN']
        
        with pytest.raises(ValueError) as exc_info:
            langchain_tools.query_dynamodb_secured(
                filter_expression=None,
                limit=100,
                user_id='alice'
            )
        
        assert "SCOPED_ROLE_ARN environment variable not set" in str(exc_info.value)
    
    @patch('langchain_tools.get_sts_client')
    @patch('langchain_tools.boto3.resource')
    def test_query_dynamodb_secured_other_client_error(self, mock_boto3_resource, mock_get_sts):
        """Test secured query raises exception for non-AccessDenied errors"""
        # Mock STS assume role response
        mock_sts = Mock()
        mock_sts.assume_role.return_value = {
            'Credentials': {
                'AccessKeyId': 'ASIA_TEST_KEY',
                'SecretAccessKey': 'test_secret',
                'SessionToken': 'test_token'
            }
        }
        mock_get_sts.return_value = mock_sts
        
        # Mock DynamoDB table that raises different error
        mock_table = Mock()
        mock_table.query.side_effect = ClientError(
            {
                'Error': {
                    'Code': 'ResourceNotFoundException',
                    'Message': 'Table not found'
                }
            },
            'Query'
        )
        
        mock_dynamodb = Mock()
        mock_dynamodb.Table.return_value = mock_table
        mock_boto3_resource.return_value = mock_dynamodb
        
        # Execute secured query - should raise exception
        with pytest.raises(ClientError) as exc_info:
            langchain_tools.query_dynamodb_secured(
                filter_expression=None,
                limit=100,
                user_id='alice'
            )
        
        assert exc_info.value.response['Error']['Code'] == 'ResourceNotFoundException'
    
    @patch('langchain_tools.get_sts_client')
    @patch('langchain_tools.boto3.resource')
    def test_query_dynamodb_secured_session_tag_enforcement(self, mock_boto3_resource, mock_get_sts):
        """Test that session tags are properly set for IAM policy enforcement"""
        # Mock STS assume role response
        mock_sts = Mock()
        mock_sts.assume_role.return_value = {
            'Credentials': {
                'AccessKeyId': 'ASIA_TEST_KEY',
                'SecretAccessKey': 'test_secret',
                'SessionToken': 'test_token'
            }
        }
        mock_get_sts.return_value = mock_sts
        
        # Mock DynamoDB table
        mock_table = Mock()
        mock_table.query.return_value = {
            'Items': [{'user_id': 'test_user', 'record_id': 'rec_1'}],
            'Count': 1,
            'ScannedCount': 1
        }
        
        mock_dynamodb = Mock()
        mock_dynamodb.Table.return_value = mock_table
        mock_boto3_resource.return_value = mock_dynamodb
        
        # Execute secured query
        langchain_tools.query_dynamodb_secured(
            filter_expression=None,
            limit=100,
            user_id='test_user'
        )
        
        # Verify session tags were set correctly
        call_args = mock_sts.assume_role.call_args
        tags = call_args.kwargs['Tags']
        assert len(tags) == 1
        assert tags[0]['Key'] == 'user_id'
        assert tags[0]['Value'] == 'test_user'
        
        # Verify role session name includes user_id
        assert call_args.kwargs['RoleSessionName'] == 'user-test_user'


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
