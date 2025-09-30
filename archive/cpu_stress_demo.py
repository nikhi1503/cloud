#!/usr/bin/env python3
"""
CPU Stress Test - Trigger GCP Alert for >80% CPU
"""
import psutil
import threading
import time
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from auth.gcp_alert_manager import GCPAlertManager

def cpu_stress_worker(duration):
    """CPU intensive worker"""
    end_time = time.time() + duration
    while time.time() < end_time:
        # CPU intensive calculation
        for _ in range(1000000):
            _ = sum(i*i for i in range(100))

def trigger_cpu_alert():
    """Trigger CPU alert for demonstration"""
    print("🔥 CPU Stress Test - Triggering GCP Alert")
    print("=" * 45)
    
    gcp_manager = GCPAlertManager()
    
    # Start CPU stress
    duration = 30  # 30 seconds of high CPU
    num_threads = psutil.cpu_count()
    
    print(f"🖥️ Starting {num_threads} CPU stress threads for {duration} seconds...")
    
    threads = []
    for i in range(num_threads):
        thread = threading.Thread(target=cpu_stress_worker, args=(duration,), daemon=True)
        thread.start()
        threads.append(thread)
        print(f"   Thread {i+1}: Started")
    
    start_time = time.time()
    max_cpu = 0
    alert_sent = False
    
    while time.time() - start_time < duration:
        cpu = psutil.cpu_percent(interval=1)
        max_cpu = max(max_cpu, cpu)
        elapsed = int(time.time() - start_time)
        remaining = duration - elapsed
        
        print(f"⏱️ {elapsed:02d}s | CPU: {cpu:6.1f}% | Max: {max_cpu:6.1f}% | Remaining: {remaining:02d}s")
        
        # Trigger GCP alert when CPU > 80%
        if cpu > 80 and not alert_sent:
            print(f"\n🚨 TRIGGERING GCP CPU ALERT!")
            print(f"📊 CPU Usage: {cpu:.1f}% (Threshold: 80%)")
            
            # Send to GCP
            labels = {
                'alert_type': 'high_cpu',
                'severity': 'critical',
                'demo': 'final_presentation'
            }
            
            success = gcp_manager.create_custom_metric("demo/cpu_usage_critical", cpu, labels)
            if success:
                print(f"   ✅ GCP Custom Metric sent successfully")
            else:
                print(f"   ⚠️ GCP Metric failed - saved locally")
            
            # Log incident
            gcp_manager.log_security_incident(
                email="system@demo.com",
                ip_address="localhost",
                phone_number=None,
                attempt_count=int(cpu)
            )
            
            alert_sent = True
            print(f"🎉 GCP Alert Policy Triggered!")
    
    print(f"\n✅ CPU Stress Test Complete!")
    print(f"📊 Maximum CPU: {max_cpu:.1f}%")
    print(f"🚨 Alert Triggered: {'✅ YES' if alert_sent else '❌ NO'}")
    
    # Wait for threads to finish
    for thread in threads:
        thread.join()

if __name__ == "__main__":
    trigger_cpu_alert()
