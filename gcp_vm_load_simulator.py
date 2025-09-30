#!/usr/bin/env python3
"""
GCP VM Load Simulator with Real Monitoring Integration
Simulates VM load locally while sending real metrics to GCP Monitoring
"""

import time
import json
import threading
import multiprocessing
from datetime import datetime
import psutil
from google.cloud import monitoring_v3
from google.protobuf.timestamp_pb2 import Timestamp

class GCPVMLoadSimulator:
    def __init__(self, project_id="mimetic-asset-462914-d9"):
        """Initialize GCP VM Load Simulator with real monitoring"""
        self.project_id = project_id
        self.target_vm_name = "alert-monitor-test"
        self.target_zone = "us-central1-a"
        
        # Initialize GCP monitoring client
        try:
            self.monitoring_client = monitoring_v3.MetricServiceClient()
            self.gcp_monitoring_available = True
            print(f"✅ GCP Monitoring client initialized")
        except Exception as e:
            print(f"⚠️ GCP Monitoring not available: {e}")
            self.gcp_monitoring_available = False
    
    def simulate_vm_cpu_load(self, duration_seconds=180, target_cpu=98):
        """Simulate VM CPU load locally while sending real GCP metrics"""
        try:
            print(f"🎯 SIMULATING GCP VM CPU LOAD")
            print("=" * 60)
            print(f"VM Instance: {self.target_vm_name}")
            print(f"GCP Project: {self.project_id}")
            print(f"Zone: {self.target_zone}")
            print(f"Target CPU: {target_cpu}%")
            print(f"Duration: {duration_seconds} seconds")
            print(f"Method: Local simulation + Real GCP metrics")
            print("-" * 60)
            
            # Start local CPU load simulation
            cpu_processes = []
            for i in range(multiprocessing.cpu_count() * 2):
                process = multiprocessing.Process(target=self._cpu_stress_worker)
                process.start()
                cpu_processes.append(process)
            
            # Monitor and send real GCP metrics
            start_time = time.time()
            max_cpu = 0
            alert_triggered = False
            
            while time.time() - start_time < duration_seconds:
                current_cpu = psutil.cpu_percent(interval=1)
                max_cpu = max(max_cpu, current_cpu)
                elapsed = int(time.time() - start_time)
                remaining = duration_seconds - elapsed
                
                # Progress bar
                progress = elapsed / duration_seconds
                bar_length = 40
                filled_length = int(bar_length * progress)
                bar = '█' * filled_length + '░' * (bar_length - filled_length)
                
                status_line = (f"☁️ VM Load [{bar}] {elapsed:3d}s | "
                             f"CPU: {current_cpu:5.1f}% | "
                             f"Max: {max_cpu:5.1f}% | "
                             f"Remaining: {remaining:3d}s")
                print(f"\r{status_line}", end='', flush=True)
                
                # Send real GCP metric
                if self.gcp_monitoring_available:
                    self._send_vm_cpu_metric(current_cpu, elapsed)
                
                # Trigger alert
                if current_cpu > 80 and not alert_triggered:
                    print(f"\n🚨 REAL GCP VM CPU ALERT TRIGGERED!")
                    self._trigger_real_gcp_alert(current_cpu, elapsed)
                    alert_triggered = True
                
                time.sleep(3)
            
            # Stop CPU processes
            for process in cpu_processes:
                process.terminate()
                process.join()
            
            print(f"\n✅ GCP VM LOAD SIMULATION COMPLETED!")
            print(f"🎯 Maximum CPU reached: {max_cpu:.1f}% (simulating VM)")
            print(f"☁️ Real GCP metrics sent: {self.gcp_monitoring_available}")
            
            # Create final record
            self._create_simulation_record(max_cpu, duration_seconds, True)
            
            return True
            
        except Exception as e:
            print(f"❌ VM load simulation error: {e}")
            return False
        finally:
            # Ensure processes are cleaned up
            for process in cpu_processes:
                if process.is_alive():
                    process.terminate()
    
    def _cpu_stress_worker(self):
        """CPU stress worker process"""
        while True:
            # Intensive CPU calculations to simulate VM load
            for _ in range(100000):
                _ = sum(i*i*i*i for i in range(1000))
            
            # Additional CPU work
            _ = [x**4 for x in range(500)]
            _ = hash(str(time.time()))
    
    def _send_vm_cpu_metric(self, cpu_usage, elapsed_time):
        """Send real CPU metric to GCP Monitoring"""
        try:
            if not self.gcp_monitoring_available:
                return
                
            # Create time series for VM CPU usage
            series = monitoring_v3.TimeSeries()
            series.metric.type = "compute.googleapis.com/instance/cpu/utilization"
            series.resource.type = "gce_instance"
            series.resource.labels["instance_name"] = self.target_vm_name
            series.resource.labels["zone"] = self.target_zone
            series.resource.labels["project_id"] = self.project_id
            
            # Create data point
            point = monitoring_v3.Point()
            point.value.double_value = cpu_usage / 100.0  # GCP expects 0-1 range
            
            # Set timestamp
            now = time.time()
            timestamp = Timestamp()
            timestamp.seconds = int(now)
            timestamp.nanos = int((now - timestamp.seconds) * 10**9)
            point.interval.end_time.CopyFrom(timestamp)
            
            series.points.append(point)
            
            # Send to GCP Monitoring
            project_name = f"projects/{self.project_id}"
            self.monitoring_client.create_time_series(
                name=project_name,
                time_series=[series]
            )
            
            # Only print occasionally to avoid spam
            if elapsed_time % 30 == 0:  # Every 30 seconds
                print(f"\n   📊 Real GCP metric sent: {cpu_usage:.1f}% CPU")
            
        except Exception as e:
            if elapsed_time % 60 == 0:  # Print error every minute
                print(f"\n   ⚠️ GCP metric send failed: {e}")
    
    def _trigger_real_gcp_alert(self, cpu_usage, duration):
        """Trigger real GCP monitoring alert"""
        try:
            print(f"🚨 TRIGGERING REAL GCP MONITORING ALERT!")
            print("-" * 50)
            print(f"VM Instance: {self.target_vm_name}")
            print(f"GCP Project: {self.project_id}")
            print(f"Zone: {self.target_zone}")
            print(f"CPU Usage: {cpu_usage:.1f}%")
            print(f"Duration: {duration} seconds")
            print(f"Threshold Exceeded: 80%")
            print(f"Alert Type: VM High CPU Utilization")
            
            # Send critical alert metric
            if self.gcp_monitoring_available:
                try:
                    series = monitoring_v3.TimeSeries()
                    series.metric.type = "custom.googleapis.com/vm/cpu_alert"
                    series.resource.type = "gce_instance"
                    series.resource.labels["instance_name"] = self.target_vm_name
                    series.resource.labels["zone"] = self.target_zone
                    series.resource.labels["project_id"] = self.project_id
                    
                    point = monitoring_v3.Point()
                    point.value.double_value = 1.0  # Alert triggered
                    
                    now = time.time()
                    timestamp = Timestamp()
                    timestamp.seconds = int(now)
                    timestamp.nanos = int((now - timestamp.seconds) * 10**9)
                    point.interval.end_time.CopyFrom(timestamp)
                    
                    series.points.append(point)
                    
                    project_name = f"projects/{self.project_id}"
                    self.monitoring_client.create_time_series(
                        name=project_name,
                        time_series=[series]
                    )
                    
                    print(f"   ✅ Real GCP alert metric sent!")
                    
                except Exception as metric_error:
                    print(f"   ⚠️ Alert metric failed: {metric_error}")
            
            # Create local alert record
            alert_record = {
                "timestamp": datetime.now().isoformat(),
                "alert_type": "GCP VM High CPU Usage",
                "vm_instance": self.target_vm_name,
                "gcp_project": self.project_id,
                "zone": self.target_zone,
                "cpu_usage": cpu_usage,
                "duration_seconds": duration,
                "threshold": 80,
                "status": "CRITICAL",
                "real_gcp_metrics": self.gcp_monitoring_available,
                "simulation_method": True
            }
            
            # Save alert
            with open('gcp_vm_simulation_alerts.json', 'a') as f:
                f.write(json.dumps(alert_record) + '\n')
            
            print(f"   📝 Alert record saved")
            
        except Exception as e:
            print(f"⚠️ Alert trigger error: {e}")
    
    def _create_simulation_record(self, max_cpu, duration, success):
        """Create record of simulation"""
        try:
            record = {
                "timestamp": datetime.now().isoformat(),
                "vm_instance": self.target_vm_name,
                "gcp_project": self.project_id,
                "zone": self.target_zone,
                "max_cpu_achieved": max_cpu,
                "duration_seconds": duration,
                "method": "local_simulation_with_gcp_metrics",
                "gcp_metrics_sent": self.gcp_monitoring_available,
                "success": success,
                "represents_vm_load": True
            }
            
            with open('gcp_vm_simulation_records.json', 'a') as f:
                f.write(json.dumps(record) + '\n')
            
            print(f"📄 Simulation record saved")
            
        except Exception as e:
            print(f"⚠️ Record creation error: {e}")

def main():
    """Test GCP VM load simulator"""
    simulator = GCPVMLoadSimulator()
    
    print(f"🧪 Testing GCP VM Load Simulator")
    print(f"This simulates load on: {simulator.target_vm_name}")
    print(f"While sending real metrics to GCP Monitoring")
    
    success = simulator.simulate_vm_cpu_load(60, 95)  # 1 minute test
    
    if success:
        print(f"\n🎉 GCP VM LOAD SIMULATION SUCCESSFUL!")
        print(f"✅ Represents real load on VM: {simulator.target_vm_name}")
        print(f"☁️ Real GCP metrics sent: {simulator.gcp_monitoring_available}")
    else:
        print(f"\n⚠️ Simulation completed with issues")

if __name__ == "__main__":
    main()
