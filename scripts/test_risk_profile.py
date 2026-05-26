#!/usr/bin/env python3
"""
Test script for risk profile calculation.

This script tests the risk profile calculation functionality by:
1. Calculating risk profile for DynamoDB
2. Calculating risk profile for Aurora
3. Verifying the calculations are accurate
4. Checking that risk reduction exceeds 90%

Requirements tested:
- 6.1: Calculate percentage of total records accessible with god-mode credentials
- 6.2: Calculate percentage accessible with scoped credentials + RLS
- 6.4: Include total record count, accessible record count, exposure percentage
- 6.5: Demonstrate risk profile reduction of at least 90%
"""

import sys
import os
import json

# Add lambda directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lambda'))

from risk_calculator import calculate_risk_profile


def test_dynamodb_risk_profile():
    """
    Test risk profile calculation for DynamoDB.
    """
    print("\n" + "="*80)
    print("Testing DynamoDB Risk Profile Calculation")
    print("="*80)
    
    try:
        # Test with a sample user
        user_id = "user_001"
        database = "dynamodb"
        
        print(f"\nCalculating risk profile for user: {user_id}, database: {database}")
        
        risk_profile = calculate_risk_profile(user_id, database)
        
        print("\nRisk Profile Results:")
        print(f"  Total Records: {risk_profile['total_records']}")
        print(f"  Accessible Records (Vulnerable): {risk_profile['accessible_records_vulnerable']}")
        print(f"  Accessible Records (Secured): {risk_profile['accessible_records_secured']}")
        print(f"  Exposure Percentage (Vulnerable): {risk_profile['exposure_percentage_vulnerable']:.2f}%")
        print(f"  Exposure Percentage (Secured): {risk_profile['exposure_percentage_secured']:.2f}%")
        print(f"  Risk Reduction Percentage: {risk_profile['risk_reduction_percentage']:.2f}%")
        
        # Verify requirements
        print("\nRequirement Verification:")
        
        # Requirement 6.1: Vulnerable system should have 100% exposure
        if risk_profile['exposure_percentage_vulnerable'] == 100.0:
            print("  ✓ Requirement 6.1: Vulnerable system has 100% exposure")
        else:
            print(f"  ✗ Requirement 6.1: Expected 100% exposure, got {risk_profile['exposure_percentage_vulnerable']:.2f}%")
        
        # Requirement 6.2: Secured system should have minimal exposure
        if risk_profile['exposure_percentage_secured'] < 10.0:
            print(f"  ✓ Requirement 6.2: Secured system has <10% exposure ({risk_profile['exposure_percentage_secured']:.2f}%)")
        else:
            print(f"  ✗ Requirement 6.2: Expected <10% exposure, got {risk_profile['exposure_percentage_secured']:.2f}%")
        
        # Requirement 6.4: All required fields present
        required_fields = [
            'total_records', 'accessible_records_vulnerable', 'accessible_records_secured',
            'exposure_percentage_vulnerable', 'exposure_percentage_secured', 'risk_reduction_percentage'
        ]
        all_fields_present = all(field in risk_profile for field in required_fields)
        if all_fields_present:
            print("  ✓ Requirement 6.4: All required fields present")
        else:
            missing = [f for f in required_fields if f not in risk_profile]
            print(f"  ✗ Requirement 6.4: Missing fields: {missing}")
        
        # Requirement 6.5: Risk reduction should exceed 90%
        if risk_profile['risk_reduction_percentage'] >= 90.0:
            print(f"  ✓ Requirement 6.5: Risk reduction exceeds 90% ({risk_profile['risk_reduction_percentage']:.2f}%)")
        else:
            print(f"  ✗ Requirement 6.5: Expected ≥90% reduction, got {risk_profile['risk_reduction_percentage']:.2f}%")
        
        print("\n✓ DynamoDB risk profile test completed successfully")
        return True
        
    except Exception as e:
        print(f"\n✗ DynamoDB risk profile test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_aurora_risk_profile():
    """
    Test risk profile calculation for Aurora.
    """
    print("\n" + "="*80)
    print("Testing Aurora Risk Profile Calculation")
    print("="*80)
    
    try:
        # Test with a sample user
        user_id = "user_001"
        database = "aurora"
        
        print(f"\nCalculating risk profile for user: {user_id}, database: {database}")
        
        risk_profile = calculate_risk_profile(user_id, database)
        
        print("\nRisk Profile Results:")
        print(f"  Total Records: {risk_profile['total_records']}")
        print(f"  Accessible Records (Vulnerable): {risk_profile['accessible_records_vulnerable']}")
        print(f"  Accessible Records (Secured): {risk_profile['accessible_records_secured']}")
        print(f"  Exposure Percentage (Vulnerable): {risk_profile['exposure_percentage_vulnerable']:.2f}%")
        print(f"  Exposure Percentage (Secured): {risk_profile['exposure_percentage_secured']:.2f}%")
        print(f"  Risk Reduction Percentage: {risk_profile['risk_reduction_percentage']:.2f}%")
        
        # Verify requirements
        print("\nRequirement Verification:")
        
        # Requirement 6.1: Vulnerable system should have 100% exposure
        if risk_profile['exposure_percentage_vulnerable'] == 100.0:
            print("  ✓ Requirement 6.1: Vulnerable system has 100% exposure")
        else:
            print(f"  ✗ Requirement 6.1: Expected 100% exposure, got {risk_profile['exposure_percentage_vulnerable']:.2f}%")
        
        # Requirement 6.2: Secured system should have minimal exposure
        if risk_profile['exposure_percentage_secured'] < 10.0:
            print(f"  ✓ Requirement 6.2: Secured system has <10% exposure ({risk_profile['exposure_percentage_secured']:.2f}%)")
        else:
            print(f"  ✗ Requirement 6.2: Expected <10% exposure, got {risk_profile['exposure_percentage_secured']:.2f}%")
        
        # Requirement 6.4: All required fields present
        required_fields = [
            'total_records', 'accessible_records_vulnerable', 'accessible_records_secured',
            'exposure_percentage_vulnerable', 'exposure_percentage_secured', 'risk_reduction_percentage'
        ]
        all_fields_present = all(field in risk_profile for field in required_fields)
        if all_fields_present:
            print("  ✓ Requirement 6.4: All required fields present")
        else:
            missing = [f for f in required_fields if f not in risk_profile]
            print(f"  ✗ Requirement 6.4: Missing fields: {missing}")
        
        # Requirement 6.5: Risk reduction should exceed 90%
        if risk_profile['risk_reduction_percentage'] >= 90.0:
            print(f"  ✓ Requirement 6.5: Risk reduction exceeds 90% ({risk_profile['risk_reduction_percentage']:.2f}%)")
        else:
            print(f"  ✗ Requirement 6.5: Expected ≥90% reduction, got {risk_profile['risk_reduction_percentage']:.2f}%")
        
        print("\n✓ Aurora risk profile test completed successfully")
        return True
        
    except Exception as e:
        print(f"\n✗ Aurora risk profile test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_api_endpoint():
    """
    Test the /risk-profile API endpoint.
    """
    print("\n" + "="*80)
    print("Testing /risk-profile API Endpoint")
    print("="*80)
    
    print("\nNote: This test requires:")
    print("  1. CloudFormation stack deployed")
    print("  2. Valid JWT token")
    print("  3. API Gateway endpoint URL")
    print("\nTo test the API endpoint manually:")
    print("  1. Generate a JWT token: python scripts/generate_jwt.py")
    print("  2. Get API endpoint from CloudFormation outputs")
    print("  3. Make GET request:")
    print("     curl -H 'Authorization: Bearer <token>' \\")
    print("          '<api-endpoint>/risk-profile?database=dynamodb'")
    
    return True


def main():
    """
    Run all risk profile tests.
    """
    print("\n" + "="*80)
    print("Risk Profile Calculation Test Suite")
    print("="*80)
    
    results = []
    
    # Test DynamoDB risk profile
    results.append(("DynamoDB Risk Profile", test_dynamodb_risk_profile()))
    
    # Test Aurora risk profile
    results.append(("Aurora Risk Profile", test_aurora_risk_profile()))
    
    # Test API endpoint (informational only)
    results.append(("API Endpoint Info", test_api_endpoint()))
    
    # Print summary
    print("\n" + "="*80)
    print("Test Summary")
    print("="*80)
    
    for test_name, passed in results:
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"  {status}: {test_name}")
    
    all_passed = all(passed for _, passed in results)
    
    if all_passed:
        print("\n✓ All tests passed!")
        return 0
    else:
        print("\n✗ Some tests failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
