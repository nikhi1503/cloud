#!/usr/bin/env python3
"""
Quick Test - Final Presentation Demo
Test the final presentation system without the full 5-minute CPU load
"""

import subprocess
import time
import psutil
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def quick_test():
    """Quick test of the final presentation system"""
    print("🧪 Quick Test - Final Presentation System")
    print("=" * 50)
    
    # Test 1: Check dependencies
    print("📦 Testing Dependencies...")
    try:
        import psutil
        import requests
        from auth.login_security import LoginSecurityMonitor
        from auth.gcp_alert_manager import GCPAlertManager
        from email_notifications import ThreatAlertEmailer
        print("   ✅ All dependencies available")
    except ImportError as e:
        print(f"   ❌ Missing dependency: {e}")
        return False
    
    # Test 2: Initialize components
    print("🔧 Testing Component Initialization...")
    try:
        security_monitor = LoginSecurityMonitor()
        gcp_manager = GCPAlertManager()
        email_system = ThreatAlertEmailer()
        print("   ✅ All components initialized")
    except Exception as e:
        print(f"   ❌ Component initialization failed: {e}")
        return False
    
    # Test 3: Check system metrics
    print("📊 Testing System Metrics...")
    try:
        cpu = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        print(f"   ✅ CPU: {cpu}%, Memory: {memory.percent}%")
    except Exception as e:
        print(f"   ❌ System metrics failed: {e}")
        return False
    
    # Test 4: Test GCP connection
    print("☁️ Testing GCP Connection...")
    try:
        status = gcp_manager.get_alert_policy_status()
        if status['status'] == 'connected':
            print("   ✅ GCP connection successful")
        else:
            print(f"   ⚠️ GCP connection limited: {status['status']}")
    except Exception as e:
        print(f"   ⚠️ GCP connection issue: {e}")
    
    # Test 5: Quick CPU stress (10 seconds)
    print("🔥 Testing CPU Load Generation (10 seconds)...")
    try:
        def quick_stress():
            end_time = time.time() + 10
            while time.time() < end_time:
                for _ in range(100000):
                    _ = sum(i*i for i in range(50))
        
        import threading
        threads = []
        for _ in range(2):  # Only 2 threads for quick test
            thread = threading.Thread(target=quick_stress, daemon=True)
            thread.start()
            threads.append(thread)
        
        time.sleep(2)
        cpu_during_stress = psutil.cpu_percent(interval=1)
        print(f"   ✅ CPU under stress: {cpu_during_stress}%")
        
        # Wait for threads to finish
        for thread in threads:
            thread.join()
            
    except Exception as e:
        print(f"   ❌ CPU stress test failed: {e}")
        return False
    
    print(f"\n✅ Quick Test Completed Successfully!")
    print(f"🚀 Ready to run full final presentation demo")
    return True

if __name__ == "__main__":
    if quick_test():
        print(f"\n💡 To run the full demo:")
        print(f"   python final_presentation_complete.py")
    else:
        print(f"\n❌ Fix issues before running full demo")
