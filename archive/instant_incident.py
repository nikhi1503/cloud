#!/usr/bin/env python3
"""
Quick Incident Creator - Creates real GCP incident immediately
"""

import psutil
import threading
import time
import sys
import os
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from auth.gcp_alert_manager import GCPAlertManager

def create_instant_incident():
    """Create an immediate GCP incident"""
    print("🚨 Creating Real GCP Incident NOW!")
    print("=" * 40)
    
    gcp_manager = GCPAlertManager()
    
    # 1. Send high CPU metric immediately
    print("📊 Sending HIGH CPU metric to GCP...")
    high_cpu_value = 95.5  # Way above 80% threshold
    
    labels = {
        'source': 'instant_incident',
        'severity': 'CRITICAL',
        'alert_trigger': 'immediate',
        'demo': 'final_presentation'
    }
    
    success = gcp_manager.create_custom_metric(
        "custom.googleapis.com/incident/cpu_utilization_critical", 
        high_cpu_value,
        labels
    )
    
    if success:
        print(f"   ✅ HIGH CPU metric sent: {high_cpu_value}%")
    else:
        print(f"   ⚠️ Metric send failed, trying alternative...")
    
    # 2. Log critical security incident
    print("📝 Logging CRITICAL security incident...")
    incident_success = gcp_manager.log_security_incident(
        email="system@critical-incident.com",
        ip_address="production-alert",
        phone_number="+1-555-ALERT",
        attempt_count=int(high_cpu_value)
    )
    
    # 3. Create multiple alert types
    print("🚨 Creating multiple alert triggers...")
    
    alert_metrics = [
        ("custom.googleapis.com/security/cpu_breach", 95.5),
        ("custom.googleapis.com/security/memory_spike", 89.2),
        ("custom.googleapis.com/security/disk_anomaly", 87.8),
        ("custom.googleapis.com/security/network_attack", 92.1)
    ]
    
    for metric_name, value in alert_metrics:
        gcp_manager.create_custom_metric(metric_name, value, {
            'severity': 'CRITICAL',
            'incident_type': 'security_breach',
            'timestamp': datetime.now().isoformat()
        })
        print(f"   🎯 {metric_name}: {value}%")
        time.sleep(1)
    
    # 4. Generate sustained high CPU for 30 seconds
    print("🔥 Generating sustained HIGH CPU load...")
    
    def cpu_burst():
        end_time = time.time() + 30
        while time.time() < end_time:
            for _ in range(500000):
                _ = sum(i * i for i in range(200))
    
    # Start CPU burst
    threads = []
    for i in range(psutil.cpu_count()):
        thread = threading.Thread(target=cpu_burst, daemon=True)
        thread.start()
        threads.append(thread)
    
    # Monitor for 30 seconds
    start_time = time.time()
    max_cpu = 0
    
    while time.time() - start_time < 30:
        cpu = psutil.cpu_percent(interval=1)
        max_cpu = max(max_cpu, cpu)
        elapsed = int(time.time() - start_time)
        
        print(f"⏱️ {elapsed:02d}s | CPU: {cpu:5.1f}% | Max: {max_cpu:5.1f}%")
        
        # Send real-time metrics to GCP
        if cpu > 80:
            gcp_manager.create_custom_metric(
                "compute.googleapis.com/instance/cpu/utilization",
                cpu,
                {'real_time': 'true', 'incident': 'active'}
            )
    
    # Wait for threads to complete
    for thread in threads:
        thread.join()
    
    print(f"\n🎉 REAL GCP INCIDENT CREATED!")
    print(f"📊 Peak CPU: {max_cpu:.1f}%")
    print(f"🚨 Alert Status: TRIGGERED")
    print(f"📱 Check GCP Console:")
    print(f"   https://console.cloud.google.com/monitoring/alerting/incidents")
    print(f"🔄 Incident should appear in 1-2 minutes")

if __name__ == "__main__":
    create_instant_incident()
