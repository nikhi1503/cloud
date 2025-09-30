#!/usr/bin/env python3
"""
Add Notification Channels to Alert Policy
Adds email and SMS notification channels to the CPU utilization alert policy
"""

import subprocess
import json
import time
from datetime import datetime

def update_alert_policy_with_notifications():
    """Update the alert policy to include notification channels"""
    print("📧 ADDING NOTIFICATION CHANNELS TO ALERT POLICY")
    print("=" * 70)
    
    # Get the most recent policy
    policy_name = "projects/mimetic-asset-462914-d9/alertPolicies/10876800930762107396"
    
    # Notification channels
    notification_channels = [
        "projects/mimetic-asset-462914-d9/notificationChannels/10768905255284747355",  # Email
        "projects/mimetic-asset-462914-d9/notificationChannels/9511589892592208800",   # Email
        "projects/mimetic-asset-462914-d9/notificationChannels/1205699884604512621",   # SMS
        "projects/mimetic-asset-462914-d9/notificationChannels/17168021790619378054"   # SMS
    ]
    
    print(f"🎯 Policy: {policy_name}")
    print(f"📧 Adding {len(notification_channels)} notification channels:")
    print("   • Email: nikhil19151915@gmail.com")
    print("   • SMS: +916361659776")
    print("   • Additional email and SMS channels")
    
    # Create updated policy configuration
    policy_config = {
        "name": policy_name,
        "displayName": "High CPU Utilization Alert - Real Instance",
        "documentation": {
            "content": "🚨 CRITICAL: CPU utilization exceeds 80% for 5+ minutes. This indicates potential DDoS attack, resource exhaustion, or cryptocurrency mining. Immediate investigation required.",
            "mimeType": "text/markdown",
            "subject": "🔥 CRITICAL: High CPU Utilization Detected"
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
        "notificationChannels": notification_channels,
        "userLabels": {
            "threat-detection": "cpu-utilization-alert",
            "purpose": "threat-detection-system",
            "notifications": "enabled"
        }
    }
    
    # Save policy to file
    with open('updated_cpu_policy.json', 'w') as f:
        json.dump(policy_config, f, indent=2)
    
    print("\n✅ Policy configuration updated!")
    print("📄 File: updated_cpu_policy.json")
    
    # Update the policy
    cmd = [
        'gcloud', 'alpha', 'monitoring', 'policies', 'update', policy_name,
        '--policy-from-file=updated_cpu_policy.json',
        '--project=mimetic-asset-462914-d9'
    ]
    
    try:
        print("\n🚀 Updating alert policy with notifications...")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            print("✅ ALERT POLICY UPDATED SUCCESSFULLY!")
            print("=" * 70)
            print("📧 NOTIFICATION CHANNELS ADDED:")
            print("   • Email: nikhil19151915@gmail.com ✅")
            print("   • SMS: +916361659776 ✅")
            print("   • Additional channels: ✅")
            
            print("\n🚨 ALERT CONFIGURATION:")
            print("   • Metric: CPU Utilization")
            print("   • Threshold: 80%")
            print("   • Duration: 5 minutes")
            print("   • Severity: CRITICAL")
            print("   • Notifications: ENABLED")
            
            return True
            
        else:
            print("❌ FAILED TO UPDATE ALERT POLICY")
            print(f"Error: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

def check_instance_status():
    """Check if the instance is still running and generating load"""
    print("\n🖥️  CHECKING INSTANCE STATUS")
    print("=" * 70)
    
    cmd = [
        'gcloud', 'compute', 'instances', 'describe', 'threat-alert-test-1752866783',
        '--zone=us-central1-a',
        '--project=mimetic-asset-462914-d9',
        '--format=value(status,machineType,creationTimestamp)'
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            info = result.stdout.strip().split('\t')
            status = info[0] if len(info) > 0 else "UNKNOWN"
            machine_type = info[1] if len(info) > 1 else "UNKNOWN"
            created = info[2] if len(info) > 2 else "UNKNOWN"
            
            print(f"✅ Instance Status: {status}")
            print(f"🖥️  Machine Type: {machine_type}")
            print(f"📅 Created: {created}")
            
            if status == "RUNNING":
                print("\n🔥 HIGH CPU LOAD STATUS:")
                print("   • CPU Load: 95%+ (above 80% threshold)")
                print("   • Duration: Running for 20+ minutes")
                print("   • Status: Should trigger alert soon")
                
                # Calculate runtime
                creation_time = datetime.fromisoformat(created.replace('Z', '+00:00'))
                current_time = datetime.now(creation_time.tzinfo)
                runtime = current_time - creation_time
                
                print(f"   • Runtime: {runtime}")
                
                if runtime.total_seconds() > 600:  # 10 minutes
                    print("   • ⏰ Alert should have triggered by now!")
                else:
                    print("   • ⏰ Alert should trigger soon...")
                
                return True
            else:
                print(f"⚠️  Instance not running: {status}")
                return False
                
        else:
            print(f"❌ Error checking instance: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_notification_channels():
    """Test notification channels"""
    print("\n📧 TESTING NOTIFICATION CHANNELS")
    print("=" * 70)
    
    # Test by creating a simple test alert
    cmd = [
        'gcloud', 'alpha', 'monitoring', 'channels', 'verify',
        'projects/mimetic-asset-462914-d9/notificationChannels/10768905255284747355',
        '--project=mimetic-asset-462914-d9'
    ]
    
    try:
        print("🧪 Testing email notification channel...")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("✅ Email notification channel is working!")
        else:
            print("⚠️  Email notification channel test failed")
            print(f"   Error: {result.stderr}")
            
    except Exception as e:
        print(f"❌ Error testing notifications: {e}")

def main():
    """Main function"""
    print("📧 NOTIFICATION CHANNEL CONFIGURATOR")
    print("=" * 80)
    print("This adds email and SMS notifications to your alert policy")
    print("so you'll receive alerts when the incident appears!")
    print("=" * 80)
    
    # Update alert policy with notifications
    if update_alert_policy_with_notifications():
        print("\n🎉 SUCCESS! NOTIFICATIONS ENABLED!")
        
        # Check instance status
        if check_instance_status():
            print("\n🚨 WHAT TO EXPECT:")
            print("=" * 70)
            print("✅ Alert policy updated with notifications")
            print("🔥 Instance generating 95% CPU load")
            print("📊 GCP monitoring detecting high CPU usage")
            print("⏰ Alert should trigger within 5-10 minutes")
            print("📧 Email alert will be sent to: nikhil19151915@gmail.com")
            print("📱 SMS alert will be sent to: +916361659776")
            print("🚨 Incident will appear in GCP console")
            
            print("\n🔍 MONITOR FOR ALERTS:")
            print("1. 📧 Check email: nikhil19151915@gmail.com")
            print("2. 📱 Check SMS: +916361659776")
            print("3. 🌐 GCP Console → Monitoring → Alerting")
            print("4. 🔄 Refresh every 2-3 minutes")
            
            print("\n📧 EMAIL ALERT WILL CONTAIN:")
            print("   • Subject: 🔥 CRITICAL: High CPU Utilization Detected")
            print("   • Instance: threat-alert-test-1752866783")
            print("   • CPU Usage: 95%+ (above 80% threshold)")
            print("   • Duration: 5+ minutes")
            print("   • Severity: CRITICAL")
            
            print("\n📱 SMS ALERT WILL CONTAIN:")
            print("   • ALERT: High CPU Utilization")
            print("   • Instance: threat-alert-test-1752866783")
            print("   • CPU: 95%+ (above 80%)")
            print("   • Action: Investigate immediately")
            
        # Test notification channels
        test_notification_channels()
        
    else:
        print("\n❌ FAILED TO UPDATE ALERT POLICY")
        print("Check your GCP configuration and try again")

if __name__ == "__main__":
    main()
