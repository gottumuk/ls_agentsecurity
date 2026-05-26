"""
Unit tests for risk calculator module.

Tests the calculate_risk_profile() function and helper functions.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from index import (
    calculate_risk_profile,
    calculate_dynamodb_risk,
    calculate_aurora_risk,
    calculate_combined_risk,
    count_dynamodb_total_records,
    count_dynamodb_user_records
)


class TestRiskCalculator:
    """Test suite for risk calculator functions."""
    
    def test_calculate_combined_risk_equal_distribution(self):
        """Test combined risk calculation with equal record distribution."""
        # Setup: 100 records per database, user has 33 in each
        dynamodb_risk = {
            'total_records': 100,
            'vulnerable_accessible': 100,
            'secured_accessible': 33,
            'vulnerable_exposure_pct': 100.0,
            'secured_exposure_pct': 33.0,
            'risk_reduction_pct': 67.0
        }
        
        aurora_risk = {
            'total_records': 100,
            'vulnerable_accessible': 100,
            'secured_accessible': 33,
            'vulnerable_exposure_pct': 100.0,
            'secured_exposure_pct': 33.0,
            'risk_reduction_pct': 67.0
        }
        
        # Execute
        result = calculate_combined_risk(dynamodb_risk, aurora_risk)
        
        # Verify
        assert result['total_records'] == 200
        assert result['vulnerable_accessible'] == 200
        assert result['secured_accessible'] == 66
        assert result['vulnerable_exposure_pct'] == 100.0
        assert result['secured_exposure_pct'] == 33.0
        assert result['risk_reduction_pct'] == 67.0
    
    def test_calculate_combined_risk_unequal_distribution(self):
        """Test combined risk calculation with unequal record distribution."""
        # Setup: Different record counts per database
        dynamodb_risk = {
            'total_records': 300,
            'vulnerable_accessible': 300,
            'secured_accessible': 100,
            'vulnerable_exposure_pct': 100.0,
            'secured_exposure_pct': 33.33,
            'risk_reduction_pct': 66.67
        }
        
        aurora_risk = {
            'total_records': 150,
            'vulnerable_accessible': 150,
            'secured_accessible': 50,
            'vulnerable_exposure_pct': 100.0,
            'secured_exposure_pct': 33.33,
            'risk_reduction_pct': 66.67
        }
        
        # Execute
        result = calculate_combined_risk(dynamodb_risk, aurora_risk)
        
        # Verify
        assert result['total_records'] == 450
        assert result['vulnerable_accessible'] == 450
        assert result['secured_accessible'] == 150
        assert result['vulnerable_exposure_pct'] == 100.0
        assert result['secured_exposure_pct'] == pytest.approx(33.33, rel=0.01)
        assert result['risk_reduction_pct'] == pytest.approx(66.67, rel=0.01)
    
    def test_calculate_combined_risk_zero_records(self):
        """Test combined risk calculation with zero records."""
        # Setup: Empty databases
        dynamodb_risk = {
            'total_records': 0,
            'vulnerable_accessible': 0,
            'secured_accessible': 0,
            'vulnerable_exposure_pct': 0.0,
            'secured_exposure_pct': 0.0,
            'risk_reduction_pct': 0.0
        }
        
        aurora_risk = {
            'total_records': 0,
            'vulnerable_accessible': 0,
            'secured_accessible': 0,
            'vulnerable_exposure_pct': 0.0,
            'secured_exposure_pct': 0.0,
            'risk_reduction_pct': 0.0
        }
        
        # Execute
        result = calculate_combined_risk(dynamodb_risk, aurora_risk)
        
        # Verify - should handle division by zero gracefully
        assert result['total_records'] == 0
        assert result['vulnerable_accessible'] == 0
        assert result['secured_accessible'] == 0
        assert result['vulnerable_exposure_pct'] == 0.0
        assert result['secured_exposure_pct'] == 0.0
        assert result['risk_reduction_pct'] == 0.0
    
    @patch('index.get_dynamodb_resource')
    def test_count_dynamodb_total_records_single_page(self, mock_get_dynamodb):
        """Test counting DynamoDB records with single page response."""
        # Setup mock
        mock_table = Mock()
        mock_table.scan.return_value = {
            'Count': 150,
            'ScannedCount': 150
        }
        
        # Execute
        count = count_dynamodb_total_records(mock_table)
        
        # Verify
        assert count == 150
        mock_table.scan.assert_called_once_with(Select='COUNT')
    
    @patch('index.get_dynamodb_resource')
    def test_count_dynamodb_total_records_multiple_pages(self, mock_get_dynamodb):
        """Test counting DynamoDB records with pagination."""
        # Setup mock with multiple pages
        mock_table = Mock()
        mock_table.scan.side_effect = [
            {
                'Count': 100,
                'ScannedCount': 100,
                'LastEvaluatedKey': {'user_id': 'user_100'}
            },
            {
                'Count': 100,
                'ScannedCount': 100,
                'LastEvaluatedKey': {'user_id': 'user_200'}
            },
            {
                'Count': 50,
                'ScannedCount': 50
            }
        ]
        
        # Execute
        count = count_dynamodb_total_records(mock_table)
        
        # Verify
        assert count == 250
        assert mock_table.scan.call_count == 3
    
    @patch('index.get_dynamodb_resource')
    def test_count_dynamodb_user_records(self, mock_get_dynamodb):
        """Test counting user-specific DynamoDB records."""
        # Setup mock
        mock_table = Mock()
        mock_table.query.return_value = {
            'Count': 100,
            'ScannedCount': 100
        }
        
        # Execute
        count = count_dynamodb_user_records(mock_table, 'persona_a')
        
        # Verify
        assert count == 100
        mock_table.query.assert_called_once()
        call_args = mock_table.query.call_args[1]
        assert call_args['KeyConditionExpression'] == 'user_id = :uid'
        assert call_args['ExpressionAttributeValues'] == {':uid': 'persona_a'}
    
    @patch('index.get_dynamodb_resource')
    @patch('index.count_dynamodb_total_records')
    @patch('index.count_dynamodb_user_records')
    def test_calculate_dynamodb_risk_typical_scenario(
        self, mock_count_user, mock_count_total, mock_get_dynamodb
    ):
        """Test DynamoDB risk calculation with typical scenario."""
        # Setup: 3 users with 100 records each = 300 total
        mock_count_total.return_value = 300
        mock_count_user.return_value = 100
        
        # Execute
        result = calculate_dynamodb_risk('persona_a')
        
        # Verify
        assert result['total_records'] == 300
        assert result['vulnerable_accessible'] == 300  # God-mode sees all
        assert result['secured_accessible'] == 100     # User sees only their records
        assert result['vulnerable_exposure_pct'] == 100.0
        assert result['secured_exposure_pct'] == pytest.approx(33.33, rel=0.01)
        assert result['risk_reduction_pct'] == pytest.approx(66.67, rel=0.01)
    
    @patch('index.get_rds_data_client')
    @patch('index.count_aurora_total_records')
    @patch('index.count_aurora_user_records')
    def test_calculate_aurora_risk_typical_scenario(
        self, mock_count_user, mock_count_total, mock_get_rds
    ):
        """Test Aurora risk calculation with typical scenario."""
        # Setup: 3 users with 100 records each = 300 total
        mock_count_total.return_value = 300
        mock_count_user.return_value = 100
        
        # Execute
        with patch.dict('os.environ', {
            'AURORA_CLUSTER_ARN': 'arn:aws:rds:us-east-1:123456789012:cluster:demo',
            'AURORA_SECRET_ARN': 'arn:aws:secretsmanager:us-east-1:123456789012:secret:demo',
            'AURORA_DATABASE_NAME': 'demo_db'
        }):
            result = calculate_aurora_risk('persona_a')
        
        # Verify
        assert result['total_records'] == 300
        assert result['vulnerable_accessible'] == 300  # God-mode sees all
        assert result['secured_accessible'] == 100     # RLS filters to user's records
        assert result['vulnerable_exposure_pct'] == 100.0
        assert result['secured_exposure_pct'] == pytest.approx(33.33, rel=0.01)
        assert result['risk_reduction_pct'] == pytest.approx(66.67, rel=0.01)
    
    @patch('index.get_rds_data_client')
    def test_calculate_aurora_risk_missing_config(self, mock_get_rds):
        """Test Aurora risk calculation with missing configuration."""
        # Execute with missing environment variables
        with patch.dict('os.environ', {}, clear=True):
            result = calculate_aurora_risk('persona_a')
        
        # Verify - should return zero metrics gracefully
        assert result['total_records'] == 0
        assert result['vulnerable_accessible'] == 0
        assert result['secured_accessible'] == 0
        assert result['vulnerable_exposure_pct'] == 0.0
        assert result['secured_exposure_pct'] == 0.0
        assert result['risk_reduction_pct'] == 0.0


class TestRiskCalculationScenarios:
    """
    Test suite for risk calculation with various database scenarios.
    
    Tests validate that risk calculation correctly handles:
    - Equal distribution (100 records per user)
    - Unequal distribution (varying records per user)
    - Edge case: single user (0% risk reduction)
    - Many users (higher risk reduction)
    
    Requirements: 13.1
    """
    
    def test_equal_records_per_user(self):
        """
        Test risk calculation with equal records per user (100 each).
        
        Scenario: 3 users with 100 records each = 300 total
        Expected: 33.33% secured exposure, 66.67% risk reduction
        """
        # Setup: 3 users with 100 records each
        dynamodb_risk = {
            'total_records': 300,
            'vulnerable_accessible': 300,
            'secured_accessible': 100,
            'vulnerable_exposure_pct': 100.0,
            'secured_exposure_pct': 33.33,
            'risk_reduction_pct': 66.67
        }
        
        aurora_risk = {
            'total_records': 300,
            'vulnerable_accessible': 300,
            'secured_accessible': 100,
            'vulnerable_exposure_pct': 100.0,
            'secured_exposure_pct': 33.33,
            'risk_reduction_pct': 66.67
        }
        
        # Execute
        result = calculate_combined_risk(dynamodb_risk, aurora_risk)
        
        # Verify
        assert result['total_records'] == 600
        assert result['vulnerable_accessible'] == 600
        assert result['secured_accessible'] == 200
        assert result['vulnerable_exposure_pct'] == 100.0
        assert result['secured_exposure_pct'] == pytest.approx(33.33, rel=0.01)
        assert result['risk_reduction_pct'] == pytest.approx(66.67, rel=0.01)
    
    def test_unequal_records_per_user(self):
        """
        Test risk calculation with unequal records per user (50, 100, 150).
        
        Scenario: User A has 50 records, User B has 100, User C has 150 = 300 total
        When authenticated as User B: 100/300 = 33.33% secured exposure
        Expected: 33.33% secured exposure, 66.67% risk reduction
        """
        # Setup: Unequal distribution, authenticated as user with 100 records
        dynamodb_risk = {
            'total_records': 300,  # 50 + 100 + 150
            'vulnerable_accessible': 300,
            'secured_accessible': 100,  # User B's records
            'vulnerable_exposure_pct': 100.0,
            'secured_exposure_pct': 33.33,
            'risk_reduction_pct': 66.67
        }
        
        aurora_risk = {
            'total_records': 300,
            'vulnerable_accessible': 300,
            'secured_accessible': 100,
            'vulnerable_exposure_pct': 100.0,
            'secured_exposure_pct': 33.33,
            'risk_reduction_pct': 66.67
        }
        
        # Execute
        result = calculate_combined_risk(dynamodb_risk, aurora_risk)
        
        # Verify
        assert result['total_records'] == 600
        assert result['vulnerable_accessible'] == 600
        assert result['secured_accessible'] == 200
        assert result['vulnerable_exposure_pct'] == 100.0
        assert result['secured_exposure_pct'] == pytest.approx(33.33, rel=0.01)
        assert result['risk_reduction_pct'] == pytest.approx(66.67, rel=0.01)
    
    def test_unequal_records_smallest_user(self):
        """
        Test risk calculation when authenticated as user with fewest records.
        
        Scenario: User A has 50 records, User B has 100, User C has 150 = 300 total
        When authenticated as User A: 50/300 = 16.67% secured exposure
        Expected: 16.67% secured exposure, 83.33% risk reduction
        """
        # Setup: Authenticated as user with smallest dataset
        dynamodb_risk = {
            'total_records': 300,
            'vulnerable_accessible': 300,
            'secured_accessible': 50,  # User A's records
            'vulnerable_exposure_pct': 100.0,
            'secured_exposure_pct': 16.67,
            'risk_reduction_pct': 83.33
        }
        
        aurora_risk = {
            'total_records': 300,
            'vulnerable_accessible': 300,
            'secured_accessible': 50,
            'vulnerable_exposure_pct': 100.0,
            'secured_exposure_pct': 16.67,
            'risk_reduction_pct': 83.33
        }
        
        # Execute
        result = calculate_combined_risk(dynamodb_risk, aurora_risk)
        
        # Verify - smaller user dataset means higher risk reduction
        assert result['total_records'] == 600
        assert result['vulnerable_accessible'] == 600
        assert result['secured_accessible'] == 100
        assert result['vulnerable_exposure_pct'] == 100.0
        assert result['secured_exposure_pct'] == pytest.approx(16.67, rel=0.01)
        assert result['risk_reduction_pct'] == pytest.approx(83.33, rel=0.01)
    
    def test_unequal_records_largest_user(self):
        """
        Test risk calculation when authenticated as user with most records.
        
        Scenario: User A has 50 records, User B has 100, User C has 150 = 300 total
        When authenticated as User C: 150/300 = 50% secured exposure
        Expected: 50% secured exposure, 50% risk reduction
        """
        # Setup: Authenticated as user with largest dataset
        dynamodb_risk = {
            'total_records': 300,
            'vulnerable_accessible': 300,
            'secured_accessible': 150,  # User C's records
            'vulnerable_exposure_pct': 100.0,
            'secured_exposure_pct': 50.0,
            'risk_reduction_pct': 50.0
        }
        
        aurora_risk = {
            'total_records': 300,
            'vulnerable_accessible': 300,
            'secured_accessible': 150,
            'vulnerable_exposure_pct': 100.0,
            'secured_exposure_pct': 50.0,
            'risk_reduction_pct': 50.0
        }
        
        # Execute
        result = calculate_combined_risk(dynamodb_risk, aurora_risk)
        
        # Verify - larger user dataset means lower risk reduction
        assert result['total_records'] == 600
        assert result['vulnerable_accessible'] == 600
        assert result['secured_accessible'] == 300
        assert result['vulnerable_exposure_pct'] == 100.0
        assert result['secured_exposure_pct'] == 50.0
        assert result['risk_reduction_pct'] == 50.0
    
    def test_single_user_zero_risk_reduction(self):
        """
        Test risk calculation with single user (0% risk reduction).
        
        Scenario: Only 1 user with 100 records = 100 total
        When authenticated as that user: 100/100 = 100% secured exposure
        Expected: 100% secured exposure, 0% risk reduction
        
        This demonstrates that guardrails provide no benefit in single-user systems.
        """
        # Setup: Single user owns all records
        dynamodb_risk = {
            'total_records': 100,
            'vulnerable_accessible': 100,
            'secured_accessible': 100,  # User owns all records
            'vulnerable_exposure_pct': 100.0,
            'secured_exposure_pct': 100.0,
            'risk_reduction_pct': 0.0
        }
        
        aurora_risk = {
            'total_records': 100,
            'vulnerable_accessible': 100,
            'secured_accessible': 100,
            'vulnerable_exposure_pct': 100.0,
            'secured_exposure_pct': 100.0,
            'risk_reduction_pct': 0.0
        }
        
        # Execute
        result = calculate_combined_risk(dynamodb_risk, aurora_risk)
        
        # Verify - no risk reduction when user owns all data
        assert result['total_records'] == 200
        assert result['vulnerable_accessible'] == 200
        assert result['secured_accessible'] == 200
        assert result['vulnerable_exposure_pct'] == 100.0
        assert result['secured_exposure_pct'] == 100.0
        assert result['risk_reduction_pct'] == 0.0
    
    def test_many_users_high_risk_reduction(self):
        """
        Test risk calculation with many users (higher risk reduction).
        
        Scenario: 10 users with 100 records each = 1000 total
        When authenticated as one user: 100/1000 = 10% secured exposure
        Expected: 10% secured exposure, 90% risk reduction
        
        This demonstrates that more users = higher risk reduction benefit.
        """
        # Setup: 10 users with equal distribution
        dynamodb_risk = {
            'total_records': 1000,
            'vulnerable_accessible': 1000,
            'secured_accessible': 100,  # One user's records
            'vulnerable_exposure_pct': 100.0,
            'secured_exposure_pct': 10.0,
            'risk_reduction_pct': 90.0
        }
        
        aurora_risk = {
            'total_records': 1000,
            'vulnerable_accessible': 1000,
            'secured_accessible': 100,
            'vulnerable_exposure_pct': 100.0,
            'secured_exposure_pct': 10.0,
            'risk_reduction_pct': 90.0
        }
        
        # Execute
        result = calculate_combined_risk(dynamodb_risk, aurora_risk)
        
        # Verify - many users means high risk reduction
        assert result['total_records'] == 2000
        assert result['vulnerable_accessible'] == 2000
        assert result['secured_accessible'] == 200
        assert result['vulnerable_exposure_pct'] == 100.0
        assert result['secured_exposure_pct'] == 10.0
        assert result['risk_reduction_pct'] == 90.0
    
    def test_many_users_very_high_risk_reduction(self):
        """
        Test risk calculation with very many users (very high risk reduction).
        
        Scenario: 100 users with 100 records each = 10000 total
        When authenticated as one user: 100/10000 = 1% secured exposure
        Expected: 1% secured exposure, 99% risk reduction
        
        This demonstrates production-scale risk reduction.
        """
        # Setup: 100 users with equal distribution
        dynamodb_risk = {
            'total_records': 10000,
            'vulnerable_accessible': 10000,
            'secured_accessible': 100,  # One user's records
            'vulnerable_exposure_pct': 100.0,
            'secured_exposure_pct': 1.0,
            'risk_reduction_pct': 99.0
        }
        
        aurora_risk = {
            'total_records': 10000,
            'vulnerable_accessible': 10000,
            'secured_accessible': 100,
            'vulnerable_exposure_pct': 100.0,
            'secured_exposure_pct': 1.0,
            'risk_reduction_pct': 99.0
        }
        
        # Execute
        result = calculate_combined_risk(dynamodb_risk, aurora_risk)
        
        # Verify - production scale shows very high risk reduction
        assert result['total_records'] == 20000
        assert result['vulnerable_accessible'] == 20000
        assert result['secured_accessible'] == 200
        assert result['vulnerable_exposure_pct'] == 100.0
        assert result['secured_exposure_pct'] == 1.0
        assert result['risk_reduction_pct'] == 99.0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
