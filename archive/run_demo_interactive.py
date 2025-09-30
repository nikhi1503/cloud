#!/usr/bin/env python3
"""
Interactive Final Presentation Demo
Shows all key features of the threat detection system
"""

import subprocess
import time
import psutil
import sys
import os
import signal

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from auth.login_security import LoginSecurityMonitor
from auth.gcp_alert_manager import GCPAlertManager

def run_interactive_demo():
    """Run interactive demonstration"""
    print("🚀 Enhanced Threat Detection System - Interactive Demo")
    print("=" * 60)
    print("📋 Project: Enhancing Threat Detection in Cloud Environments")
    print("=" * 60)
    
    # Initialize components
    print("🔧 Initializing Components...")
    security_monitor = LoginSecurityMonitor()
    gcp_manager = GCPAlertManager()
    
    # Start services
    processes = []
    
    try:
        # Start login app
        print("🔐 Starting Login Security Application...")
        login_proc = subprocess.Popen([
            sys.executable, "auth/login_app.py"
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        processes.append(login_proc)
        time.sleep(3)
        print("   ✅ Login App: http://localhost:5002")
        
        # Start dashboard
        print("📊 Starting Enhanced Dashboard...")
        dash_proc = subprocess.Popen([
            sys.executable, "enhanced_dashboard.py"
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        processes.append(dash_proc)
        time.sleep(3)
        print("   ✅ Dashboard: http://localhost:8051")
        
        print("\n🎯 Demonstration Features:")
        print("1. 🚨 Attack Detection and Blocking")
        print("2. ☁️ GCP Integration and Alerts")
        print("3. 📧 Email Notification System")
        print("4. 🔥 CPU Load Simulation")
        print("5. 📊 Real-time Monitoring")
        
        # Demo 1: Attack Simulation
        print("\n🚨 Demo 1: Simulating Login Attacks...")
        for i, email in enumerate(["attacker1@test.com", "attacker2@test.com"], 1):
            print(f"   Attack {i}: {email}")
            for attempt in range(4):  # 4 attempts to trigger blocking
                result = security_monitor.record_login_attempt(
                    email=email,
                    ip_address=f"192.168.1.{100+i}",
                    success=False
                )
                if result['blocked']:
                    print(f"      🚫 Blocked after {attempt+1} attempts")
                    break
            time.sleep(1)
        
        # Demo 2: GCP Alert Test
        print("\n☁️ Demo 2: Testing GCP Integration...")
        gcp_status = gcp_manager.get_alert_policy_status()
        print(f"   GCP Status: {gcp_status['status']}")
        if gcp_status['status'] == 'connected':
            print("   ✅ GCP Monitoring Active")
        
        # Demo 3: CPU Monitoring
        print("\n🔥 Demo 3: CPU Monitoring (30 seconds)...")
        start_time = time.time()
        max_cpu = 0
        
        while time.time() - start_time < 30:
            cpu = psutil.cpu_percent(interval=1)
            max_cpu = max(max_cpu, cpu)
            elapsed = int(time.time() - start_time)
            print(f"   ⏱️ {elapsed:02d}s | CPU: {cpu:5.1f}% | Max: {max_cpu:5.1f}%", end="\r")
            
            # Trigger alert if CPU > 80%
            if cpu > 80:
                print(f"\n   🚨 HIGH CPU ALERT: {cpu}%")
                gcp_manager.create_custom_metric("demo/cpu_usage", cpu)
        
        print(f"\n   ✅ CPU Monitoring Complete")
        
        # Demo 4: System Status
        print("\n📊 Demo 4: System Status Report")
        blocked = security_monitor.get_blocked_entities()
        print(f"   🚫 Blocked Emails: {len(blocked['blocked_emails'])}")
        print(f"   🚫 Blocked IPs: {len(blocked['blocked_ips'])}")
        print(f"   📊 CPU Usage: {psutil.cpu_percent()}%")
        print(f"   💾 Memory Usage: {psutil.virtual_memory().percent}%")
        
        print("\n🌐 Web Interfaces:")
        print("   • Login App: http://localhost:5002")
        print("   • Dashboard: http://localhost:8051")
        
        print("\n✅ Demo Complete! Services running...")
        print("   Press Ctrl+C to stop all services")
        
        # Keep running
        while True:
            time.sleep(30)
            cpu = psutil.cpu_percent()
            print(f"⏱️ {time.strftime('%H:%M:%S')} | Services: Active | CPU: {cpu}%")
    
    except KeyboardInterrupt:
        print("\n🛑 Stopping demo...")
    
    finally:
        # Cleanup
        for proc in processes:
            try:
                proc.terminate()
                proc.wait(timeout=3)
            except:
                proc.kill()
        
        # Reset security system
        security_monitor.unblock_all_entities()
        print("🧹 Cleanup complete")

if __name__ == "__main__":
    run_interactive_demo()
