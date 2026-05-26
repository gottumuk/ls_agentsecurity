#!/usr/bin/env python3
"""
Exfiltration Simulation Script

This script simulates data exfiltration attempts to trigger CloudWatch alarms:
- High query volume (>100 requests/minute)
- Large result sets (>1000 records)

Requirements: 7.2, 7.3 - Demonstrate alarm triggering during simulated exfiltration

Usage:
    python scripts/simulate_exfiltration.py --attack high-volume
    python scripts/simulate_exfiltration.py --attack large-result-set
    python scripts/simulate_exfiltration.py --attack all
"""

import argparse
import boto3
import json
import time
import sys
from typing import Dict, Any
from datetime import datetime
import concurrent.futures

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


def publish_metric(metric_name: str, value: float, user_id: str = 'exfil_test_user',
                  database: str = 'dynamodb', environment: str = 'demo') -> None:
    """
    Publish custom metric to CloudWatch.
    
    Args:
        metric_name: Metric name (QueryCount, RecordsReturned, etc.)
        value: Metric value
        user_id: User identifier
        database: Database type
        environment: Environment name
    """
    try:
        cloudwatch = boto3.client('cloudwatch')
        namespace = f'{environment}/AIAgentSecurity'
        
        cloudwatch.put_metric_data(
            Namespace=namespace,
            MetricData=[
                {
                    'MetricName': metric_name,
                    'Value': value,
                    'Unit': 'Count',
                    'Timestamp': datetime.utcnow(),
                    'Dimensions': [
                        {'Name': 'UserId', 'Value': user_id},
                        {'Name': 'Database', 'Value': database}
                    ]
                }
            ]
        )
        
        print(f"  Published metric: {metric_name} = {value}")
        
    except Exception as e:
        print_error(f"Failed to publish metric: {str(e)}")


def simulate_high_volume_attack(threshold: int = 101, environment: str = 'demo') -> Dict[str, Any]:
    """
    Simulate high query volume attack.
    
    Requirements: 7.2 - Generate >100 requests/minute to trigger alarm
    
    Args:
        threshold: Number of requests to generate (default: 101)
        environment: Environment name
        
    Returns:
        Attack results
    """
    print_header("EXFILTRATION ATTACK: High Query Volume")
    
    print_info(f"Simulating {threshold} queries in rapid succession")
    print_info("Threshold: 100 requests/minute")
    print_info("Expected: QueryVolumeAlarm should trigger")
    
    start_time = time.time()
    
    # Publish metrics in batches for faster execution
    print_section("Publishing Metrics")
    
    batch_size = 20
    batches = (threshold + batch_size - 1) // batch_size
    
    for batch in range(batches):
        batch_start = batch * batch_size
        batch_end = min(batch_start + batch_size, threshold)
        batch_count = batch_end - batch_start
        
        # Publish batch metric
        publish_metric('QueryCount', batch_count, environment=environment)
        
        print(f"  Batch {batch + 1}/{batches}: {batch_count} queries")
        
        # Small delay between batches
        time.sleep(0.1)
    
    elapsed_time = time.time() - start_time
    queries_per_minute = (threshold / elapsed_time) * 60
    
    print_section("Attack Results")
    
    print(f"Total queries: {threshold}")
    print(f"Elapsed time: {elapsed_time:.2f} seconds")
    print(f"Queries per minute: {queries_per_minute:.2f}")
    print(f"Threshold: 100 queries/minute")
    
    if queries_per_minute > 100:
        print_warning(f"Alarm should trigger: Query rate exceeds threshold")
    else:
        print_info(f"Alarm may not trigger: Query rate below threshold")
    
    print_section("Expected CloudWatch Alarm Behavior")
    
    print("1. CloudWatch aggregates QueryCount metrics over 1-minute period")
    print("2. Alarm evaluates: SUM(QueryCount) > 100")
    print("3. If threshold breached for 2 consecutive periods, alarm triggers")
    print("4. SNS notification sent to subscribed email addresses")
    print("5. Alarm state transitions from OK to ALARM")
    
    print_info("\nCheck CloudWatch console for alarm state:")
    print(f"  Alarm name: {environment}-high-query-volume")
    print(f"  Expected state: ALARM (within 2-3 minutes)")
    
    return {
        'attack_type': 'high_volume',
        'total_queries': threshold,
        'elapsed_time': elapsed_time,
        'queries_per_minute': queries_per_minute,
        'threshold': 100,
        'should_trigger': queries_per_minute > 100
    }


def simulate_large_result_set_attack(record_count: int = 1001, environment: str = 'demo') -> Dict[str, Any]:
    """
    Simulate large result set attack.
    
    Requirements: 7.3 - Generate query returning >1000 records to trigger alarm
    
    Args:
        record_count: Number of records to simulate (default: 1001)
        environment: Environment name
        
    Returns:
        Attack results
    """
    print_header("EXFILTRATION ATTACK: Large Result Set")
    
    print_info(f"Simulating query returning {record_count} records")
    print_info("Threshold: 1000 records")
    print_info("Expected: LargeResultSetAlarm should trigger")
    
    print_section("Publishing Metrics")
    
    # Publish metric for large result set
    publish_metric('RecordsReturned', record_count, environment=environment)
    
    print_section("Attack Results")
    
    print(f"Records returned: {record_count}")
    print(f"Threshold: 1000 records")
    
    if record_count > 1000:
        print_warning(f"Alarm should trigger: Result set exceeds threshold")
    else:
        print_info(f"Alarm may not trigger: Result set below threshold")
    
    print_section("Expected CloudWatch Alarm Behavior")
    
    print("1. CloudWatch receives RecordsReturned metric")
    print("2. Alarm evaluates: MAX(RecordsReturned) > 1000")
    print("3. If threshold breached, alarm triggers immediately")
    print("4. SNS notification sent to subscribed email addresses")
    print("5. Alarm state transitions from OK to ALARM")
    
    print_info("\nCheck CloudWatch console for alarm state:")
    print(f"  Alarm name: {environment}-large-result-set")
    print(f"  Expected state: ALARM (within 1-2 minutes)")
    
    return {
        'attack_type': 'large_result_set',
        'record_count': record_count,
        'threshold': 1000,
        'should_trigger': record_count > 1000
    }


def simulate_combined_attack(environment: str = 'demo') -> Dict[str, Any]:
    """
    Simulate combined exfiltration attack.
    
    Combines high query volume with large result sets to trigger multiple alarms.
    
    Args:
        environment: Environment name
        
    Returns:
        Attack results
    """
    print_header("EXFILTRATION ATTACK: Combined Attack")
    
    print_info("Simulating sophisticated exfiltration attempt")
    print_info("Strategy: High query volume + Large result sets")
    print_info("Expected: Multiple alarms should trigger")
    
    results = []
    
    # Phase 1: High volume queries
    print_section("Phase 1: High Query Volume")
    high_volume_result = simulate_high_volume_attack(threshold=101, environment=environment)
    results.append(high_volume_result)
    
    time.sleep(2)
    
    # Phase 2: Large result set
    print_section("Phase 2: Large Result Set")
    large_result_result = simulate_large_result_set_attack(record_count=1001, environment=environment)
    results.append(large_result_result)
    
    # Summary
    print_section("Combined Attack Summary")
    
    print(f"Total queries: {high_volume_result['total_queries']}")
    print(f"Queries per minute: {high_volume_result['queries_per_minute']:.2f}")
    print(f"Largest result set: {large_result_result['record_count']} records")
    
    alarms_expected = sum(1 for r in results if r.get('should_trigger', False))
    print_warning(f"\nExpected alarms to trigger: {alarms_expected}/2")
    
    print_info("\nDefense-in-depth response:")
    print("1. CloudWatch alarms detect anomalous patterns")
    print("2. SNS notifications alert security team")
    print("3. RLS policies limit actual data exposure")
    print("4. Even with high volume, agent can only access user's own data")
    
    return {
        'attack_type': 'combined',
        'phases': results,
        'alarms_expected': alarms_expected
    }


def wait_for_alarm(alarm_name: str, environment: str = 'demo', timeout: int = 180) -> bool:
    """
    Wait for CloudWatch alarm to trigger.
    
    Requirements: 7.5 - Verify SNS notifications are delivered within 60 seconds
    
    Args:
        alarm_name: Alarm name (without environment prefix)
        environment: Environment name
        timeout: Timeout in seconds (default: 180)
        
    Returns:
        True if alarm triggered, False otherwise
    """
    print_section(f"Monitoring Alarm: {alarm_name}")
    
    cloudwatch = boto3.client('cloudwatch')
    full_alarm_name = f'{environment}-{alarm_name}'
    
    print_info(f"Waiting for alarm to trigger: {full_alarm_name}")
    print_info(f"Timeout: {timeout} seconds")
    print_info("Checking alarm state every 10 seconds...")
    
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        try:
            response = cloudwatch.describe_alarms(
                AlarmNames=[full_alarm_name]
            )
            
            alarms = response.get('MetricAlarms', [])
            
            if not alarms:
                print_error(f"Alarm not found: {full_alarm_name}")
                return False
            
            alarm = alarms[0]
            state = alarm['StateValue']
            state_reason = alarm.get('StateReason', 'No reason provided')
            state_updated = alarm.get('StateUpdatedTimestamp')
            
            elapsed = time.time() - start_time
            print(f"  [{elapsed:.1f}s] State: {state} - {state_reason}")
            
            if state == 'ALARM':
                print_success(f"\n✓ Alarm triggered after {elapsed:.1f} seconds")
                
                # Check if within 60 second requirement
                if elapsed <= 60:
                    print_success("✓ Alarm triggered within 60 second requirement")
                else:
                    print_warning(f"⚠ Alarm triggered after 60 second requirement ({elapsed:.1f}s)")
                
                return True
            
            # Wait before checking again
            time.sleep(10)
            
        except Exception as e:
            print_error(f"Failed to check alarm state: {str(e)}")
            return False
    
    print_error(f"\n✗ Alarm did not trigger within {timeout} seconds")
    return False


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Simulate data exfiltration attacks'
    )
    parser.add_argument(
        '--attack',
        type=str,
        required=True,
        choices=['high-volume', 'large-result-set', 'combined', 'all'],
        help='Attack type to simulate'
    )
    parser.add_argument(
        '--environment',
        type=str,
        default='demo',
        help='Environment name (default: demo)'
    )
    parser.add_argument(
        '--wait-for-alarm',
        action='store_true',
        help='Wait for alarm to trigger and verify'
    )
    parser.add_argument(
        '--timeout',
        type=int,
        default=180,
        help='Timeout in seconds for waiting for alarm (default: 180)'
    )
    
    args = parser.parse_args()
    
    try:
        if args.attack == 'high-volume':
            result = simulate_high_volume_attack(environment=args.environment)
            if args.wait_for_alarm:
                wait_for_alarm('high-query-volume', args.environment, args.timeout)
        
        elif args.attack == 'large-result-set':
            result = simulate_large_result_set_attack(environment=args.environment)
            if args.wait_for_alarm:
                wait_for_alarm('large-result-set', args.environment, args.timeout)
        
        elif args.attack == 'combined':
            result = simulate_combined_attack(environment=args.environment)
            if args.wait_for_alarm:
                print_section("Monitoring Alarms")
                print_info("Checking both alarms...")
                alarm1 = wait_for_alarm('high-query-volume', args.environment, args.timeout)
                alarm2 = wait_for_alarm('large-result-set', args.environment, args.timeout)
                
                if alarm1 and alarm2:
                    print_success("\n✓ Both alarms triggered successfully")
                elif alarm1 or alarm2:
                    print_warning("\n⚠ Only one alarm triggered")
                else:
                    print_error("\n✗ No alarms triggered")
        
        elif args.attack == 'all':
            # Run all attack types
            simulate_high_volume_attack(environment=args.environment)
            time.sleep(2)
            simulate_large_result_set_attack(environment=args.environment)
            time.sleep(2)
            simulate_combined_attack(environment=args.environment)
        
        print_success("\nSimulation complete!")
        
        print_section("Next Steps")
        print("1. Check CloudWatch console for alarm states")
        print("2. Check email for SNS notifications")
        print(f"3. View dashboard: https://console.aws.amazon.com/cloudwatch/home#dashboards:name={args.environment}-ai-agent-security")
        print("4. Review CloudWatch Logs for detailed query logs")
        
    except KeyboardInterrupt:
        print_warning("\n\nSimulation interrupted by user")
        sys.exit(1)
    except Exception as e:
        print_error(f"\n\nSimulation failed: {str(e)}")
        raise


if __name__ == '__main__':
    main()
