#!/usr/bin/env python3
"""
QUOTA-AWARE PANEL DEMO - Multiple region fallback
"""

import subprocess
import time
from datetime import datetime

timestamp = int(time.time())
instance_name = f"panel-alert-{timestamp}"

print("🚨 CREATING QUOTA-AWARE PANEL DEMO ALERT")
print("=" * 50)
print(f"🖥️ Instance: {instance_name}")
print("⏰ Alert will trigger in 5-8 minutes")
print("📧 nikhil19151915@gmail.com")
print("📱 +916361659776")

# Lightweight startup script
startup_script = """#!/bin/bash
apt-get update -y > /dev/null 2>&1
apt-get install -y stress > /dev/null 2>&1
echo "🔥 STARTING CPU STRESS FOR DEMO" | logger
stress --cpu 1 --timeout 1800s &
"""

# Try multiple regions/zones with different machine types
configs = [
    {'zone': 'us-east1-b', 'machine': 'e2-micro'},
    {'zone': 'us-west1-a', 'machine': 'e2-micro'}, 
    {'zone': 'europe-west1-b', 'machine': 'e2-micro'},
    {'zone': 'us-central1-b', 'machine': 'e2-micro'},  # Try different zone in same region
    {'zone': 'us-central1-c', 'machine': 'e2-micro'},
]

success = False
for config in configs:
    if success:
        break
        
    create_cmd = [
        'gcloud', 'compute', 'instances', 'create', instance_name,
        f'--zone={config["zone"]}',
        f'--machine-type={config["machine"]}',
        '--image-family=debian-11',
        '--image-project=debian-cloud',
        '--metadata', f'startup-script={startup_script}',
        '--project=mimetic-asset-462914-d9'
    ]

    print(f"🛠️ Trying {config['zone']} with {config['machine']}...")
    try:
        result = subprocess.run(create_cmd, capture_output=True, text=True, timeout=60)
        if result.returncode == 0:
            print("✅ SUCCESS! Instance created")
            print(f"🖥️ {instance_name} in {config['zone']}")
            print("🔥 CPU stress starting now")
            print("⏰ Alert in 5-8 minutes")
            
            print("\n🎤 TELL YOUR PANEL:")
            print("   'I've just created a cloud instance that will generate")
            print("   CPU load and trigger our real-time alert system")
            print("   within the next 5-8 minutes, sending alerts to both")
            print("   email and SMS. Let me show you the monitoring console.'")
            
            print(f"\n🌐 GCP CONSOLE LINKS TO SHOW:")
            print(f"   Instances: https://console.cloud.google.com/compute/instances")
            print(f"   Alerts: https://console.cloud.google.com/monitoring/alerting")
            
            success = True
        else:
            print(f"❌ Failed in {config['zone']}: {result.stderr.strip()[:100]}...")
            
    except Exception as e:
        print(f"❌ Error in {config['zone']}: {str(e)[:50]}...")

if not success:
    print("\n🔄 ALL REGIONS FAILED - TRYING CLEANUP")
    print("Run: python3 cleanup_instances.py")
    print("Then try again in a few minutes")
