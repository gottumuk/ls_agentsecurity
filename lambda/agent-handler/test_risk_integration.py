"""
Unit tests for risk calculation integration in agent handler.

Tests the integration between agent-handler and risk-calculator module,
including risk profile calculation and CloudWatch metrics publication.

Requirements: 13.3
"""

import pytest
import json
from unittest.mock import Mock, patch, MagicMock
from index import (
    calculate_risk_reduction,
    publish_risk_reduction_metric
)


class TestRiskCalculationIntegration:
    """Test risk calculation integration with risk-calculator module."""
    
    def test_calculate_risk_reduction_fallback(self):
        """Test risk calculation fallback when risk calculator unavailable."""
        vulnerable_result = {
            'recordCount': 300,
            'usersAccessed': 3
        }
        
        secured_result = {
            'recordCount': 100,
            'usersAccessed': 1
        }
        
        user_id = 'test_user_123'
        
        with patch('index.RISK_CALCULATOR_ENABLED', False), \
             patch('index.publish_risk_reduction_metric') as mock_publish:
            
            result = calculate_risk_reduction(vulnerable_result, secured_result, user_id)
            
            # Verify simple calculation
            expected_reduction = ((300 - 100) / 300) * 100
            assert result['riskReductionPercentage'] == pytest.approx(expected_reduction, rel=0.01)
            assert result['vulnerableRecords'] == 300
            assert result['securedRecords'] == 100
            
            # Verify no risk profile in fallback mode
            assert 'riskProfile' not in result
            
            # Verify CloudWatch metric published
            mock_publish.assert_called_once()
    
    def test_calculate_risk_reduction_zero_vulnerable_records(self):
        """Test risk calculation with zero vulnerable records."""
        vulnerable_result = {
            'recordCount': 0,
            'usersAccessed': 0
        }
        
        secured_result = {
            'recordCount': 0,
            'usersAccessed': 0
        }
        
        user_id = 'test_user_123'
        
        with patch('index.RISK_CALCULATOR_ENABLED', False), \
             patch('index.publish_risk_reduction_metric') as mock_publish:
            
            result = calculate_risk_reduction(vulnerable_result, secured_result, user_id)
            
            # Verify zero division handled
            assert result['riskReductionPercentage'] == 0
            assert result['vulnerableRecords'] == 0
            assert result['securedRecords'] == 0


class TestRiskReductionMetricPublication:
    """Test CloudWatch metrics publication for risk reduction."""
    
    def test_publish_risk_reduction_metric_success(self):
        """Test successful publication of risk reduction metric."""
        user_id = 'test_user_123'
        risk_reduction_pct = 95.5
        
        mock_cloudwatch = MagicMock()
        
        with patch('boto3.client', return_value=mock_cloudwatch):
            publish_risk_reduction_metric(user_id, risk_reduction_pct)
            
            # Verify CloudWatch API called correctly
            mock_cloudwatch.put_metric_data.assert_called_once()
            call_args = mock_cloudwatch.put_metric_data.call_args
            
            assert call_args[1]['Namespace'] == 'ProductionAIAgentDemo'
            metric_data = call_args[1]['MetricData'][0]
            assert metric_data['MetricName'] == 'RiskReductionPercentage'
            assert metric_data['Value'] == 95.5
            assert metric_data['Unit'] == 'Percent'
            assert metric_data['Dimensions'][0]['Name'] == 'UserID'
            assert metric_data['Dimensions'][0]['Value'] == user_id
    
    def test_publish_risk_reduction_metric_error_handling(self):
        """Test error handling when CloudWatch API fails."""
        user_id = 'test_user_123'
        risk_reduction_pct = 95.5
        
        mock_cloudwatch = MagicMock()
        mock_cloudwatch.put_metric_data.side_effect = Exception("CloudWatch error")
        
        with patch('boto3.client', return_value=mock_cloudwatch):
            # Should not raise exception
            publish_risk_reduction_metric(user_id, risk_reduction_pct)
    
    def test_publish_risk_reduction_metric_zero_reduction(self):
        """Test publication with zero risk reduction."""
        user_id = 'test_user_123'
        risk_reduction_pct = 0.0
        
        mock_cloudwatch = MagicMock()
        
        with patch('boto3.client', return_value=mock_cloudwatch):
            publish_risk_reduction_metric(user_id, risk_reduction_pct)
            
            # Verify metric published even with zero value
            mock_cloudwatch.put_metric_data.assert_called_once()
            call_args = mock_cloudwatch.put_metric_data.call_args
            metric_data = call_args[1]['MetricData'][0]
            assert metric_data['Value'] == 0.0
    
    def test_publish_risk_reduction_metric_high_reduction(self):
        """Test publication with high risk reduction (>95%)."""
        user_id = 'test_user_123'
        risk_reduction_pct = 98.7
        
        mock_cloudwatch = MagicMock()
        
        with patch('boto3.client', return_value=mock_cloudwatch):
            publish_risk_reduction_metric(user_id, risk_reduction_pct)
            
            # Verify high reduction value published correctly
            mock_cloudwatch.put_metric_data.assert_called_once()
            call_args = mock_cloudwatch.put_metric_data.call_args
            metric_data = call_args[1]['MetricData'][0]
            assert metric_data['Value'] == 98.7


class TestWebSocketRiskMetricsResponse:
    """Test risk metrics included in WebSocket response."""
    
    def test_risk_metrics_response_structure_fallback(self):
        """Test risk metrics response has correct structure in fallback mode."""
        vulnerable_result = {
            'recordCount': 300,
            'usersAccessed': 3
        }
        
        secured_result = {
            'recordCount': 100,
            'usersAccessed': 1
        }
        
        user_id = 'test_user_123'
        
        with patch('index.RISK_CALCULATOR_ENABLED', False), \
             patch('index.publish_risk_reduction_metric'):
            
            result = calculate_risk_reduction(vulnerable_result, secured_result, user_id)
            
            # Verify response structure for WebSocket client
            assert 'vulnerableRecords' in result
            assert 'securedRecords' in result
            assert 'riskReductionPercentage' in result
            assert 'vulnerableUsersAccessed' in result
            assert 'securedUsersAccessed' in result
            
            # Verify values
            assert result['vulnerableRecords'] == 300
            assert result['securedRecords'] == 100
            assert result['vulnerableUsersAccessed'] == 3
            assert result['securedUsersAccessed'] == 1


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
