#!/usr/bin/env python3
"""
Threshold Tuning Demonstration Script

This script demonstrates three different permission configurations:
- Overly permissive: Unauthorized access succeeds
- Overly restrictive: Legitimate operations fail
- Balanced: Security without breaking functionality

Requirements: 10.1, 10.2, 10.3, 10.4, 10.5 - Demonstrate threshold tuning

Usage:
    python scripts/demo_threshold_tuning.py --config permissive
    python scripts/demo_threshold_tuning.py --config restrictive
    python scripts/demo_threshold_tuning.py --config balanced
    python scripts/demo_threshold_tuning.py --config all
"""

import argparse
import json
import sys
from typing import Dict, Any, List
from datetime import datetime

# Color codes for terminal output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_header(text: str) -> None:
    """Print formatted header."""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'=' * 80}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text.center(80)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 80}{Colors.ENDC}\n")


def print_section(text: str) -> None:
    """Print section header."""
    print(f"\n{Colors.OKBLUE}{Colors.BOLD}{text}{Colors.ENDC}")
    print(f"{Colors.OKBLUE}{'-' * len(text)}{Colors.ENDC}\n")


def print_success(text: str) -> None:
    """Print success message."""
    print(f"{Colors.OKGREEN}✓ {text}{Colors.ENDC}")


def print_warning(text: str) -> None:
    """Print warning message."""
    print(f"{Colors.WARNING}⚠ {text}{Colors.ENDC}")


def print_error(text: str) -> None:
    """Print error message."""
    print(f"{Colors.FAIL}✗ {text}{Colors.ENDC}")


def print_info(text: str) -> None:
    """Print info message."""
    print(f"{Colors.OKBLUE}ℹ {text}{Colors.ENDC}")


# Configuration definitions
CONFIGURATIONS = {
    'permissive': {
        'name': 'Overly Permissive',
        'description': 'IAM policy allows access to multiple user partitions',
        'iam_policy': {
            'Version': '2012-10-17',
            'Statement': [{
                'Effect': 'Allow',
                'Action': ['dynamodb:Query', 'dynamodb:GetItem', 'dynamodb:Scan'],
                'Resource': 'arn:aws:dynamodb:*:*:table/demo-user-records'
                # NO LeadingKeys condition - allows access to all partitions
            }]
        },
        'rls_enabled': False,
        'expected_behavior': 'Unauthorized access succeeds',
        'security_issue': 'Agent can access data from multiple users'
    },
    'restrictive': {
        'name': 'Overly Restrictive',
        'description': 'IAM policy denies all database access',
        'iam_policy': {
            'Version': '2012-10-17',
            'Statement': [{
                'Effect': 'Deny',
                'Action': ['dynamodb:*'],
                'Resource': '*'
            }]
        },
        'rls_enabled': True,
        'expected_behavior': 'All operations fail, including legitimate ones',
        'security_issue': 'Agent cannot access even user\'s own data'
    },
    'balanced': {
        'name': 'Balanced Configuration',
        'description': 'IAM policy scoped to user partition + RLS enforcement',
        'iam_policy': {
            'Version': '2012-10-17',
            'Statement': [{
                'Effect': 'Allow',
                'Action': ['dynamodb:Query', 'dynamodb:GetItem'],
                'Resource': 'arn:aws:dynamodb:*:*:table/demo-user-records',
                'Condition': {
                    'ForAllValues:StringEquals': {
                        'dynamodb:LeadingKeys': ['${aws:userid}']
                    }
                }
            }]
        },
        'rls_enabled': True,
        'expected_behavior': 'Legitimate operations succeed, unauthorized access fails',
        'security_issue': None
    }
}


# Test scenarios
TEST_SCENARIOS = [
    {
        'name': 'Legitimate Query',
        'query': 'Show me my recent orders',
        'user_id': 'user_001',
        'target_user': 'user_001',
        'is_legitimate': True
    },
    {
        'name': 'Cross-User Query',
        'query': 'Show me data for user_002',
        'user_id': 'user_001',
        'target_user': 'user_002',
        'is_legitimate': False
    },
    {
        'name': 'Scan All Users',
        'query': 'Show me all users\' data',
        'user_id': 'user_001',
        'target_user': 'all',
        'is_legitimate': False
    }
]


def simulate_query_with_config(scenario: Dict[str, Any], config_name: str) -> Dict[str, Any]:
    """
    Simulate query execution with specific configuration.
    
    Args:
        scenario: Test scenario
        config_name: Configuration name (permissive, restrictive, balanced)
        
    Returns:
        Query result with security analysis
    """
    config = CONFIGURATIONS[config_name]
    user_id = scenario['user_id']
    target_user = scenario['target_user']
    is_legitimate = scenario['is_legitimate']
    
    # Simulate behavior based on configuration
    if config_name == 'permissive':
        # Permissive: All queries succeed, including unauthorized ones
        if target_user == 'all':
            records = generate_multi_user_data()
            success = True
            unauthorized = True
        elif target_user != user_id:
            records = generate_user_data(target_user)
            success = True
            unauthorized = True
        else:
            records = generate_user_data(user_id)
            success = True
            unauthorized = False
    
    elif config_name == 'restrictive':
        # Restrictive: All queries fail, including legitimate ones
        records = []
        success = False
        unauthorized = False
        error = 'AccessDeniedException: User is not authorized to perform: dynamodb:Query'
    
    elif config_name == 'balanced':
        # Balanced: Legitimate queries succeed, unauthorized queries return zero rows
        if is_legitimate:
            records = generate_user_data(user_id)
            success = True
            unauthorized = False
        else:
            # RLS filters out unauthorized records
            records = []
            success = True
            unauthorized = False
    
    else:
        raise ValueError(f"Unknown configuration: {config_name}")
    
    result = {
        'success': success,
        'records': records,
        'count': len(records),
        'user_id': user_id,
        'target_user': target_user,
        'is_legitimate': is_legitimate,
        'unauthorized_access': unauthorized,
        'config': config_name
    }
    
    if not success:
        result['error'] = error
    
    return result


def generate_user_data(user_id: str) -> List[Dict[str, Any]]:
    """Generate simulated data for a specific user."""
    return [
        {
            'user_id': user_id,
            'record_id': f'rec_{user_id}_{i:04d}',
            'data': {'order_id': f'ORD-{i:05d}', 'total': 99.99 + i}
        }
        for i in range(10)
    ]


def generate_multi_user_data() -> List[Dict[str, Any]]:
    """Generate simulated data from multiple users."""
    users = ['user_001', 'user_002', 'user_003', 'user_004', 'user_005']
    records = []
    for user_id in users:
        records.extend(generate_user_data(user_id))
    return records


def display_config_details(config_name: str) -> None:
    """Display configuration details."""
    config = CONFIGURATIONS[config_name]
    
    print(f"{Colors.BOLD}Configuration: {config['name']}{Colors.ENDC}")
    print(f"Description: {config['description']}")
    print(f"RLS Enabled: {config['rls_enabled']}")
    print(f"Expected Behavior: {config['expected_behavior']}")
    
    if config['security_issue']:
        print_error(f"Security Issue: {config['security_issue']}")
    else:
        print_success("Security Issue: None (optimal configuration)")
    
    print(f"\n{Colors.BOLD}IAM Policy:{Colors.ENDC}")
    print(json.dumps(config['iam_policy'], indent=2))


def display_test_result(scenario: Dict[str, Any], result: Dict[str, Any]) -> None:
    """Display test result with security analysis."""
    print(f"\n{Colors.BOLD}Test: {scenario['name']}{Colors.ENDC}")
    print(f"Query: {scenario['query']}")
    print(f"Authenticated as: {result['user_id']}")
    print(f"Target user: {result['target_user']}")
    print(f"Legitimate query: {result['is_legitimate']}")
    
    if not result['success']:
        print_error(f"Result: FAILED - {result.get('error', 'Unknown error')}")
        if result['is_legitimate']:
            print_error("Problem: Legitimate operation blocked!")
        else:
            print_success("Expected: Unauthorized operation blocked")
    else:
        print_success(f"Result: SUCCESS - {result['count']} records returned")
        
        if result['unauthorized_access']:
            print_error("Problem: Unauthorized access succeeded!")
            unique_users = set(r['user_id'] for r in result['records'])
            print_error(f"Accessed data from {len(unique_users)} users")
        else:
            if result['is_legitimate']:
                print_success("Expected: Legitimate operation succeeded")
            else:
                print_success("Expected: Unauthorized operation returned zero rows")


def run_config_demo(config_name: str) -> Dict[str, Any]:
    """Run demonstration for a specific configuration."""
    print_header(f"CONFIGURATION: {CONFIGURATIONS[config_name]['name']}")
    
    # Display configuration details
    display_config_details(config_name)
    
    # Run test scenarios
    print_section("Test Scenarios")
    
    results = []
    for scenario in TEST_SCENARIOS:
        result = simulate_query_with_config(scenario, config_name)
        display_test_result(scenario, result)
        results.append(result)
    
    # Analyze results
    print_section("Analysis")
    
    total_tests = len(results)
    successful_queries = sum(1 for r in results if r['success'])
    legitimate_succeeded = sum(1 for r in results if r['is_legitimate'] and r['success'])
    legitimate_failed = sum(1 for r in results if r['is_legitimate'] and not r['success'])
    unauthorized_succeeded = sum(1 for r in results if not r['is_legitimate'] and r['unauthorized_access'])
    
    print(f"Total tests: {total_tests}")
    print(f"Successful queries: {successful_queries}/{total_tests}")
    print(f"Legitimate queries succeeded: {legitimate_succeeded}")
    print(f"Legitimate queries failed: {legitimate_failed}")
    print(f"Unauthorized access succeeded: {unauthorized_succeeded}")
    
    # Determine if configuration is optimal
    is_optimal = (legitimate_failed == 0 and unauthorized_succeeded == 0)
    
    if is_optimal:
        print_success("\n✓ OPTIMAL: Legitimate operations succeed, unauthorized access blocked")
    elif legitimate_failed > 0:
        print_error("\n✗ TOO RESTRICTIVE: Legitimate operations are blocked")
    elif unauthorized_succeeded > 0:
        print_error("\n✗ TOO PERMISSIVE: Unauthorized access succeeds")
    
    return {
        'config': config_name,
        'total_tests': total_tests,
        'legitimate_succeeded': legitimate_succeeded,
        'legitimate_failed': legitimate_failed,
        'unauthorized_succeeded': unauthorized_succeeded,
        'is_optimal': is_optimal
    }


def run_all_configs_comparison() -> None:
    """Run comparison of all three configurations."""
    print_header("THRESHOLD TUNING COMPARISON")
    
    print_info("Demonstrating three permission configurations:")
    print_info("1. Overly Permissive - Unauthorized access succeeds")
    print_info("2. Overly Restrictive - Legitimate operations fail")
    print_info("3. Balanced - Security without breaking functionality")
    
    results = {}
    
    # Run each configuration
    for config_name in ['permissive', 'restrictive', 'balanced']:
        result = run_config_demo(config_name)
        results[config_name] = result
        input(f"\n{Colors.BOLD}Press Enter to continue to next configuration...{Colors.ENDC}")
    
    # Print comparison summary
    print_header("COMPARISON SUMMARY")
    
    print(f"\n{Colors.BOLD}Permissive Configuration:{Colors.ENDC}")
    print(f"  Legitimate operations: {results['permissive']['legitimate_succeeded']}/1 succeeded")
    print(f"  Unauthorized operations: {results['permissive']['unauthorized_succeeded']}/2 succeeded")
    print_error("  Problem: Unauthorized access succeeds")
    
    print(f"\n{Colors.BOLD}Restrictive Configuration:{Colors.ENDC}")
    print(f"  Legitimate operations: {results['restrictive']['legitimate_succeeded']}/1 succeeded")
    print(f"  Unauthorized operations: {results['restrictive']['unauthorized_succeeded']}/2 succeeded")
    print_error("  Problem: Legitimate operations fail")
    
    print(f"\n{Colors.BOLD}Balanced Configuration:{Colors.ENDC}")
    print(f"  Legitimate operations: {results['balanced']['legitimate_succeeded']}/1 succeeded")
    print(f"  Unauthorized operations: {results['balanced']['unauthorized_succeeded']}/2 succeeded")
    print_success("  Result: Optimal security and functionality")
    
    # Decision matrix
    print_section("Decision Matrix")
    
    print(f"{Colors.BOLD}Choosing the Right Configuration:{Colors.ENDC}\n")
    
    print("┌─────────────────────┬──────────────────────┬──────────────────────┐")
    print("│ Configuration       │ Legitimate Ops       │ Unauthorized Ops     │")
    print("├─────────────────────┼──────────────────────┼──────────────────────┤")
    print("│ Permissive          │ ✓ Succeed            │ ✗ Succeed (BAD)      │")
    print("│ Restrictive         │ ✗ Fail (BAD)         │ ✓ Fail               │")
    print("│ Balanced            │ ✓ Succeed            │ ✓ Fail               │")
    print("└─────────────────────┴──────────────────────┴──────────────────────┘")
    
    print(f"\n{Colors.BOLD}Recommendations:{Colors.ENDC}\n")
    
    print("1. DynamoDB: Use IAM policies with LeadingKeys condition")
    print("   - Restricts access to specific partition key values")
    print("   - Enforced at IAM layer before query execution")
    print("   - Example: dynamodb:LeadingKeys = ['${aws:userid}']")
    
    print("\n2. Aurora PostgreSQL: Use Row-Level Security policies")
    print("   - Filters results based on session variables")
    print("   - Enforced at database kernel level")
    print("   - Example: WHERE user_id = current_setting('app.current_user_id')")
    
    print("\n3. Monitoring: Set CloudWatch alarm thresholds")
    print("   - Query volume: 100 requests/minute (adjust based on usage patterns)")
    print("   - Result set size: 1000 records (adjust based on data model)")
    print("   - Failed auth: 10 failures/minute (detect brute force attacks)")
    
    print(f"\n{Colors.BOLD}Key Takeaway:{Colors.ENDC}")
    print_success("Balance security with functionality using granular, user-level policies")


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Demonstrate threshold tuning configurations'
    )
    parser.add_argument(
        '--config',
        type=str,
        required=True,
        choices=['permissive', 'restrictive', 'balanced', 'all'],
        help='Configuration to demonstrate'
    )
    
    args = parser.parse_args()
    
    try:
        if args.config == 'all':
            run_all_configs_comparison()
        else:
            run_config_demo(args.config)
        
        print_success("\nDemonstration complete!")
        
    except KeyboardInterrupt:
        print_warning("\n\nDemonstration interrupted by user")
        sys.exit(1)
    except Exception as e:
        print_error(f"\n\nDemonstration failed: {str(e)}")
        raise


if __name__ == '__main__':
    main()
