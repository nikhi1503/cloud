#!/usr/bin/env python3
"""
INSTANT PANEL DEMO TRIGGER - No prompts, immediate action
"""

import subprocess
import time
from datetime import datetime

timestamp = int(time.time())
instance_name = f"panel-alert-{timestamp}"

print("🚨 CREATING INSTANT PANEL DEMO ALERT")
print("=" * 50)
print(f"🖥️ Instance: {instance_name}")
print("⏰ Alert will trigger in 5-8 minutes")
print("📧 nikhil19151915@gmail.com")
print("📱 +916361659776")

# Startup script for CPU stress (optimized for micro instance)
startup_script = """#!/bin/bash
apt-get update -y > /dev/null 2>&1
apt-get install -y stress > /dev/null 2>&1
echo "🔥 STARTING CPU STRESS FOR PANEL DEMO" | logger
# Use single core stress for micro instance
stress --cpu 1 --cpu-load 99 --timeout 1800s &
while true; do
  echo "📊 CPU STRESS ACTIVE: $(uptime)" | logger
  sleep 60
done &
"""

create_cmd = [
    'gcloud', 'compute', 'instances', 'create', instance_name,
    '--zone=us-east1-b',  # Try different region
    '--machine-type=e2-micro',  # Smallest instance type (1 CPU)
    '--image-family=debian-11',
    '--image-project=debian-cloud',
    '--metadata', f'startup-script={startup_script}',
    '--project=mimetic-asset-462914-d9'
]

print("🛠️ Creating instance...")
try:
    result = subprocess.run(create_cmd, capture_output=True, text=True, timeout=120)
    if result.returncode == 0:
        print("✅ SUCCESS! Instance created")
        print(f"🖥️ {instance_name}")
        print("🔥 CPU stress starting now")
        print("⏰ Alert in 5-8 minutes")
        
        print("\n🎤 TELL YOUR PANEL:")
        print("   'I've just created a cloud instance that will generate")
        print("   high CPU load and trigger our real-time alert system")
        print("   within the next 5-8 minutes, sending alerts to both")
        print("   email and SMS. Let me show you the monitoring console.'")
        
        print(f"\n🌐 GCP CONSOLE LINKS TO SHOW:")
        print(f"   Instances: https://console.cloud.google.com/compute/instances")
        print(f"   Alerts: https://console.cloud.google.com/monitoring/alerting")
        
    else:
        print(f"❌ Creation failed: {result.stderr}")
        
except Exception as e:
    print(f"❌ Error: {e}")
