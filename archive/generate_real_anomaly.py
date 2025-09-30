#!/usr/bin/env python3
"""
GCP Real Anomaly Generator
Creates real infrastructure load to trigger GCP alert policies and incidents
"""

import os
import time
import threading
import subprocess
from datetime import datetime
from google.cloud import compute_v1
from google.cloud import monitoring_v3
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class GCPAnomalyGenerator:
    """Generates real anomalies in GCP to trigger incidents"""
    
    def __init__(self):
        self.project_id = os.getenv('GCP_PROJECT_ID')
        self.zone = 'us-central1-a'  # Default zone
        self.instance_client = compute_v1.InstancesClient()
        self.monitoring_client = monitoring_v3.MetricServiceClient()
        
    def create_compute_instance(self):
        """Create a compute instance for load testing"""
        print("🖥️ Creating compute instance for anomaly generation...")
        
        instance_name = f"anomaly-test-{int(time.time())}"
        
        # Instance configuration
        instance = compute_v1.Instance(
            name=instance_name,
            machine_type=f"zones/{self.zone}/machineTypes/e2-micro",  # Free tier
            disks=[
                compute_v1.AttachedDisk(
                    boot=True,
                    auto_delete=True,
                    initialize_params=compute_v1.AttachedDiskInitializeParams(
                        source_image="projects/debian-cloud/global/images/family/debian-11"
                    )
                )
            ],
            network_interfaces=[
                compute_v1.NetworkInterface(
                    network="global/networks/default",
                    access_configs=[
                        compute_v1.AccessConfig(
                            type_="ONE_TO_ONE_NAT",
                            name="External NAT"
                        )
                    ]
                )
            ],
            metadata=compute_v1.Metadata(
                items=[
                    compute_v1.Items(
                        key="startup-script",
                        value="""#!/bin/bash
# Install stress testing tool
apt-get update
apt-get install -y stress-ng

# Create high CPU load for 10 minutes
stress-ng --cpu 2 --timeout 600s &

# Create high network traffic
apt-get install -y iperf3
iperf3 -s &

# Create memory pressure
stress-ng --vm 1 --vm-bytes 80% --timeout 600s &

echo "Anomaly generation started at $(date)"
"""
                    )
                ]
            )
        )
        
        try:
            operation = self.instance_client.insert(
                project=self.project_id,
                zone=self.zone,
                instance_resource=instance
            )
            
            print(f"✅ Instance creation started: {instance_name}")
            print(f"   Operation: {operation.name}")
            print("   ⏳ Waiting for instance to boot and generate load...")
            
            # Wait for operation to complete
            self._wait_for_operation(operation)
            
            print(f"🚀 Instance {instance_name} is running and generating anomalies!")
            return instance_name
            
        except Exception as e:
            print(f"❌ Error creating instance: {e}")
            return None
    
    def _wait_for_operation(self, operation):
        """Wait for GCP operation to complete"""
        operations_client = compute_v1.ZoneOperationsClient()
        
        while True:
            result = operations_client.get(
                project=self.project_id,
                zone=self.zone,
                operation=operation.name
            )
            
            if result.status == "DONE":
                if result.error:
                    print(f"❌ Operation failed: {result.error}")
                else:
                    print("✅ Operation completed successfully")
                break
            
            print("⏳ Waiting for operation to complete...")
            time.sleep(5)
    
    def generate_high_cpu_load(self, duration_minutes=10):
        """Generate high CPU load locally (if no compute instances)"""
        print(f"🔥 Generating high CPU load for {duration_minutes} minutes...")
        
        def cpu_stress():
            """CPU stress function"""
            end_time = time.time() + (duration_minutes * 60)
            while time.time() < end_time:
                # Intensive calculation
                for i in range(1000000):
                    _ = i ** 2
        
        # Start multiple threads to max out CPU
        threads = []
        num_threads = os.cpu_count() or 4
        
        print(f"🚀 Starting {num_threads} CPU stress threads...")
        
        for i in range(num_threads):
            thread = threading.Thread(target=cpu_stress)
            thread.start()
            threads.append(thread)
        
        # Monitor and wait
        start_time = time.time()
        while any(thread.is_alive() for thread in threads):
            elapsed = int(time.time() - start_time)
            remaining = duration_minutes * 60 - elapsed
            
            if remaining > 0:
                print(f"⏳ CPU stress running... {remaining}s remaining")
                time.sleep(30)  # Update every 30 seconds
            else:
                break
        
        print("✅ CPU stress test completed!")
    
    def create_custom_metric_anomaly(self):
        """Create a custom metric that exceeds thresholds"""
        print("📊 Creating custom metric anomaly...")
        
        try:
            # Create custom metric data
            series = monitoring_v3.TimeSeries()
            series.metric.type = "custom.googleapis.com/threat_detection/anomaly_score"
            series.resource.type = "global"
            
            # Create anomaly data points
            now = time.time()
            points = []
            
            # Generate 10 minutes of anomalous data
            for i in range(10):
                point = monitoring_v3.Point()
                point.interval.end_time.seconds = int(now - (i * 60))
                
                # High anomaly score (above threshold)
                point.value.double_value = 0.95 + (i * 0.01)  # 0.95 to 1.04
                points.append(point)
            
            series.points = points
            
            # Send to monitoring
            project_name = f"projects/{self.project_id}"
            request = monitoring_v3.CreateTimeSeriesRequest(
                name=project_name,
                time_series=[series]
            )
            
            self.monitoring_client.create_time_series(request=request)
            
            print("✅ Custom metric anomaly created!")
            print("   📈 Anomaly score: 0.95+ (threshold exceeded)")
            print("   ⏱️ Duration: 10 minutes")
            
        except Exception as e:
            print(f"❌ Error creating custom metric: {e}")
    
    def trigger_network_anomaly(self):
        """Trigger network traffic anomaly"""
        print("🌐 Triggering network traffic anomaly...")
        
        # Generate high network traffic
        commands = [
            "ping -c 1000 -i 0.01 8.8.8.8",  # Fast ping
            "curl -s https://httpbin.org/bytes/10000000 > /dev/null",  # Download large file
            "wget -q -O /dev/null https://proof.ovh.net/files/100Mb.dat",  # Download test file
        ]
        
        for cmd in commands:
            try:
                print(f"🚀 Running: {cmd}")
                subprocess.run(cmd, shell=True, timeout=60)
                print("✅ Network command completed")
            except subprocess.TimeoutExpired:
                print("⏰ Network command timed out (normal)")
            except Exception as e:
                print(f"❌ Network command failed: {e}")
    
    def monitor_alert_status(self, duration_minutes=15):
        """Monitor for triggered alerts"""
        print(f"👁️ Monitoring for alerts for {duration_minutes} minutes...")
        
        end_time = time.time() + (duration_minutes * 60)
        
        while time.time() < end_time:
            try:
                # Check for incidents
                incident_client = monitoring_v3.IncidentServiceClient()
                project_name = f"projects/{self.project_id}"
                
                incidents = list(incident_client.list_incidents(parent=project_name))
                
                if incidents:
                    print(f"🚨 ALERT TRIGGERED! Found {len(incidents)} incidents:")
                    for incident in incidents:
                        print(f"   📋 Incident: {incident.incident_id}")
                        print(f"   🔥 State: {incident.state}")
                        print(f"   📅 Started: {incident.start_time}")
                        print(f"   📝 Summary: {incident.summary}")
                        print()
                else:
                    remaining = int(end_time - time.time())
                    print(f"⏳ No incidents yet... {remaining}s remaining")
                
                time.sleep(60)  # Check every minute
                
            except Exception as e:
                print(f"❌ Error checking incidents: {e}")
                time.sleep(60)
    
    def cleanup_instance(self, instance_name):
        """Clean up the test instance"""
        print(f"🧹 Cleaning up instance: {instance_name}")
        
        try:
            operation = self.instance_client.delete(
                project=self.project_id,
                zone=self.zone,
                instance=instance_name
            )
            
            print("✅ Instance deletion started")
            self._wait_for_operation(operation)
            print("✅ Instance cleaned up successfully")
            
        except Exception as e:
            print(f"❌ Error cleaning up instance: {e}")

def main():
    """Main function to generate real anomalies"""
    print("🚨 GCP REAL ANOMALY GENERATOR")
    print("=" * 60)
    print("This will create REAL infrastructure load to trigger GCP alerts!")
    print("⚠️  WARNING: This may incur small GCP charges!")
    print("=" * 60)
    
    generator = GCPAnomalyGenerator()
    
    print("\n🎯 ANOMALY GENERATION PLAN:")
    print("1. Create compute instance with high CPU load")
    print("2. Generate network traffic anomaly")
    print("3. Create custom metric anomaly")
    print("4. Monitor for triggered alerts")
    print("5. Clean up resources")
    print()
    
    # Get user confirmation
    response = input("Continue? (y/n): ").lower().strip()
    if response != 'y':
        print("❌ Anomaly generation cancelled")
        return
    
    try:
        print("\n🚀 STARTING ANOMALY GENERATION...")
        print("=" * 50)
        
        # Step 1: Create compute instance
        instance_name = generator.create_compute_instance()
        
        if instance_name:
            print(f"✅ Instance created: {instance_name}")
            print("   ⏳ Instance will generate load for 10 minutes")
            
            # Step 2: Generate network anomaly
            generator.trigger_network_anomaly()
            
            # Step 3: Create custom metric anomaly
            generator.create_custom_metric_anomaly()
            
            # Step 4: Monitor for alerts
            print("\n📊 MONITORING FOR ALERTS...")
            print("Check your GCP console now!")
            print("👉 https://console.cloud.google.com/monitoring/alerting")
            
            generator.monitor_alert_status(10)
            
            # Step 5: Cleanup
            generator.cleanup_instance(instance_name)
            
        else:
            print("❌ Failed to create instance, trying local CPU stress...")
            generator.generate_high_cpu_load(5)
            generator.trigger_network_anomaly()
            generator.create_custom_metric_anomaly()
        
        print("\n✅ ANOMALY GENERATION COMPLETE!")
        print("=" * 50)
        print("🔍 Check your GCP console for incidents:")
        print("   https://console.cloud.google.com/monitoring/alerting")
        print("\n📧 Also check your email for alerts!")
        
    except Exception as e:
        print(f"❌ Error during anomaly generation: {e}")

if __name__ == "__main__":
    main()
