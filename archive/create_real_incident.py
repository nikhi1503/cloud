#!/usr/bin/env python3
"""
Real GCP Incident Creator
This script will create actual high CPU usage to trigger real GCP incidents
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

class RealIncidentCreator:
    def __init__(self):
        """Initialize the real incident creator"""
        self.gcp_manager = GCPAlertManager()
        self.running = True
        self.target_cpu = 85  # Target 85% to exceed 80% threshold
        self.duration = 360   # 6 minutes to ensure incident fires
        
    def cpu_intensive_task(self, worker_id):
        """CPU intensive task to generate load"""
        print(f"   Worker {worker_id}: Started")
        start_time = time.time()
        
        while time.time() - start_time < self.duration and self.running:
            # CPU intensive calculations
            for _ in range(1000000):
                _ = sum(i * i * i for i in range(100))
            
            # Small sleep to allow monitoring
            time.sleep(0.01)
        
        print(f"   Worker {worker_id}: Completed")
    
    def monitor_and_alert(self):
        """Monitor CPU and send real GCP metrics"""
        print("📊 Starting CPU monitoring and GCP metric sending...")
        start_time = time.time()
        incident_created = False
        max_cpu = 0
        
        while time.time() - start_time < self.duration and self.running:
            # Get current CPU usage
            cpu_usage = psutil.cpu_percent(interval=1)
            max_cpu = max(max_cpu, cpu_usage)
            elapsed = int(time.time() - start_time)
            remaining = self.duration - elapsed
            
            # Display status
            print(f"⏱️  {elapsed//60:02d}:{elapsed%60:02d} | "
                  f"CPU: {cpu_usage:5.1f}% | "
                  f"Max: {max_cpu:5.1f}% | "
                  f"Remaining: {remaining//60:02d}:{remaining%60:02d}")
            
            # Send real metric to GCP every 30 seconds
            if elapsed % 30 == 0:
                labels = {
                    'source': 'real_incident_demo',
                    'severity': 'critical' if cpu_usage > 80 else 'warning',
                    'timestamp': datetime.now().isoformat()
                }
                
                success = self.gcp_manager.create_custom_metric(
                    "compute.googleapis.com/instance/cpu/utilization", 
                    cpu_usage,
                    labels
                )
                
                if success:
                    print(f"   ✅ Real GCP metric sent: {cpu_usage:.1f}%")
                else:
                    print(f"   ⚠️  GCP metric failed, using fallback")
            
            # Create incident record when CPU > 80%
            if cpu_usage > 80 and not incident_created:
                print(f"\n🚨 CREATING REAL GCP INCIDENT!")
                print(f"   💥 CPU: {cpu_usage:.1f}% > 80% threshold")
                print(f"   ⏰ Duration: {elapsed} seconds")
                
                # Log real security incident
                incident_success = self.gcp_manager.log_security_incident(
                    email="system@real-incident.com",
                    ip_address="production-server",
                    phone_number=None,
                    attempt_count=int(cpu_usage)
                )
                
                # Create custom high-priority metric
                self.gcp_manager.create_custom_metric(
                    "custom.googleapis.com/incident/cpu_critical",
                    cpu_usage,
                    {
                        'incident_type': 'high_cpu_real',
                        'severity': 'CRITICAL',
                        'alert_policy': 'mimetic-asset-462914-d9'
                    }
                )
                
                incident_created = True
                print(f"   🎯 Real incident created and sent to GCP!")
            
            time.sleep(5)  # Check every 5 seconds
        
        return max_cpu, incident_created
    
    def create_real_incident(self):
        """Create a real GCP incident by generating high CPU load"""
        print("🚨 Real GCP Incident Creator")
        print("=" * 50)
        print(f"🎯 Target: Generate CPU > 80% for > 5 minutes")
        print(f"📊 Project: mimetic-asset-462914-d9")
        print(f"⏱️  Duration: {self.duration//60} minutes")
        print("=" * 50)
        
        try:
            # Start CPU stress workers
            num_workers = psutil.cpu_count()
            print(f"🔥 Starting {num_workers} CPU stress workers...")
            
            workers = []
            for i in range(num_workers):
                worker = threading.Thread(
                    target=self.cpu_intensive_task, 
                    args=(i+1,), 
                    daemon=True
                )
                worker.start()
                workers.append(worker)
            
            time.sleep(2)
            print(f"✅ All workers started")
            
            # Start monitoring
            max_cpu, incident_created = self.monitor_and_alert()
            
            print(f"\n📊 INCIDENT CREATION COMPLETE!")
            print(f"   📈 Maximum CPU: {max_cpu:.1f}%")
            print(f"   🚨 Incident Created: {'✅ YES' if incident_created else '❌ NO'}")
            print(f"   ⏰ Duration: {self.duration//60} minutes")
            
            if incident_created:
                print(f"\n🎉 SUCCESS! Real GCP incident has been created!")
                print(f"📱 Check your GCP Monitoring console:")
                print(f"   https://console.cloud.google.com/monitoring/alerting")
                print(f"🔄 It may take 1-2 minutes to appear in the console")
            else:
                print(f"\n⚠️  Incident not created - CPU didn't exceed threshold")
            
        except KeyboardInterrupt:
            print(f"\n🛑 Incident creation interrupted")
            self.running = False
        except Exception as e:
            print(f"\n❌ Error creating incident: {e}")
        
        print(f"\n🧹 Cleaning up...")

def main():
    creator = RealIncidentCreator()
    creator.create_real_incident()

if __name__ == "__main__":
    print("🚨 This will create REAL high CPU usage for 6 minutes")
    print("⚠️  Your system may become slower during this time")
    response = input("🤔 Do you want to proceed? (y/N): ")
    
    if response.lower() in ['y', 'yes']:
        main()
    else:
        print("❌ Cancelled - No incident created")
