#!/usr/bin/env python3
"""
Simple GCP Real-time Data Test
"""

import subprocess
import json
from datetime import datetime, timedelta

def test_gcp_realtime():
    print("🔍 Testing GCP Real-time Data Access")
    print("=" * 40)
    
    project_id = "mimetic-asset-462914-d9"
    
    # Test 1: Instance status
    print("1. Checking instance status...")
    try:
        result = subprocess.run([
            'gcloud', 'compute', 'instances', 'list',
            '--project', project_id,
            '--format', 'json'
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            instances = json.loads(result.stdout)
            for instance in instances:
                name = instance.get('name', 'Unknown')
                status = instance.get('status', 'Unknown')
                print(f"   ✅ Instance: {name} - Status: {status}")
        else:
            print(f"   ❌ Failed: {result.stderr}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 2: Recent CPU metrics
    print("\n2. Checking recent CPU metrics...")
    try:
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(minutes=10)
        
        start_str = start_time.strftime('%Y-%m-%dT%H:%M:%SZ')
        end_str = end_time.strftime('%Y-%m-%dT%H:%M:%SZ')
        
        result = subprocess.run([
            'gcloud', 'monitoring', 'time-series', 'list',
            '--project', project_id,
            '--filter', 'metric.type="compute.googleapis.com/instance/cpu/utilization"',
            '--interval-end-time', end_str,
            '--interval-start-time', start_str,
            '--limit', '5',
            '--format', 'json'
        ], capture_output=True, text=True, timeout=15)
        
        if result.returncode == 0 and result.stdout.strip():
            metrics = json.loads(result.stdout)
            if metrics:
                print(f"   ✅ Found {len(metrics)} metric series")
                for i, metric in enumerate(metrics[:2]):  # Show first 2
                    resource = metric.get('resource', {}).get('labels', {})
                    instance_name = resource.get('instance_name', 'Unknown')
                    points = metric.get('points', [])
                    if points:
                        latest = points[0]
                        cpu_val = float(latest.get('value', {}).get('doubleValue', 0)) * 100
                        print(f"   📊 {instance_name}: {cpu_val:.2f}% CPU")
            else:
                print("   ⚠️ No metrics data returned")
        else:
            print(f"   ❌ Metrics query failed: {result.stderr}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 3: Alert policies
    print("\n3. Checking alert policies...")
    try:
        result = subprocess.run([
            'gcloud', 'alpha', 'monitoring', 'policies', 'list',
            '--project', project_id,
            '--format', 'json'
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            policies = json.loads(result.stdout)
            print(f"   ✅ Found {len(policies)} alert policies")
            for policy in policies:
                name = policy.get('displayName', 'Unknown')
                enabled = policy.get('enabled', False)
                print(f"   📋 {name}: {'ENABLED' if enabled else 'DISABLED'}")
        else:
            print(f"   ❌ Failed: {result.stderr}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n✅ GCP Real-time Data Test Complete!")

if __name__ == "__main__":
    test_gcp_realtime()
