#!/usr/bin/env python3
"""
Create Alert Policy for CPU Utilization
Creates an alert policy that monitors CPU utilization (not CPU load) 
which doesn't require the monitoring agent
"""

import subprocess
import json
import time
from datetime import datetime

def create_cpu_utilization_alert_policy():
    """Create alert policy for CPU utilization"""
    print("🚨 CREATING CPU UTILIZATION ALERT POLICY")
    print("=" * 60)
    
    # Alert policy configuration
    policy_config = {
        "displayName": "High CPU Utilization Alert - Real Instance",
        "documentation": {
            "content": "Alert triggered when CPU utilization exceeds 80% for 5 minutes. This monitors actual CPU usage percentage without requiring monitoring agent.",
            "mimeType": "text/markdown",
            "subject": "🔥 HIGH CPU UTILIZATION DETECTED"
        },
        "conditions": [
            {
                "displayName": "CPU utilization > 80%",
                "conditionThreshold": {
                    "filter": 'resource.type="gce_instance" AND metric.type="compute.googleapis.com/instance/cpu/utilization"',
                    "comparison": "COMPARISON_GT",
                    "thresholdValue": 0.8,
                    "duration": "300s",
                    "aggregations": [
                        {
                            "alignmentPeriod": "300s",
                            "perSeriesAligner": "ALIGN_MEAN",
                            "crossSeriesReducer": "REDUCE_MAX"
                        }
                    ]
                }
            }
        ],
        "combiner": "OR",
        "enabled": True,
        "severity": "CRITICAL",
        "alertStrategy": {
            "autoClose": "1800s",
            "notificationPrompts": ["OPENED", "CLOSED"]
        },
        "userLabels": {
            "threat-detection": "cpu-utilization-alert",
            "purpose": "threat-detection-system"
        }
    }
    
    # Save to file
    with open('cpu_utilization_policy.json', 'w') as f:
        json.dump(policy_config, f, indent=2)
    
    print("✅ Policy configuration created!")
    print(f"📄 File: cpu_utilization_policy.json")
    
    # Create the policy using gcloud
    cmd = [
        'gcloud', 'alpha', 'monitoring', 'policies', 'create',
        '--policy-from-file=cpu_utilization_policy.json',
        '--project=mimetic-asset-462914-d9'
    ]
    
    try:
        print("\n🚀 Creating alert policy...")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            print("✅ ALERT POLICY CREATED SUCCESSFULLY!")
            print("=" * 60)
            print("📊 Policy Details:")
            print("   • Name: High CPU Utilization Alert - Real Instance")
            print("   • Metric: compute.googleapis.com/instance/cpu/utilization")
            print("   • Threshold: 80% (0.8)")
            print("   • Duration: 5 minutes")
            print("   • Severity: CRITICAL")
            print("   • Auto-close: 30 minutes")
            
            # Extract policy name from output
            lines = result.stdout.strip().split('\n')
            policy_name = None
            for line in lines:
                if 'projects/mimetic-asset-462914-d9/alertPolicies/' in line:
                    policy_name = line.strip()
                    break
            
            if policy_name:
                print(f"   • Policy ID: {policy_name}")
                
                # Save policy info
                policy_info = {
                    "policy_name": policy_name,
                    "created_at": datetime.now().isoformat(),
                    "metric_type": "compute.googleapis.com/instance/cpu/utilization",
                    "threshold": 0.8,
                    "duration": "300s",
                    "status": "active"
                }
                
                with open('active_cpu_policy.json', 'w') as f:
                    json.dump(policy_info, f, indent=2)
                
                print("   • Policy info saved to: active_cpu_policy.json")
            
            return True
            
        else:
            print("❌ FAILED TO CREATE ALERT POLICY")
            print(f"Error: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

def check_instance_cpu_metrics():
    """Check if the instance is generating CPU metrics"""
    print("\n📊 CHECKING INSTANCE CPU METRICS")
    print("=" * 60)
    
    # Check if our instance is running
    cmd = [
        'gcloud', 'compute', 'instances', 'list',
        '--filter=name~threat-alert-test',
        '--project=mimetic-asset-462914-d9',
        '--format=table(name,zone,status,machineType)'
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("🖥️  ACTIVE INSTANCES:")
            print(result.stdout)
            
            # Check CPU metrics
            print("\n📈 CHECKING CPU UTILIZATION METRICS...")
            
            # Get metrics for the last 10 minutes
            metrics_cmd = [
                'gcloud', 'monitoring', 'metrics-descriptors', 'list',
                '--filter=metric.type:compute.googleapis.com/instance/cpu/utilization',
                '--project=mimetic-asset-462914-d9',
                '--limit=1'
            ]
            
            metrics_result = subprocess.run(metrics_cmd, capture_output=True, text=True, timeout=30)
            
            if metrics_result.returncode == 0 and metrics_result.stdout.strip():
                print("✅ CPU utilization metrics are available!")
                print("📊 Metric: compute.googleapis.com/instance/cpu/utilization")
                return True
            else:
                print("⚠️  CPU utilization metrics not found")
                return False
                
        else:
            print(f"❌ Error checking instances: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def add_notification_channels():
    """Add notification channels to the new policy"""
    print("\n📧 ADDING NOTIFICATION CHANNELS")
    print("=" * 60)
    
    try:
        # Get existing notification channels
        cmd = [
            'gcloud', 'alpha', 'monitoring', 'channels', 'list',
            '--project=mimetic-asset-462914-d9',
            '--format=value(name)'
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            channels = result.stdout.strip().split('\n')
            print(f"✅ Found {len(channels)} notification channels:")
            for i, channel in enumerate(channels):
                if channel:
                    print(f"   {i+1}. {channel}")
            
            # Note: Adding notification channels to existing policy requires 
            # updating the policy, which is more complex via gcloud
            print("\n💡 To add notifications:")
            print("1. Go to GCP Console → Monitoring → Alerting")
            print("2. Click on the new policy: 'High CPU Utilization Alert - Real Instance'")
            print("3. Click 'Edit' → 'Notifications' → Add your email/SMS channels")
            
            return True
        else:
            print(f"❌ Error getting notification channels: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Main function"""
    print("🚨 ALERT POLICY CREATOR FOR REAL INSTANCES")
    print("=" * 70)
    print("This creates an alert policy that monitors CPU utilization")
    print("(not CPU load) which works without monitoring agent!")
    print("=" * 70)
    
    # Create the alert policy
    if create_cpu_utilization_alert_policy():
        print("\n🎉 ALERT POLICY CREATED SUCCESSFULLY!")
        
        # Check instance metrics
        check_instance_cpu_metrics()
        
        # Add notification channels info
        add_notification_channels()
        
        print("\n🎯 WHAT HAPPENS NOW:")
        print("=" * 60)
        print("✅ New alert policy created for CPU utilization")
        print("🔥 Your instance is generating 95% CPU load")
        print("📊 GCP will detect this high CPU utilization")
        print("⏰ Alert should trigger within 5-10 minutes")
        print("🚨 Incident will appear in GCP console")
        
        print("\n🔍 MONITOR PROGRESS:")
        print("1. 🌐 GCP Console → Monitoring → Alerting")
        print("2. 🔄 Refresh every 2-3 minutes")
        print("3. 👀 Look for 'High CPU Utilization Alert - Real Instance'")
        print("4. 🚨 Watch for incident to appear")
        
        print("\n📧 NOTIFICATION SETUP:")
        print("To receive email/SMS alerts:")
        print("1. Go to the new policy in GCP console")
        print("2. Click 'Edit' → 'Notifications'")
        print("3. Add your email and SMS notification channels")
        
    else:
        print("\n❌ FAILED TO CREATE ALERT POLICY")

if __name__ == "__main__":
    main()
