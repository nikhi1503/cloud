#!/usr/bin/env python3
"""
Simple Instance Creator for Alert Testing
Creates a small instance to test alert notifications
"""

import subprocess
import time
from datetime import datetime

def create_simple_test_instance():
    print("🚀 CREATING SIMPLE TEST INSTANCE FOR ALERTS")
    print("=" * 60)
    
    timestamp = int(time.time())
    instance_name = f"alert-test-{timestamp}"
    
    print(f"📝 Instance: {instance_name}")
    print(f"🌍 Zone: us-east1-b (different from previous attempts)")
    print(f"💻 Type: e2-micro (smallest, lowest cost)")
    print(f"⏰ Time: {datetime.now()}")
    print()
    
    # Simple startup script for light CPU load
    startup_script = '''#!/bin/bash
echo "Starting alert test instance..." > /var/log/startup.log
date >> /var/log/startup.log

# Install stress tool
apt-get update -y
apt-get install -y stress

# Create moderate CPU load (70-80% to trigger our 50% test alert)
echo "Starting CPU stress test..." >> /var/log/startup.log
stress --cpu 1 --cpu-load 75 --timeout 900s &

# Log status every minute
while true; do
    echo "$(date): CPU stress running - $(uptime)" >> /var/log/startup.log
    sleep 60
done &
'''
    
    # Create instance command
    create_cmd = [
        'gcloud', 'compute', 'instances', 'create', instance_name,
        '--zone=us-east1-b',
        '--machine-type=e2-micro',
        '--image-family=debian-11',
        '--image-project=debian-cloud',
        '--metadata', f'startup-script={startup_script}',
        '--project=mimetic-asset-462914-d9',
        '--tags=alert-test'
    ]
    
    print("🛠️ Creating instance...")
    print("   This will create ~75% CPU load to trigger alerts")
    print("   Expected cost: ~$0.10 for testing")
    print()
    
    try:
        result = subprocess.run(create_cmd, capture_output=True, text=True, timeout=120)
        
        if result.returncode == 0:
            print("✅ SUCCESS! Instance created successfully!")
            print(f"🖥️ Instance: {instance_name}")
            print(f"📍 Zone: us-east1-b")
            print(f"💾 Type: e2-micro")
            print()
            print("🔥 CPU stress will start automatically and should:")
            print("   • Generate ~75% CPU load")
            print("   • Trigger TEST ALERT (50% threshold) in ~2 minutes")
            print("   • Trigger MAIN ALERT (80% threshold) in ~5 minutes")
            print()
            print("📧 CHECK YOUR EMAIL AND SMS NOW!")
            print("   • nikhil19151915@gmail.com")
            print("   • girishgowda5539@gmail.com") 
            print("   • SMS: +916361659776")
            print("   • SMS: +917483593474")
            print()
            print("⏰ Timeline:")
            print("   • Now: Instance starting")
            print("   • 1-2 min: CPU stress begins")
            print("   • 3-4 min: TEST alert triggers (50%)")
            print("   • 6-7 min: MAIN alert triggers (80%)")
            print()
            print("🌐 Monitor at: https://console.cloud.google.com/monitoring/alerting")
            
        else:
            print(f"❌ Failed to create instance")
            print(f"Error: {result.stderr}")
            print()
            print("💡 Alternative: Create instance manually in GCP Console")
            print("   • Go to: https://console.cloud.google.com/compute/instances")
            print("   • Click 'Create Instance'")
            print("   • Choose e2-micro in us-east1-b")
            print("   • Run CPU-intensive tasks after creation")
            
    except subprocess.TimeoutExpired:
        print("⏱️ Command timed out - instance might still be creating")
        print("Check GCP Console to see if instance was created")
    except Exception as e:
        print(f"❌ Error: {e}")

def check_instance_status():
    print("\n🔍 CHECKING INSTANCE STATUS...")
    try:
        result = subprocess.run([
            'gcloud', 'compute', 'instances', 'list',
            '--project=mimetic-asset-462914-d9',
            '--format=table(name,zone,status,machineType.basename())'
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print(result.stdout)
        else:
            print("Could not list instances")
    except:
        print("Error checking instances")

if __name__ == "__main__":
    create_simple_test_instance()
    check_instance_status()
