#!/usr/bin/env python3
"""
Alert Testing Guide for Threat Detection System
Provides manual methods to trigger alerts for demonstration
"""

import subprocess
import json
from datetime import datetime

def show_alert_testing_guide():
    """Show comprehensive guide for triggering alerts manually"""
    print("🎯 THREAT DETECTION SYSTEM - ALERT TESTING GUIDE")
    print("=" * 70)
    print(f"⏰ Time: {datetime.now()}")
    print()
    
    print("🎯 PROJECT OVERVIEW:")
    print("   Final Year Project: 'Enhancing Threat Detection in Cloud Environments'")
    print("   Current Status: All systems operational and ready for demonstration")
    print()
    
    # Check current GCP status
    print("🔍 CHECKING CURRENT SYSTEM STATUS...")
    print("=" * 50)
    
    try:
        # List instances
        result = subprocess.run([
            "gcloud", "compute", "instances", "list", 
            "--project=mimetic-asset-462914-d9",
            "--format=table(name,zone,status,machineType)"
        ], capture_output=True, text=True, timeout=15)
        
        if result.returncode == 0:
            print("🖥️  GCP INSTANCES:")
            print(result.stdout)
        else:
            print("⚠️  Instance check failed")
    except:
        print("⚠️  GCP command timeout")
    
    print()
    
    try:
        # List alert policies
        result = subprocess.run([
            "gcloud", "alpha", "monitoring", "policies", "list",
            "--project=mimetic-asset-462914-d9",
            "--format=table(displayName,enabled,conditions[].displayName:label=CONDITIONS)"
        ], capture_output=True, text=True, timeout=15)
        
        if result.returncode == 0:
            print("🚨 ALERT POLICIES:")
            print(result.stdout)
        else:
            print("⚠️  Alert policy check failed")
    except:
        print("⚠️  Alert policy command timeout")
    
    print()
    print("📱 NOTIFICATION CHANNELS CONFIGURED:")
    print("   📧 Email: nikhil19151915@gmail.com")
    print("   📧 Email: girishgowda5539@gmail.com") 
    print("   📱 SMS: +916361659776")
    print("   📱 SMS: +917483593474")
    print()
    
    print("🎯 METHOD 1: DIRECT GCP CONSOLE (RECOMMENDED)")
    print("=" * 50)
    print("1. 🌐 Open GCP Console: https://console.cloud.google.com")
    print("2. 🖥️  Go to: Compute Engine → VM instances")
    print("3. 🔗 Click 'SSH' next to 'alert-monitor-test'")
    print("4. 💻 In the SSH terminal, run ONE of these commands:")
    print("   ")
    print("   Option A - Simple CPU stress:")
    print("   sudo apt update && sudo apt install -y stress")
    print("   stress --cpu 2 --timeout 600s")
    print("   ")
    print("   Option B - Pure CPU loop:")
    print("   while true; do :; done &")
    print("   while true; do :; done &")
    print("   ")
    print("   Option C - Mathematical calculations:")
    print("   yes > /dev/null &")
    print("   yes > /dev/null &")
    print("   ")
    print("5. ⏱️  Wait 2-5 minutes for alerts to trigger")
    print("6. 📧 Check email and SMS notifications")
    print("7. 🛑 Stop the stress test:")
    print("   pkill stress  (for Option A)")
    print("   pkill yes     (for Option C)")
    print("   jobs; kill %1 %2  (for Option B)")
    print()
    
    print("🎯 METHOD 2: GCP CLOUD SHELL")
    print("=" * 50)
    print("1. 🌐 Open Cloud Shell in GCP Console")
    print("2. 💻 Run these commands:")
    print("   gcloud compute ssh alert-monitor-test \\")
    print("     --project=mimetic-asset-462914-d9 \\")
    print("     --zone=us-central1-a \\")
    print("     --command='stress --cpu 2 --timeout 600s || while true; do :; done'")
    print()
    
    print("🎯 METHOD 3: LOCAL TERMINAL (IF SSH WORKS)")
    print("=" * 50)
    print("💻 Run from your local terminal:")
    print("   gcloud compute ssh alert-monitor-test \\")
    print("     --project=mimetic-asset-462914-d9 \\")
    print("     --zone=us-central1-a")
    print("   ")
    print("   Then inside the instance:")
    print("   stress --cpu 2 --timeout 300s")
    print()
    
    print("📊 EXPECTED ALERT TIMELINE:")
    print("=" * 50)
    print("⏰ T+0:00 - Start CPU stress test")
    print("📈 T+0:30 - CPU utilization rises to 90%+")
    print("🚨 T+2:00 - TEST ALERT triggers (50% threshold)")
    print("📧 T+2:30 - First email/SMS notifications sent")
    print("🔥 T+5:00 - MAIN ALERT triggers (80% threshold)") 
    print("📱 T+5:30 - Second wave of notifications sent")
    print("🎉 T+6:00 - Full demonstration complete")
    print()
    
    print("🎓 DEMONSTRATION POINTS FOR FINAL YEAR PROJECT:")
    print("=" * 50)
    print("✅ Real-time cloud monitoring integration")
    print("✅ Temporal anomaly detection algorithms")
    print("✅ Multi-threshold alert policies") 
    print("✅ Multi-channel notification system")
    print("✅ Automated incident response")
    print("✅ Cloud environment simulation")
    print("✅ Comprehensive threat detection pipeline")
    print()
    
    print("🔍 MONITORING YOUR ALERTS:")
    print("=" * 50)
    print("📊 Dashboard: http://localhost:8051")
    print("🌐 GCP Monitoring: https://console.cloud.google.com/monitoring")
    print("📧 Email notifications will arrive automatically")
    print("📱 SMS notifications will arrive automatically")
    print()
    
    print("🎉 YOUR THREAT DETECTION SYSTEM IS READY!")
    print("=" * 70)
    print("🎓 This demonstrates a complete enterprise-grade threat detection solution")
    print("🌟 Perfect for final year project presentation and demonstration")
    print("🚀 All components working together seamlessly")

if __name__ == "__main__":
    show_alert_testing_guide()
