#!/usr/bin/env python3
"""
Trigger High CPU Alert for Panel Demonstration
Creates a new instance with guaranteed high CPU load
"""

import subprocess
import time
from datetime import datetime

def create_panel_demo_instance():
    """Create a new instance for panel demonstration"""
    timestamp = int(time.time())
    instance_name = f"panel-demo-alert-{timestamp}"
    
    print("🚨 CREATING NEW HIGH-CPU INSTANCE FOR PANEL DEMO")
    print("=" * 60)
    print(f"🖥️  Instance Name: {instance_name}")
    print("🔥 CPU Load: Will generate 95% CPU immediately")
    print("⏰ Alert Trigger: Within 5-8 minutes")
    print("📧 Email Alert: nikhil19151915@gmail.com")
    print("📱 SMS Alert: +916361659776")
    print("=" * 60)
    
    # Enhanced startup script for immediate high CPU
    startup_script = f"""#!/bin/bash
echo "🚨 Panel Demo Instance Starting: {instance_name}"
echo "⏰ Started at: $(date)"

# Install required packages
apt-get update -y > /dev/null 2>&1
apt-get install -y stress-ng htop > /dev/null 2>&1

# Get system info
echo "💻 System Info:"
echo "CPUs: $(nproc)"
echo "Memory: $(free -h | head -2 | tail -1 | awk '{{print $2}}')"

# Create IMMEDIATE high CPU load
echo "🔥 CREATING IMMEDIATE 95% CPU LOAD"
echo "🎯 This will trigger: High CPU Utilization Alert - Real Instance"

# Start multiple stress processes for reliable high CPU
nproc_count=$(nproc)
cpu_workers=$((nproc_count * 2))

echo "🚀 Starting $cpu_workers CPU workers..."
stress-ng --cpu $cpu_workers --cpu-load 95 --timeout 1200s &
stress-ng --cpu $((cpu_workers/2)) --cpu-load 98 --timeout 1200s &

# Monitor and report every minute
while true; do
    current_time=$(date '+%H:%M:%S')
    uptime_info=$(uptime | awk '{{print $10,$11,$12}}' | sed 's/,//g')
    echo "📊 $current_time - CPU Load: $uptime_info (Target: >80%)"
    echo "🚨 Alert should trigger if load > 80% for 5+ minutes"
    sleep 60
done &

echo "✅ High CPU load started successfully"
echo "🎯 Panel demo ready - alert should trigger in 5-8 minutes"
"""
    
    # Create the instance
    create_cmd = [
        'gcloud', 'compute', 'instances', 'create', instance_name,
        '--zone=us-central1-a',
        '--machine-type=e2-standard-2',
        '--image-family=debian-11',
        '--image-project=debian-cloud',
        '--boot-disk-size=20GB',
        '--boot-disk-type=pd-standard',
        '--metadata', f'startup-script={startup_script}',
        '--tags=http-server,https-server',
        '--project=mimetic-asset-462914-d9'
    ]
    
    try:
        print("🛠️  Creating panel demo instance...")
        result = subprocess.run(create_cmd, capture_output=True, text=True, timeout=120)
        
        if result.returncode == 0:
            print("✅ INSTANCE CREATED SUCCESSFULLY!")
            print(f"🖥️  Instance: {instance_name}")
            print("🔥 CPU load will start immediately")
            print("⏰ Alert should trigger in 5-8 minutes")
            
            # Show GCP console links
            print("\n📊 SHOW THESE TO YOUR PANEL:")
            print("🌐 Instance Console:")
            print(f"   https://console.cloud.google.com/compute/instances?project=mimetic-asset-462914-d9")
            print("🚨 Monitoring Console:")
            print(f"   https://console.cloud.google.com/monitoring/alerting?project=mimetic-asset-462914-d9")
            
            print("\n⏰ TIMELINE FOR PANEL:")
            print("   0-2 min: Instance boots and starts stress")
            print("   2-5 min: CPU reaches 95% utilization")  
            print("   5-8 min: Alert policy triggers")
            print("   8-10 min: Email and SMS sent")
            
            return instance_name
            
        else:
            print(f"❌ Failed to create instance: {result.stderr}")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def monitor_for_alerts(instance_name):
    """Monitor for alert triggering"""
    print(f"\n🔍 MONITORING ALERTS FOR: {instance_name}")
    print("=" * 50)
    
    for minute in range(12):  # Monitor for 12 minutes
        print(f"\n⏰ Minute {minute + 1}/12 - {datetime.now().strftime('%H:%M:%S')}")
        
        # Check instance status
        try:
            status_cmd = [
                'gcloud', 'compute', 'instances', 'describe', instance_name,
                '--zone=us-central1-a',
                '--format=value(status)',
                '--project=mimetic-asset-462914-d9'
            ]
            
            result = subprocess.run(status_cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                status = result.stdout.strip()
                print(f"   🖥️  Instance: {status}")
                
                if status != "RUNNING":
                    print("   ⚠️  Instance not running - may need to restart")
                    
        except Exception:
            print("   ⚠️  Could not check instance status")
        
        # Check for incidents
        try:
            incidents_cmd = [
                'gcloud', 'alpha', 'monitoring', 'incidents', 'list',
                '--format=value(displayName,state)',
                '--project=mimetic-asset-462914-d9'
            ]
            
            result = subprocess.run(incidents_cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0 and result.stdout.strip():
                incidents = result.stdout.strip().split('\n')
                print(f"   🚨 INCIDENTS: {len(incidents)}")
                for incident in incidents:
                    print(f"      • {incident}")
                    
                    if "High CPU" in incident and "OPEN" in incident:
                        print("   🎯 SUCCESS! Alert triggered - check email and SMS!")
                        print("   📧 Email: nikhil19151915@gmail.com")
                        print("   📱 SMS: +916361659776")
                        return True
            else:
                print("   ⏳ No incidents yet...")
                
        except Exception:
            print("   ⚠️  Could not check incidents")
        
        # Panel guidance
        if minute == 2:
            print("   🎤 TELL PANEL: 'Instance is generating high CPU load'")
        elif minute == 5:
            print("   🎤 TELL PANEL: 'Alert threshold should be triggering now'")
        elif minute == 8:
            print("   🎤 TELL PANEL: 'Check GCP console and email for alerts'")
        
        time.sleep(60)
    
    print("\n⏰ Monitoring complete - check email and SMS manually")
    return False

if __name__ == "__main__":
    print("🚨 PANEL DEMONSTRATION: HIGH CPU ALERT TRIGGER")
    print("=" * 55)
    
    proceed = input("🎯 Create new instance for panel demo? (yes/no): ").lower()
    if proceed == 'yes':
        instance_name = create_panel_demo_instance()
        if instance_name:
            print(f"\n✅ Instance '{instance_name}' created!")
            print("🎯 Perfect for panel demonstration!")
            
            monitor = input("\n🔍 Monitor for alerts? (yes/no): ").lower()
            if monitor == 'yes':
                monitor_for_alerts(instance_name)
    else:
        print("❌ Panel demo cancelled")
