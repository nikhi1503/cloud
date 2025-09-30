#!/usr/bin/env python3
"""
Create Properly Configured Alert Test Instance
With monitoring agent and persistent CPU load
"""

import subprocess
import time
from datetime import datetime

def create_monitoring_instance():
    print("🚀 CREATING PROPERLY CONFIGURED ALERT INSTANCE")
    print("=" * 60)
    
    timestamp = int(time.time())
    instance_name = f"monitor-test-{timestamp}"
    
    print(f"📝 Instance: {instance_name}")
    print(f"🌍 Zone: us-central1-a (different zone)")
    print(f"💻 Type: e2-small (better for monitoring)")
    print(f"⏰ Time: {datetime.now()}")
    print()
    
    # Enhanced startup script with monitoring agent
    startup_script = '''#!/bin/bash
echo "=== MONITORING INSTANCE STARTUP ===" > /var/log/startup.log
date >> /var/log/startup.log

# Update system
apt-get update -y >> /var/log/startup.log 2>&1

# Install monitoring agent first
echo "Installing Google Cloud Ops Agent..." >> /var/log/startup.log
curl -sSO https://dl.google.com/cloudagents/add-google-cloud-ops-agent-repo.sh
bash add-google-cloud-ops-agent-repo.sh --also-install >> /var/log/startup.log 2>&1

# Enable and start monitoring
systemctl enable google-cloud-ops-agent >> /var/log/startup.log 2>&1
systemctl start google-cloud-ops-agent >> /var/log/startup.log 2>&1

# Wait for agent to initialize
sleep 10

# Install stress testing tool
echo "Installing stress tool..." >> /var/log/startup.log
apt-get install -y stress >> /var/log/startup.log 2>&1

# Start PERSISTENT high CPU load
echo "Starting PERSISTENT CPU stress (90% load)..." >> /var/log/startup.log
nohup stress --cpu 1 --cpu-load 90 > /dev/null 2>&1 &

# Also start a simple CPU burner as backup
nohup bash -c 'while true; do echo "scale=5000; 4*a(1)" | bc -l > /dev/null 2>&1; done' > /dev/null 2>&1 &

# Log status every minute
nohup bash -c 'while true; do
    echo "$(date): CPU Status:" >> /var/log/startup.log
    top -bn1 | grep "Cpu(s)" >> /var/log/startup.log
    uptime >> /var/log/startup.log
    echo "---" >> /var/log/startup.log
    sleep 60
done' > /dev/null 2>&1 &

echo "Startup completed - high CPU load running!" >> /var/log/startup.log
'''
    
    # Create instance with proper configuration
    create_cmd = [
        'gcloud', 'compute', 'instances', 'create', instance_name,
        '--zone=us-central1-a',
        '--machine-type=e2-small',  # Slightly larger for better monitoring
        '--image-family=debian-11',
        '--image-project=debian-cloud',
        '--boot-disk-size=20GB',
        '--metadata', f'startup-script={startup_script}',
        '--project=mimetic-asset-462914-d9',
        '--scopes=https://www.googleapis.com/auth/monitoring.write,https://www.googleapis.com/auth/logging.write',
        '--tags=monitoring-test',
        '--maintenance-policy=MIGRATE'
    ]
    
    print("🛠️ Creating monitoring-enabled instance...")
    print("   • Installing Google Cloud Ops Agent")
    print("   • Setting up 90% CPU stress load")
    print("   • Enabling monitoring scopes")
    print("   • Using e2-small for better performance")
    print()
    
    try:
        result = subprocess.run(create_cmd, capture_output=True, text=True, timeout=180)
        
        if result.returncode == 0:
            print("✅ SUCCESS! Monitoring instance created!")
            print(f"🖥️ Instance: {instance_name}")
            print(f"📍 Zone: us-central1-a")
            print(f"💾 Type: e2-small")
            print(f"🔧 Scopes: Monitoring + Logging enabled")
            print()
            print("⏳ Initialization timeline:")
            print("   • 0-1 min: Instance boots")
            print("   • 1-2 min: Monitoring agent installs")
            print("   • 2-3 min: CPU stress begins (90% load)")
            print("   • 3-5 min: Metrics start flowing to GCP")
            print("   • 5-7 min: TEST alert triggers (50%)")
            print("   • 7-9 min: MAIN alert triggers (80%)")
            print()
            print("🔔 NOTIFICATIONS EXPECTED IN 5-10 MINUTES:")
            print("   📧 nikhil19151915@gmail.com")
            print("   📧 girishgowda5539@gmail.com")
            print("   📱 SMS: +916361659776")
            print("   📱 SMS: +917483593474")
            print()
            print("📊 Monitor at:")
            print("   • GCP Console: https://console.cloud.google.com/monitoring/alerting")
            print("   • Instance: https://console.cloud.google.com/compute/instances")
            
            return instance_name
            
        else:
            print(f"❌ Failed to create instance")
            print(f"Error: {result.stderr}")
            return None
            
    except subprocess.TimeoutExpired:
        print("⏱️ Creation timed out - check GCP Console")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def verify_instance_status(instance_name):
    if not instance_name:
        return
        
    print(f"\n🔍 VERIFYING INSTANCE STATUS...")
    time.sleep(10)  # Wait a bit for instance to initialize
    
    try:
        result = subprocess.run([
            'gcloud', 'compute', 'instances', 'list',
            '--project=mimetic-asset-462914-d9',
            f'--filter=name={instance_name}',
            '--format=table(name,zone,status,machineType.basename())'
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("Instance status:")
            print(result.stdout)
        else:
            print("Could not verify instance status")
    except:
        print("Error checking instance status")

if __name__ == "__main__":
    instance_name = create_monitoring_instance()
    verify_instance_status(instance_name)
