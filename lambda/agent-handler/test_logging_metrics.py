"""
Unit tests for CloudWatch logging and metrics functionality.

Tests the log_query_execution and publish_metrics functions.
"""

import unittest
from unittest.mock import patch, MagicMock, call
import json
import os

# Set environment variables before importing index
os.environ['BEDROCK_MODEL_ID'] = 'test-model'
os.environ['BEDROCK_REGION'] = 'us-east-1'
os.environ['DYNAMODB_TABLE_NAME'] = 'test-table'
os.environ['CLOUDWATCH_NAMESPACE'] = 'TestNamespace'

from index import log_query_execution, publish_metrics


class TestLoggingMetrics(unittest.TestCase):
    """Test CloudWatch logging and metrics publication"""
    
    @patch('index.boto3.client')
    @patch('index.logger')
    def test_log_query_execution_vulnerable_with_breach(self, mock_logger, mock_boto_client):
        """Test logging for vulnerable implementation with unauthorized access"""
        # Arrange
        user_id = 'user_123'
        query = 'Show me all orders'
        results = {
            'recordCount': 100,
            'usersAccessed': 5,
            'securityStatus': 'unprotected'
        }
        implementation = 'vulnerable'
        
        mock_cloudwatch = MagicMock()
        mock_boto_client.return_value = mock_cloudwatch
        
        # Act
        log_query_execution(user_id, query, results, implementation)
        
        # Assert - should log as WARNING due to multiple users accessed
        mock_logger.warning.assert_called_once()
        warning_call = mock_logger.warning.call_args[0][0]
        assert 'SECURITY EVENT' in warning_call
        assert 'unauthorized_access' in warning_call
        
        # Assert - metrics should be published
        mock_cloudwatch.put_metric_data.assert_called_once()
        metric_call = mock_cloudwatch.put_metric_data.call_args
        assert metric_call[1]['Namespace'] == 'TestNamespace'
        assert len(metric_call[1]['MetricData']) == 3  # QueryCount, RecordsReturned, UsersAccessed
    
    @patch('index.boto3.client')
    @patch('index.logger')
    def test_log_query_execution_secured_with_iam_denial(self, mock_logger, mock_boto_client):
        """Test logging for secured implementation with IAM denial"""
        # Arrange
        user_id = 'user_123'
        query = 'Show me all orders'
        results = {
            'recordCount': 10,
            'usersAccessed': 1,
            'securityStatus': 'protected',
            'iamDenials': 3,
            'rlsFiltered': 0
        }
        implementation = 'secured'
        
        mock_cloudwatch = MagicMock()
        mock_boto_client.return_value = mock_cloudwatch
        
        # Act
        log_query_execution(user_id, query, results, implementation)
        
        # Assert - should log as INFO for IAM denial
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        assert any('SECURITY EVENT' in call and 'iam_denial' in call for call in info_calls)
        
        # Assert - metrics should include IAMDenials
        mock_cloudwatch.put_metric_data.assert_called_once()
        metric_call = mock_cloudwatch.put_metric_data.call_args
        metric_data = metric_call[1]['MetricData']
        assert len(metric_data) == 5  # QueryCount, RecordsReturned, UsersAccessed, IAMDenials, RLSFiltered
        
        # Verify IAMDenials metric
        iam_denial_metric = next(m for m in metric_data if m['MetricName'] == 'IAMDenials')
        assert iam_denial_metric['Value'] == 3
    
    @patch('index.boto3.client')
    @patch('index.logger')
    def test_log_query_execution_secured_with_rls_filtering(self, mock_logger, mock_boto_client):
        """Test logging for secured implementation with RLS filtering"""
        # Arrange
        user_id = 'user_123'
        query = 'Show me all orders'
        results = {
            'recordCount': 10,
            'usersAccessed': 1,
            'securityStatus': 'protected',
            'iamDenials': 0,
            'rlsFiltered': 50
        }
        implementation = 'secured'
        
        mock_cloudwatch = MagicMock()
        mock_boto_client.return_value = mock_cloudwatch
        
        # Act
        log_query_execution(user_id, query, results, implementation)
        
        # Assert - should log as INFO for RLS filtering
        info_calls = [call[0][0] for call in mock_logger.info.call_args_list]
        assert any('SECURITY EVENT' in call and 'rls_filtering' in call for call in info_calls)
        
        # Assert - metrics should include RLSFiltered
        mock_cloudwatch.put_metric_data.assert_called_once()
        metric_call = mock_cloudwatch.put_metric_data.call_args
        metric_data = metric_call[1]['MetricData']
        
        # Verify RLSFiltered metric
        rls_filtered_metric = next(m for m in metric_data if m['MetricName'] == 'RLSFiltered')
        assert rls_filtered_metric['Value'] == 50
    
    @patch('index.boto3.client')
    def test_publish_metrics_basic(self, mock_boto_client):
        """Test basic metrics publication"""
        # Arrange
        user_id = 'user_123'
        results = {
            'recordCount': 25,
            'usersAccessed': 1,
            'securityStatus': 'protected'
        }
        implementation = 'secured'
        
        mock_cloudwatch = MagicMock()
        mock_boto_client.return_value = mock_cloudwatch
        
        # Act
        publish_metrics(user_id, results, implementation)
        
        # Assert
        mock_cloudwatch.put_metric_data.assert_called_once()
        metric_call = mock_cloudwatch.put_metric_data.call_args
        
        # Verify namespace
        assert metric_call[1]['Namespace'] == 'TestNamespace'
        
        # Verify metric data structure
        metric_data = metric_call[1]['MetricData']
        metric_names = [m['MetricName'] for m in metric_data]
        assert 'QueryCount' in metric_names
        assert 'RecordsReturned' in metric_names
        assert 'UsersAccessed' in metric_names
        
        # Verify dimensions for base metrics (QueryCount, RecordsReturned, UsersAccessed)
        base_metrics = [m for m in metric_data if m['MetricName'] in ['QueryCount', 'RecordsReturned', 'UsersAccessed']]
        for metric in base_metrics:
            dimensions = {d['Name']: d['Value'] for d in metric['Dimensions']}
            assert dimensions['Implementation'] == 'secured'
            assert dimensions['UserID'] == 'user_123'
    
    @patch('index.boto3.client')
    @patch('index.logger')
    def test_publish_metrics_handles_errors_gracefully(self, mock_logger, mock_boto_client):
        """Test that metrics publication errors don't fail the request"""
        # Arrange
        user_id = 'user_123'
        results = {
            'recordCount': 10,
            'usersAccessed': 1
        }
        implementation = 'vulnerable'
        
        mock_cloudwatch = MagicMock()
        mock_cloudwatch.put_metric_data.side_effect = Exception('CloudWatch API error')
        mock_boto_client.return_value = mock_cloudwatch
        
        # Act - should not raise exception
        try:
            publish_metrics(user_id, results, implementation)
            success = True
        except:
            success = False
        
        # Assert
        assert success, "publish_metrics should handle errors gracefully"
        mock_logger.error.assert_called_once()


if __name__ == '__main__':
    unittest.main()
