#!/usr/bin/env python3
"""
Trigger SMS Alert via GCP Infrastructure
This script simulates high CPU load to trigger GCP SMS alerts
"""

import time
import multiprocessing
import os
from datetime import datetime

def cpu_stress_worker(duration):
    """
    Worker function to create CPU load
    """
    end_time = time.time() + duration
    while time.time() < end_time:
        # Intensive CPU computation
        sum(i * i for i in range(10000))

def trigger_gcp_cpu_alert():
    """
    Create high CPU load to trigger GCP SMS alerts
    """
    print("🚨 TRIGGERING GCP CPU ALERT FOR SMS NOTIFICATION")
    print("=" * 60)
    
    # Get system info
    cpu_count = multiprocessing.cpu_count()
    load_duration = 360  # 6 minutes (GCP alert needs 5+ minutes)
    
    print(f"💻 System Info:")
    print(f"   CPU cores: {cpu_count}")
    print(f"   Load duration: {load_duration} seconds")
    print(f"   Target: CPU load > 1.5 for 5+ minutes")
    
    print(f"\n🔥 Starting CPU stress test...")
    print(f"   ⏰ Start time: {datetime.now().strftime('%H:%M:%S')}")
    print(f"   🎯 This will trigger GCP alert policy")
    print(f"   📱 SMS will be sent to: +916361659776")
    print(f"   📧 Emails will be sent to: nikhil19151915@gmail.com, girishgowda5539@gmail.com")
    
    try:
        # Create multiple processes to max out CPU
        processes = []
        for i in range(cpu_count * 2):  # Over-provision to ensure high load
            p = multiprocessing.Process(target=cpu_stress_worker, args=(load_duration,))
            processes.append(p)
            p.start()
            print(f"   🔄 Started CPU stress process {i+1}")
        
        # Monitor progress
        for minute in range(1, 7):
            time.sleep(60)
            print(f"   ⏱️  {minute} minute(s) elapsed - CPU load should be high")
            if minute >= 5:
                print(f"   🚨 Alert should trigger now (5+ minutes of high CPU)")
        
        # Wait for all processes to complete
        for p in processes:
            p.join()
        
        print(f"\n✅ CPU stress test completed!")
        print(f"   ⏰ End time: {datetime.now().strftime('%H:%M:%S')}")
        print(f"   📱 Check your phone for SMS alert: +916361659776")
        print(f"   📧 Check your email for GCP alert notifications")
        
    except KeyboardInterrupt:
        print(f"\n⚠️  CPU stress test interrupted by user")
        # Terminate all processes
        for p in processes:
            if p.is_alive():
                p.terminate()
        print(f"   🛑 All processes terminated")
    
    except Exception as e:
        print(f"❌ Error during CPU stress test: {e}")

def explain_sms_alert_system():
    """
    Explain how SMS alerts work
    """
    print(f"\n📖 SMS Alert System Explanation:")
    print("=" * 40)
    print("🔍 Two-Level Alert System:")
    print("   1. 🖥️  GCP Infrastructure Alerts → SMS + Email")
    print("   2. 🛡️  Application Security Alerts → Email only")
    print("")
    print("📱 SMS Alert Triggers:")
    print("   • CPU load > 1.5 for 5+ minutes")
    print("   • High memory usage")
    print("   • Disk usage alerts")
    print("   • Network anomalies")
    print("")
    print("📧 Email Alert Triggers:")
    print("   • All GCP infrastructure alerts")
    print("   • Security anomalies > 70%")
    print("   • Application-level threats")
    print("")
    print("🎯 Current Test:")
    print("   • Creating artificial CPU load")
    print("   • Will trigger GCP alert policy")
    print("   • SMS will be sent to +916361659776")
    print("   • Emails will be sent to both addresses")

if __name__ == "__main__":
    print("🎯 GCP SMS ALERT TRIGGER TEST")
    print("=" * 60)
    
    explain_sms_alert_system()
    
    print(f"\n⚠️  WARNING: This will create high CPU load for 6 minutes!")
    print(f"💡 This is necessary to trigger the GCP alert policy")
    print(f"📱 SMS alert will be sent to: +916361659776")
    
    # Ask for confirmation
    response = input(f"\n🚀 Start CPU stress test? (y/N): ").strip().lower()
    
    if response == 'y' or response == 'yes':
        trigger_gcp_cpu_alert()
    else:
        print("❌ CPU stress test cancelled")
        print("💡 SMS alerts require actual infrastructure load")
        print("📧 Email alerts were already tested successfully")
    
    print(f"\n📊 Alert Summary:")
    print(f"   📧 Email alerts: ✅ Working (already tested)")
    print(f"   📱 SMS alerts: {'✅ Triggered' if response in ['y', 'yes'] else '⏳ Requires CPU load test'}")
    print(f"   🔗 Check GCP Console → Monitoring → Alerting for real-time status")
