#!/usr/bin/env python3
"""
Direct GCP Instance Creator
Creates a compute instance immediately that will trigger alerts
"""

import subprocess
import time
from datetime import datetime

def create_instance_now():
    """Create instance immediately"""
    print("🚨 CREATING GCP INSTANCE TO TRIGGER ALERTS")
    print("=" * 60)
    
    instance_name = f"threat-alert-test-{int(time.time())}"
    project_id = "mimetic-asset-462914-d9"
    zone = "us-central1-a"
    
    print(f"🖥️  Instance: {instance_name}")
    print(f"🌍 Zone: {zone}")
    print(f"📅 Time: {datetime.now()}")
    
    # High CPU startup script
    startup_script = """#!/bin/bash
apt-get update
apt-get install -y stress-ng
echo "Starting high CPU load at $(date)" > /var/log/stress.log
stress-ng --cpu 2 --cpu-load 95 --timeout 1800s &
echo "High CPU load started" >> /var/log/stress.log
"""
    
    # Create instance command
    cmd = [
        'gcloud', 'compute', 'instances', 'create', instance_name,
        '--zone', zone,
        '--machine-type', 'e2-standard-2',
        '--image-family', 'debian-11',
        '--image-project', 'debian-cloud',
        '--boot-disk-size', '10GB',
        '--metadata', f'startup-script={startup_script}',
        '--labels', 'purpose=threat-detection-test',
        '--quiet'
    ]
    
    try:
        print("🚀 Creating instance...")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        
        if result.returncode == 0:
            print("✅ INSTANCE CREATED SUCCESSFULLY!")
            print("=" * 60)
            print(f"🖥️  Instance: {instance_name}")
            print("🔥 High CPU load will start in 2-3 minutes")
            print("📊 CPU usage will reach 95%+ (above 80% threshold)")
            print("⏱️  Duration: 30 minutes")
            
            print("\n🎯 EXPECTED TIMELINE:")
            print("• 0-3 minutes: Instance boots up")
            print("• 3-5 minutes: High CPU load starts")
            print("• 5-10 minutes: GCP detects sustained high CPU")
            print("• 10-15 minutes: Alert policy triggers")
            print("• 15+ minutes: Incident appears in console!")
            
            print("\n🚨 WHAT TO EXPECT IN GCP CONSOLE:")
            print("Instead of '0 Incidents firing', you'll see:")
            print("• 1 Incident firing ✅")
            print("• RED alert status ✅")
            print("• Email notification sent ✅")
            print("• SMS notification sent ✅")
            
            print("\n🔍 MONITOR HERE:")
            print("1. 🌐 GCP Console → Monitoring → Alerting")
            print("2. 🔄 Refresh every 3-5 minutes")
            print("3. 📧 Check email: nikhil19151915@gmail.com")
            print("4. 📱 Check SMS: +916361659776")
            
            print(f"\n🧹 CLEANUP (After testing):")
            print(f"gcloud compute instances delete {instance_name} --zone={zone} --quiet")
            
            return instance_name
            
        else:
            print("❌ FAILED TO CREATE INSTANCE")
            print(f"Error: {result.stderr}")
            return None
            
    except subprocess.TimeoutExpired:
        print("❌ TIMEOUT: Instance creation took too long")
        return None
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return None

if __name__ == "__main__":
    instance_name = create_instance_now()
    
    if instance_name:
        print("\n🎉 SUCCESS! INSTANCE CREATED!")
        print("=" * 60)
        print("🔥 High CPU load will trigger your alert policy!")
        print("⏰ Check your GCP console in 10-15 minutes!")
        print("📧 Check your email for notifications!")
        print("📱 Check your phone for SMS alerts!")
        
        print("\n💡 This will cost approximately $0.50-$1.00")
        print("🧹 Remember to delete the instance after testing!")
    else:
        print("\n❌ FAILED TO CREATE INSTANCE")
        print("Check your GCP configuration and permissions")
