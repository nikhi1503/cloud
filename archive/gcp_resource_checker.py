#!/usr/bin/env python3
"""
Simple GCP Resource Checker using gcloud commands
"""

import subprocess
import json
import time

def run_gcloud_command(cmd, timeout=30):
    """Run a gcloud command with timeout"""
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "Command timed out"
    except Exception as e:
        return -1, "", str(e)

def check_instances():
    """Check GCP compute instances"""
    print("🖥️ CHECKING GCP COMPUTE INSTANCES")
    print("=" * 50)
    
    cmd = [
        'gcloud', 'compute', 'instances', 'list',
        '--project=mimetic-asset-462914-d9',
        '--format=json'
    ]
    
    returncode, stdout, stderr = run_gcloud_command(cmd)
    
    if returncode == 0:
        try:
            instances = json.loads(stdout) if stdout.strip() else []
            if instances:
                print(f"✅ Found {len(instances)} instance(s):")
                for i, instance in enumerate(instances, 1):
                    print(f"  {i}. {instance['name']}")
                    print(f"     Zone: {instance['zone'].split('/')[-1]}")
                    print(f"     Status: {instance['status']}")
                    print(f"     Machine Type: {instance['machineType'].split('/')[-1]}")
                    print()
            else:
                print("ℹ️ No instances found")
        except json.JSONDecodeError:
            print("⚠️ Could not parse instance data")
            print(f"Raw output: {stdout[:200]}...")
    else:
        print(f"❌ Error checking instances: {stderr}")

def check_alert_policies():
    """Check GCP monitoring alert policies"""
    print("🚨 CHECKING GCP ALERT POLICIES")
    print("=" * 50)
    
    cmd = [
        'gcloud', 'alpha', 'monitoring', 'policies', 'list',
        '--project=mimetic-asset-462914-d9',
        '--format=json'
    ]
    
    returncode, stdout, stderr = run_gcloud_command(cmd)
    
    if returncode == 0:
        try:
            policies = json.loads(stdout) if stdout.strip() else []
            if policies:
                print(f"✅ Found {len(policies)} alert policy/policies:")
                for i, policy in enumerate(policies, 1):
                    print(f"  {i}. {policy.get('displayName', 'Unnamed Policy')}")
                    print(f"     Enabled: {policy.get('enabled', 'Unknown')}")
                    if 'conditions' in policy:
                        print(f"     Conditions: {len(policy['conditions'])}")
                    print()
            else:
                print("ℹ️ No alert policies found")
        except json.JSONDecodeError:
            print("⚠️ Could not parse policy data")
            print(f"Raw output: {stdout[:200]}...")
    else:
        print(f"❌ Error checking alert policies: {stderr}")

def check_monitoring_channels():
    """Check notification channels"""
    print("📢 CHECKING NOTIFICATION CHANNELS")
    print("=" * 50)
    
    cmd = [
        'gcloud', 'alpha', 'monitoring', 'channels', 'list',
        '--project=mimetic-asset-462914-d9',
        '--format=json'
    ]
    
    returncode, stdout, stderr = run_gcloud_command(cmd)
    
    if returncode == 0:
        try:
            channels = json.loads(stdout) if stdout.strip() else []
            if channels:
                print(f"✅ Found {len(channels)} notification channel(s):")
                for i, channel in enumerate(channels, 1):
                    print(f"  {i}. {channel.get('displayName', 'Unnamed Channel')}")
                    print(f"     Type: {channel.get('type', 'Unknown')}")
                    print(f"     Enabled: {channel.get('enabled', 'Unknown')}")
                    print()
            else:
                print("ℹ️ No notification channels found")
        except json.JSONDecodeError:
            print("⚠️ Could not parse channel data")
            print(f"Raw output: {stdout[:200]}...")
    else:
        print(f"❌ Error checking notification channels: {stderr}")

def main():
    print("🔍 GCP RESOURCE CHECKER")
    print("=" * 60)
    print(f"📅 Date: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🏗️ Project: mimetic-asset-462914-d9")
    print()
    
    check_instances()
    print()
    check_alert_policies()
    print()
    check_monitoring_channels()
    
    print("=" * 60)
    print("✅ GCP resource check complete!")

if __name__ == "__main__":
    main()
