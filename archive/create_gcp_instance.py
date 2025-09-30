#!/usr/bin/env python3
"""
Simple GCP Instance Creator
Creates a compute instance that will generate high CPU load to trigger alerts
"""

import os
import time
import subprocess
from datetime import datetime

def create_high_cpu_instance():
    """Create a compute instance with high CPU load"""
    print("🔥 CREATING HIGH CPU COMPUTE INSTANCE")
    print("=" * 60)
    
    project_id = os.getenv('GCP_PROJECT_ID', 'mimetic-asset-462914-d9')
    instance_name = f"threat-test-{int(time.time())}"
    zone = "us-central1-a"
    
    print(f"Project: {project_id}")
    print(f"Instance: {instance_name}")
    print(f"Zone: {zone}")
    print(f"Time: {datetime.now()}")
    
    # Startup script that will create high CPU load
    startup_script = '''#!/bin/bash
# Update system
apt-get update

# Install stress testing tools
apt-get install -y stress-ng htop

# Create high CPU load (95%+ usage)
echo "Starting high CPU load at $(date)" >> /var/log/stress.log
stress-ng --cpu 2 --cpu-load 95 --timeout 1200s &

# Also create some network activity
apt-get install -y iperf3 wget curl
while true; do
    wget -q -O /dev/null https://httpbin.org/bytes/1000000
    sleep 10
done &

echo "High CPU and network load started" >> /var/log/stress.log
'''
    
    try:
        # Create the instance using gcloud command
        cmd = [
            'gcloud', 'compute', 'instances', 'create', instance_name,
            '--project', project_id,
            '--zone', zone,
            '--machine-type', 'e2-standard-2',  # 2 vCPUs for better load
            '--network-tier', 'PREMIUM',
            '--maintenance-policy', 'MIGRATE',
            '--service-account', f'709461530009-compute@developer.gserviceaccount.com',
            '--scopes', 'https://www.googleapis.com/auth/cloud-platform',
            '--image-family', 'debian-11',
            '--image-project', 'debian-cloud',
            '--boot-disk-size', '10GB',
            '--boot-disk-type', 'pd-balanced',
            '--boot-disk-device-name', instance_name,
            '--metadata', f'startup-script={startup_script}',
            '--labels', 'purpose=threat-detection-test',
            '--format', 'json'
        ]
        
        print("🚀 Creating compute instance...")
        print("   This may take 2-3 minutes...")
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0:
            print("✅ INSTANCE CREATED SUCCESSFULLY!")
            print("=" * 60)
            print(f"🖥️  Instance: {instance_name}")
            print(f"🌍 Zone: {zone}")
            print(f"🔥 CPU Load: Will reach 95%+ in 2-3 minutes")
            print(f"🌐 Network Load: Continuous download activity")
            print(f"⏱️  Duration: 20 minutes")
            
            print("\n💡 WHAT HAPPENS NEXT:")
            print("1. 🕐 Instance boots up (2-3 minutes)")
            print("2. 🔥 High CPU load starts automatically")
            print("3. 📊 GCP monitoring detects high usage")
            print("4. ⏰ After 5+ minutes, alert triggers")
            print("5. 🚨 Incident appears in GCP console")
            print("6. 📧 Email notification sent")
            print("7. 📱 SMS notification sent")
            
            print("\n🔍 MONITOR PROGRESS:")
            print("1. 🌐 GCP Console → Compute Engine → VM instances")
            print(f"2. 📊 Click on '{instance_name}' to see metrics")
            print("3. 🚨 GCP Console → Monitoring → Alerting")
            print("4. 🔄 Refresh every 2-3 minutes")
            
            print("\n🧹 CLEANUP (Important!):")
            print("Run this command after testing:")
            print(f"gcloud compute instances delete {instance_name} --zone={zone} --project={project_id}")
            
            return instance_name
            
        else:
            print("❌ FAILED TO CREATE INSTANCE")
            print(f"Error: {result.stderr}")
            print("\nPossible solutions:")
            print("1. Run: gcloud auth login")
            print("2. Run: gcloud config set project mimetic-asset-462914-d9")
            print("3. Enable Compute Engine API")
            print("4. Check billing account")
            return None
            
    except subprocess.TimeoutExpired:
        print("❌ TIMEOUT: Instance creation took too long")
        return None
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return None

def check_instance_status(instance_name, zone):
    """Check if instance is running and generating load"""
    print(f"\n👁️  CHECKING INSTANCE STATUS: {instance_name}")
    print("=" * 60)
    
    project_id = os.getenv('GCP_PROJECT_ID', 'mimetic-asset-462914-d9')
    
    try:
        # Check instance status
        cmd = [
            'gcloud', 'compute', 'instances', 'describe', instance_name,
            '--project', project_id,
            '--zone', zone,
            '--format', 'value(status,machineType,networkInterfaces[0].accessConfigs[0].natIP)'
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            status_info = result.stdout.strip().split('\t')
            status = status_info[0] if len(status_info) > 0 else "UNKNOWN"
            machine_type = status_info[1] if len(status_info) > 1 else "UNKNOWN"
            external_ip = status_info[2] if len(status_info) > 2 else "UNKNOWN"
            
            print(f"✅ Instance Status: {status}")
            print(f"🖥️  Machine Type: {machine_type}")
            print(f"🌐 External IP: {external_ip}")
            
            if status == "RUNNING":
                print("\n🔥 HIGH CPU LOAD SHOULD BE ACTIVE!")
                print("📊 Expected metrics:")
                print("   • CPU Usage: 95%+ (above 80% threshold)")
                print("   • Network Activity: Continuous")
                print("   • Duration: 20 minutes")
                
                print("\n⏰ ALERT TIMELINE:")
                print("   • Now: Instance running, load building")
                print("   • 5 minutes: GCP detects sustained high CPU")
                print("   • 6-10 minutes: Alert policy triggers")
                print("   • 10+ minutes: Incident appears in console")
                
                return True
            else:
                print(f"⚠️  Instance not running yet: {status}")
                return False
        else:
            print(f"❌ Error checking status: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Main function"""
    print("🚨 GCP HIGH CPU INSTANCE CREATOR")
    print("=" * 70)
    print("This creates a REAL compute instance that will trigger alerts!")
    print("⚠️  WARNING: This will incur GCP charges!")
    print("💰 Estimated cost: $0.50 - $1.00 for 20 minutes")
    print("=" * 70)
    
    # Get user confirmation
    print("\n🤔 Do you want to create a real compute instance?")
    print("This will:")
    print("• Create a e2-standard-2 instance")
    print("• Generate 95%+ CPU load")
    print("• Trigger your GCP alert policy")
    print("• Create incidents in GCP console")
    print("• Send email and SMS notifications")
    print("• Cost approximately $0.50-$1.00")
    
    response = input("\nContinue? (y/n): ").lower().strip()
    
    if response == 'y':
        print("\n🚀 CREATING INSTANCE...")
        
        # Create instance
        instance_name = create_high_cpu_instance()
        
        if instance_name:
            # Wait a bit then check status
            print("\n⏰ Waiting 3 minutes for instance to boot...")
            time.sleep(180)  # Wait 3 minutes
            
            # Check status
            if check_instance_status(instance_name, "us-central1-a"):
                print("\n🎉 SUCCESS!")
                print("=" * 50)
                print("✅ Instance created and running")
                print("🔥 High CPU load active")
                print("📊 Metrics being generated")
                print("⏰ Alert should trigger in 5-10 minutes")
                
                print("\n🔍 NEXT STEPS:")
                print("1. 🌐 Go to GCP Console → Monitoring → Alerting")
                print("2. 🔄 Refresh every 2-3 minutes")
                print("3. 🚨 Watch for incidents to appear")
                print("4. 📧 Check your email for notifications")
                print("5. 📱 Check your phone for SMS alerts")
                
                print(f"\n🧹 CLEANUP COMMAND:")
                print(f"gcloud compute instances delete {instance_name} --zone=us-central1-a --project=mimetic-asset-462914-d9")
            else:
                print("⚠️  Instance created but status unclear")
        else:
            print("❌ Failed to create instance")
    else:
        print("❌ Instance creation cancelled")
        print("\n💡 Alternative: Use the anomaly simulator instead")
        print("   python3 anomaly_simulator.py")

if __name__ == "__main__":
    main()
