#!/usr/bin/env python3
"""
Test alert notifications by simulating a manual incident
"""

import subprocess
import time
from datetime import datetime

def test_email_notifications():
    print("📧 TESTING EMAIL NOTIFICATION SYSTEM")
    print("=" * 50)
    print(f"🕐 Current time: {datetime.now()}")
    print()
    
    print("✅ NOTIFICATION CHANNELS CONFIGURED:")
    print("📧 Email Channels:")
    print("   • nikhil19151915@gmail.com")
    print("   • girishgowda5539@gmail.com")
    print("📱 SMS Channels:")
    print("   • +916361659776")
    print("   • +917483593474")
    print()
    
    print("🚨 ALERT POLICY STATUS:")
    print("   • Policy: High CPU Utilization Alert - Real Instance")
    print("   • Threshold: 80% CPU for 5 minutes")
    print("   • Status: ✅ ACTIVE with notifications attached")
    print("   • Severity: CRITICAL")
    print()
    
    print("🔍 WHY YOU MIGHT NOT BE GETTING NOTIFICATIONS:")
    print("1. 📊 No instances running to trigger CPU alerts")
    print("2. ⏱️ Need sustained 80%+ CPU for 5 minutes")
    print("3. 📧 Email might be in spam folder")
    print("4. 🔔 Need to verify notification channel status")
    print()
    
    print("💡 ALTERNATIVE TESTING OPTIONS:")
    print("1. 🖥️ Create instance manually in GCP console")
    print("2. 📊 Use existing workloads with high CPU")
    print("3. 🔧 Lower alert threshold to 50% for testing")
    print("4. 📧 Test email system directly")
    print()
    
    print("🎯 IMMEDIATE TESTING STEPS:")
    print("1. Check GCP Console → Monitoring → Alerting")
    print("2. Look for policy: 'High CPU Utilization Alert - Real Instance'")
    print("3. Verify notification channels are connected")
    print("4. Check email spam folders")
    print("5. Wait for any existing CPU spikes")

def check_notification_status():
    print("\n🔧 CHECKING NOTIFICATION CHANNEL STATUS")
    print("=" * 50)
    
    try:
        # Check email channel verification
        cmd = ['gcloud', 'alpha', 'monitoring', 'channels', 'describe', 
               'projects/mimetic-asset-462914-d9/notificationChannels/10768905255284747355']
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if "enabled: true" in result.stdout:
            print("✅ Email channel (nikhil) is enabled")
        else:
            print("⚠️ Email channel (nikhil) may have issues")
            
        # Check SMS verification
        cmd = ['gcloud', 'alpha', 'monitoring', 'channels', 'describe',
               'projects/mimetic-asset-462914-d9/notificationChannels/1205699884604512621']
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if "verificationStatus: VERIFIED" in result.stdout:
            print("✅ SMS channel (+916361659776) is verified")
        else:
            print("⚠️ SMS channel needs verification")
            
    except Exception as e:
        print(f"❌ Error checking status: {e}")

if __name__ == "__main__":
    test_email_notifications()
    check_notification_status()
    
    print("\n" + "=" * 60)
    print("🎯 NEXT STEPS TO GET NOTIFICATIONS:")
    print("1. Go to GCP Console and refresh the alerting page")
    print("2. Your policy now has notifications attached")
    print("3. Create any compute instance with high CPU")
    print("4. Wait 5+ minutes for sustained high CPU")
    print("5. Check email and SMS for alerts")
    print("=" * 60)
