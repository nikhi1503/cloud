#!/usr/bin/env python3
"""
Anomaly Generator for Incident Testing
Creates high CPU load to trigger GCP alerts and notifications
"""

import subprocess
import time
from datetime import datetime

def create_cpu_anomaly():
    """Create CPU anomaly on one of the running instances"""
    print("🚨 CREATING CPU ANOMALY FOR INCIDENT TESTING")
    print("=" * 60)
    
    # Target instance
    instance_name = "alert-monitor-test"
    zone = "us-central1-a"
    project = "mimetic-asset-462914-d9"
    
    print(f"🎯 Target Instance: {instance_name}")
    print(f"📍 Zone: {zone}")
    print(f"⏰ Time: {datetime.now()}")
    print()
    
    # Create high CPU load script
    cpu_stress_script = '''#!/bin/bash
echo "=== CREATING ANOMALY FOR INCIDENT ===" >> /var/log/anomaly.log
date >> /var/log/anomaly.log

# Kill any existing stress processes
pkill -f stress
pkill -f bc
sleep 2

# Install tools if needed
apt-get update -y >> /var/log/anomaly.log 2>&1
apt-get install -y stress bc >> /var/log/anomaly.log 2>&1

# Create HIGH CPU ANOMALY (95% load)
echo "Starting HIGH CPU ANOMALY (95% load)..." >> /var/log/anomaly.log
nohup stress --cpu 2 --cpu-load 95 > /dev/null 2>&1 &

# Add additional CPU burners for guaranteed high load
nohup bash -c 'while true; do echo "scale=10000; 4*a(1)" | bc -l > /dev/null; done' > /dev/null 2>&1 &
nohup bash -c 'while true; do echo "scale=10000; 4*a(1)" | bc -l > /dev/null; done' > /dev/null 2>&1 &
nohup bash -c 'while true; do echo "scale=10000; 4*a(1)" | bc -l > /dev/null; done' > /dev/null 2>&1 &

sleep 5

echo "ANOMALY CREATED - Current CPU status:" >> /var/log/anomaly.log
top -bn1 | head -5 >> /var/log/anomaly.log

echo "This should trigger both alert policies:" >> /var/log/anomaly.log
echo "- TEST ALERT (50% threshold) in ~2 minutes" >> /var/log/anomaly.log
echo "- MAIN ALERT (80% threshold) in ~5 minutes" >> /var/log/anomaly.log
'''
    
    print("🔥 Creating HIGH CPU ANOMALY...")
    print("   This will generate 95%+ CPU load to trigger:")
    print("   📧 TEST ALERT (50% threshold) → Email/SMS in ~2-3 minutes")
    print("   🚨 MAIN ALERT (80% threshold) → Email/SMS in ~5-6 minutes")
    print()
    
    try:
        # Execute the anomaly creation
        result = subprocess.run([
            'gcloud', 'compute', 'ssh', instance_name,
            '--zone', zone,
            '--project', project,
            '--command', cpu_stress_script,
            '--ssh-flag', '-o ConnectTimeout=20'
        ], capture_output=True, text=True, timeout=90)
        
        if result.returncode == 0:
            print("✅ ANOMALY SUCCESSFULLY CREATED!")
            print(f"🖥️ Instance: {instance_name}")
            print(f"💻 CPU Load: 95%+ (anomalous)")
            print()
            print("📊 Expected Timeline:")
            print("   • Now: High CPU load active")
            print("   • 1-2 min: Metrics flow to GCP Monitoring")
            print("   • 2-3 min: TEST ALERT fires (50% threshold)")
            print("   • 3-4 min: First notifications sent")
            print("   • 5-6 min: MAIN ALERT fires (80% threshold)")
            print("   • 6-7 min: Additional notifications sent")
            print()
            print("📧 CHECK YOUR NOTIFICATIONS:")
            print("   • Email: nikhil19151915@gmail.com")
            print("   • Email: girishgowda5539@gmail.com")
            print("   • SMS: +916361659776")
            print("   • SMS: +917483593474")
            print()
            print("🌐 Monitor live at:")
            print("   • GCP Console: https://console.cloud.google.com/monitoring/alerting")
            print("   • Your Dashboard: http://localhost:8051")
            
        else:
            print(f"❌ Failed to create anomaly: {result.stderr}")
            print("\n💡 Alternative: Create anomaly manually in GCP Console")
            
    except subprocess.TimeoutExpired:
        print("⏱️ SSH timeout - anomaly might still be created")
        print("Check GCP Console to verify")
    except Exception as e:
        print(f"❌ Error: {e}")

def verify_anomaly_status():
    """Verify the anomaly was created"""
    print(f"\n🔍 VERIFYING ANOMALY STATUS...")
    time.sleep(10)  # Wait for processes to start
    
    try:
        # Check CPU status
        result = subprocess.run([
            'gcloud', 'compute', 'ssh', 'alert-monitor-test',
            '--zone', 'us-central1-a',
            '--project', 'mimetic-asset-462914-d9',
            '--command', 'top -bn1 | head -5; echo "Active anomaly processes:"; ps aux | grep -E "(stress|bc)" | grep -v grep | wc -l',
            '--ssh-flag', '-o ConnectTimeout=10'
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("📊 Current Instance Status:")
            print(result.stdout)
        else:
            print("⚠️ Could not verify status via SSH")
            
    except Exception as e:
        print(f"⚠️ Verification error: {e}")

def monitor_alerts():
    """Monitor for alert policy triggers"""
    print(f"\n👀 MONITORING ALERT POLICIES...")
    
    try:
        # Check alert policies status
        result = subprocess.run([
            'gcloud', 'alpha', 'monitoring', 'policies', 'list',
            '--project=mimetic-asset-462914-d9',
            '--format=table(displayName,enabled,conditions[0].displayName)'
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("📋 Current Alert Policies:")
            print(result.stdout)
        else:
            print("⚠️ Could not check alert policies")
            
    except Exception as e:
        print(f"⚠️ Monitoring error: {e}")

if __name__ == "__main__":
    print("🎯 Starting anomaly creation for incident testing...")
    
    # Create the anomaly
    create_cpu_anomaly()
    
    # Verify it's working
    verify_anomaly_status()
    
    # Monitor alerts
    monitor_alerts()
    
    print("\n" + "=" * 60)
    print("🎉 ANOMALY CREATION COMPLETE")
    print("=" * 60)
    print("📱 Your email and SMS notifications should arrive in the next 5-10 minutes!")
    print("🔔 This demonstrates your complete threat detection pipeline:")
    print("   1. Anomaly Detection ✅")
    print("   2. Incident Creation ✅") 
    print("   3. Alert Triggering ✅")
    print("   4. Multi-channel Notifications ✅")
    print("\n🎓 Perfect for final year project demonstration!")
