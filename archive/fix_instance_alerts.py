#!/usr/bin/env python3
"""
Fix Instance Alert Connection
Restart CPU stress and ensure monitoring works
"""

import subprocess
import time
from datetime import datetime

def fix_instance_monitoring():
    print("🔧 FIXING INSTANCE ALERT CONNECTION")
    print("=" * 50)
    
    instance_name = "alert-test-1752918414"
    zone = "us-east1-b"
    
    print(f"📝 Instance: {instance_name}")
    print(f"📍 Zone: {zone}")
    print(f"⏰ Time: {datetime.now()}")
    print()
    
    # Enhanced startup script with persistent CPU load
    fix_script = '''#!/bin/bash
echo "=== FIXING ALERT CONNECTION ===" >> /var/log/fix.log
date >> /var/log/fix.log

# Kill any existing stress processes
pkill -f stress
sleep 2

# Install monitoring agent if not present
if ! command -v google-cloud-ops-agent &> /dev/null; then
    echo "Installing monitoring agent..." >> /var/log/fix.log
    curl -sSO https://dl.google.com/cloudagents/add-google-cloud-ops-agent-repo.sh
    sudo bash add-google-cloud-ops-agent-repo.sh --also-install
    sudo systemctl enable google-cloud-ops-agent
    sudo systemctl start google-cloud-ops-agent
fi

# Ensure stress is installed
apt-get update -y >> /var/log/fix.log 2>&1
apt-get install -y stress >> /var/log/fix.log 2>&1

# Start PERSISTENT high CPU load (no timeout)
echo "Starting PERSISTENT CPU stress..." >> /var/log/fix.log
nohup stress --cpu 1 --cpu-load 85 > /dev/null 2>&1 &

# Also run a simple CPU burner as backup
nohup bash -c 'while true; do echo "scale=5000; 4*a(1)" | bc -l > /dev/null; done' > /dev/null 2>&1 &

# Log CPU status every 30 seconds
nohup bash -c 'while true; do 
    echo "$(date): CPU Load: $(uptime | awk -F"load average:" "{print $2}")" >> /var/log/fix.log
    top -bn1 | grep "Cpu(s)" >> /var/log/fix.log
    sleep 30
done' > /dev/null 2>&1 &

echo "Fix script completed!" >> /var/log/fix.log
'''
    
    print("🚀 Applying fix to instance...")
    print("   • Installing/restarting monitoring agent")  
    print("   • Starting PERSISTENT CPU stress (85% load)")
    print("   • Adding backup CPU burner")
    print("   • Setting up continuous monitoring")
    print()
    
    try:
        # Apply the fix via SSH
        result = subprocess.run([
            'gcloud', 'compute', 'ssh', instance_name,
            '--zone', zone,
            '--project', 'mimetic-asset-462914-d9',
            '--command', fix_script,
            '--ssh-flag', '-o ConnectTimeout=20'
        ], capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            print("✅ Fix applied successfully!")
            print()
            print("🔥 PERSISTENT CPU load now running:")
            print("   • 85% CPU stress (no timeout)")
            print("   • Backup CPU burner running")
            print("   • Monitoring agent active")
            print()
            
            # Check immediate status
            print("📊 Checking immediate CPU status...")
            time.sleep(5)
            
            status_result = subprocess.run([
                'gcloud', 'compute', 'ssh', instance_name,
                '--zone', zone,
                '--project', 'mimetic-asset-462914-d9',
                '--command', 'top -bn1 | head -3; ps aux | grep stress | grep -v grep',
                '--ssh-flag', '-o ConnectTimeout=10'
            ], capture_output=True, text=True, timeout=30)
            
            if status_result.returncode == 0:
                print("Current status:")
                print(status_result.stdout)
            
            print()
            print("⏰ ALERT TIMELINE (starting now):")
            print("   • Now: High CPU load active")
            print("   • 2-3 min: Metrics appear in GCP")
            print("   • 4-5 min: TEST alert triggers (50%)")
            print("   • 6-7 min: MAIN alert triggers (80%)")
            print()
            print("🔔 Check notifications in 5-10 minutes!")
            
        else:
            print(f"❌ Failed to apply fix: {result.stderr}")
            print("\n💡 Manual fix needed:")
            print(f"   ssh into the instance and run stress manually")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n💡 Try manual approach:")
        print(f"   gcloud compute ssh {instance_name} --zone {zone}")
        print("   Then run: stress --cpu 1 --cpu-load 85 &")

def check_metrics_connection():
    print("\n📈 CHECKING METRICS CONNECTION...")
    
    try:
        # Check if metrics are flowing
        result = subprocess.run([
            'gcloud', 'monitoring', 'metrics', 'list',
            '--project=mimetic-asset-462914-d9',
            '--filter=metric.type="compute.googleapis.com/instance/cpu/utilization"',
            '--limit=1'
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("✅ CPU utilization metric is available")
        else:
            print("⚠️ CPU metric check failed")
            
    except Exception as e:
        print(f"⚠️ Could not check metrics: {e}")

if __name__ == "__main__":
    fix_instance_monitoring()
    check_metrics_connection()
