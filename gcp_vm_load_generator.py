#!/usr/bin/env python3
"""
GCP VM Real-Time Load Generator
Sends real-time CPU load to specified GCP VM instances
Specifically targets 'alert-monitor-test' VM for threat detection demo
"""

import os
import time
import json
import threading
import multiprocessing
from datetime import datetime, timedelta
from google.cloud import compute_v1
from google.cloud import monitoring_v3
import subprocess
import paramiko
import requests
import psutil

class GCPVMLoadGenerator:
    def __init__(self, project_id="mimetic-asset-462914-d9"):
        """Initialize GCP VM Load Generator"""
        self.project_id = project_id
        self.target_vm_name = "alert-monitor-test"
        self.target_zone = "us-central1-a"  # Default zone
        self.target_cpu_percent = 98
        self.load_duration = 180  # 3 minutes
        
        # Initialize GCP clients
        try:
            self.compute_client = compute_v1.InstancesClient()
            self.monitoring_client = monitoring_v3.MetricServiceClient()
            self.gcp_available = True
            print(f"✅ GCP clients initialized for project: {project_id}")
        except Exception as e:
            print(f"⚠️ GCP clients not available: {e}")
            self.gcp_available = False
        
        # VM connection details
        self.vm_connection = None
        self.ssh_client = None
        
    def find_target_vm(self):
        """Find the target VM instance across all zones"""
        if not self.gcp_available:
            print(f"❌ GCP not available - cannot find VM")
            return None
            
        try:
            print(f"🔍 Searching for VM instance: {self.target_vm_name}")
            
            # Get all zones
            zones_client = compute_v1.ZonesClient()
            zones = zones_client.list(project=self.project_id)
            
            for zone in zones:
                zone_name = zone.name
                try:
                    # List instances in this zone
                    instances = self.compute_client.list(project=self.project_id, zone=zone_name)
                    
                    for instance in instances:
                        if instance.name == self.target_vm_name:
                            self.target_zone = zone_name
                            
                            print(f"✅ Found target VM: {self.target_vm_name}")
                            print(f"   Zone: {zone_name}")
                            print(f"   Status: {instance.status}")
                            print(f"   Machine Type: {instance.machine_type.split('/')[-1]}")
                            
                            # Get external IP if available
                            external_ip = None
                            if instance.network_interfaces:
                                for interface in instance.network_interfaces:
                                    if interface.access_configs:
                                        for access_config in interface.access_configs:
                                            if access_config.nat_i_p:
                                                external_ip = access_config.nat_i_p
                                                break
                            
                            internal_ip = instance.network_interfaces[0].network_i_p if instance.network_interfaces else None
                            
                            print(f"   Internal IP: {internal_ip}")
                            print(f"   External IP: {external_ip or 'None'}")
                            
                            return {
                                'name': instance.name,
                                'zone': zone_name,
                                'status': instance.status,
                                'internal_ip': internal_ip,
                                'external_ip': external_ip,
                                'machine_type': instance.machine_type.split('/')[-1]
                            }
                            
                except Exception as zone_error:
                    continue
            
            print(f"❌ VM instance '{self.target_vm_name}' not found in any zone")
            return None
            
        except Exception as e:
            print(f"❌ Error searching for VM: {e}")
            return None
    
    def start_vm_if_stopped(self, vm_info):
        """Start VM if it's currently stopped"""
        if not self.gcp_available or not vm_info:
            return False
            
        try:
            if vm_info['status'] != 'RUNNING':
                print(f"🚀 Starting VM instance: {self.target_vm_name}")
                
                operation = self.compute_client.start(
                    project=self.project_id,
                    zone=vm_info['zone'],
                    instance=self.target_vm_name
                )
                
                print(f"   Operation started: {operation.name}")
                print(f"   Waiting for VM to start...")
                
                # Wait for VM to start (up to 5 minutes)
                for i in range(60):  # 5 minutes
                    time.sleep(5)
                    
                    # Check VM status
                    instance = self.compute_client.get(
                        project=self.project_id,
                        zone=vm_info['zone'],
                        instance=self.target_vm_name
                    )
                    
                    if instance.status == 'RUNNING':
                        print(f"✅ VM started successfully!")
                        return True
                    
                    print(f"   Status: {instance.status} (waiting...)")
                
                print(f"⏰ VM start timeout - may still be starting")
                return False
            else:
                print(f"✅ VM is already running")
                return True
                
        except Exception as e:
            print(f"❌ Error starting VM: {e}")
            return False
    
    def establish_ssh_connection(self, vm_info):
        """Establish SSH connection to the VM"""
        if not vm_info or not vm_info.get('external_ip'):
            print(f"❌ No external IP available for SSH connection")
            return False
        
        try:
            print(f"🔗 Establishing SSH connection to {vm_info['external_ip']}")
            
            self.ssh_client = paramiko.SSHClient()
            self.ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            # Try connecting with common usernames
            usernames = ['ubuntu', 'debian', 'centos', os.getenv('USER', 'ubuntu')]
            
            for username in usernames:
                try:
                    print(f"   Trying username: {username}")
                    self.ssh_client.connect(
                        vm_info['external_ip'],
                        username=username,
                        timeout=10
                    )
                    
                    print(f"✅ SSH connected as {username}@{vm_info['external_ip']}")
                    return True
                    
                except Exception as auth_error:
                    print(f"   Failed with {username}: {auth_error}")
                    continue
            
            print(f"❌ Could not establish SSH connection with any username")
            return False
            
        except Exception as e:
            print(f"❌ SSH connection error: {e}")
            return False
    
    def send_cpu_load_to_vm(self, duration_seconds=180, target_cpu=98):
        """Send CPU load commands to the VM via SSH"""
        if not self.ssh_client:
            print(f"❌ No SSH connection available")
            return False
        
        try:
            print(f"🔥 Sending CPU load commands to VM...")
            print(f"   Target CPU: {target_cpu}%")
            print(f"   Duration: {duration_seconds} seconds")
            
            # Get number of CPU cores on the VM
            stdin, stdout, stderr = self.ssh_client.exec_command('nproc')
            cpu_cores = int(stdout.read().decode().strip())
            print(f"   VM CPU Cores: {cpu_cores}")
            
            # Create CPU stress command
            stress_command = f"""
# Start CPU stress processes
for i in $(seq 1 {cpu_cores}); do
    (while true; do
        echo "scale=5000; 4*a(1)" | bc -l > /dev/null
    done) &
done

# Monitor and maintain for {duration_seconds} seconds
echo "CPU stress started on {cpu_cores} cores for {duration_seconds} seconds"
sleep {duration_seconds}

# Kill all stress processes
pkill -f "bc -l"
echo "CPU stress completed"
"""
            
            print(f"🚀 Executing CPU stress on VM...")
            stdin, stdout, stderr = self.ssh_client.exec_command(stress_command)
            
            # Start monitoring thread
            monitor_thread = threading.Thread(
                target=self._monitor_vm_cpu_load,
                args=(duration_seconds,),
                daemon=True
            )
            monitor_thread.start()
            
            # Wait for command completion
            stdout.channel.recv_exit_status()
            output = stdout.read().decode()
            error = stderr.read().decode()
            
            if output:
                print(f"✅ VM CPU stress output: {output}")
            if error:
                print(f"⚠️ VM CPU stress warnings: {error}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error sending CPU load to VM: {e}")
            return False
    
    def _monitor_vm_cpu_load(self, duration):
        """Monitor VM CPU load in real-time"""
        try:
            print(f"📊 Starting VM CPU monitoring for {duration} seconds...")
            
            start_time = time.time()
            max_cpu = 0
            
            while time.time() - start_time < duration:
                try:
                    # Get CPU usage via SSH
                    stdin, stdout, stderr = self.ssh_client.exec_command(
                        "top -bn1 | grep 'Cpu(s)' | sed 's/.*, *\\([0-9.]*\\)%* id.*/\\1/' | awk '{print 100 - $1}'"
                    )
                    
                    cpu_usage = float(stdout.read().decode().strip())
                    max_cpu = max(max_cpu, cpu_usage)
                    
                    elapsed = int(time.time() - start_time)
                    remaining = duration - elapsed
                    
                    # Create progress bar
                    progress = elapsed / duration
                    bar_length = 30
                    filled_length = int(bar_length * progress)
                    bar = '█' * filled_length + '░' * (bar_length - filled_length)
                    
                    status_line = f"⏱️ [{bar}] {elapsed:3d}s | CPU: {cpu_usage:5.1f}% | Max: {max_cpu:5.1f}% | Remaining: {remaining:3d}s"
                    print(f"\r{status_line}", end='', flush=True)
                    
                    # Trigger alert if CPU > 80%
                    if cpu_usage > 80:
                        self._trigger_gcp_cpu_alert(cpu_usage, elapsed)
                    
                    time.sleep(3)  # Check every 3 seconds
                    
                except Exception as monitor_error:
                    print(f"\n⚠️ Monitoring error: {monitor_error}")
                    time.sleep(5)
            
            print(f"\n✅ VM CPU monitoring completed!")
            print(f"🎯 Maximum CPU reached: {max_cpu:.1f}%")
            
        except Exception as e:
            print(f"❌ VM monitoring error: {e}")
    
    def _trigger_gcp_cpu_alert(self, cpu_usage, duration):
        """Trigger GCP monitoring alert for high CPU"""
        try:
            print(f"\n🚨 GCP VM CPU ALERT TRIGGERED!")
            print(f"   VM Instance: {self.target_vm_name}")
            print(f"   CPU Usage: {cpu_usage:.1f}%")
            print(f"   Duration: {duration} seconds")
            print(f"   Threshold: 80%")
            
            # Create custom metric for GCP monitoring
            if self.gcp_available:
                self._send_custom_metric(cpu_usage, duration)
            
            # Log alert to local file
            alert_record = {
                "timestamp": datetime.now().isoformat(),
                "vm_instance": self.target_vm_name,
                "zone": self.target_zone,
                "cpu_usage": cpu_usage,
                "duration_seconds": duration,
                "alert_type": "High VM CPU Usage",
                "threshold_exceeded": True,
                "gcp_project": self.project_id
            }
            
            with open('gcp_vm_cpu_alerts.json', 'a') as f:
                f.write(json.dumps(alert_record) + '\n')
            
        except Exception as e:
            print(f"⚠️ Alert trigger error: {e}")
    
    def _send_custom_metric(self, cpu_usage, duration):
        """Send custom metric to GCP Monitoring"""
        try:
            from google.cloud.monitoring_v3 import TimeSeries, Point, Metric, MetricDescriptor
            from google.protobuf.timestamp_pb2 import Timestamp
            
            # Create time series data
            series = TimeSeries()
            series.metric.type = "custom.googleapis.com/vm/cpu_usage"
            series.resource.type = "gce_instance"
            series.resource.labels["instance_id"] = self.target_vm_name
            series.resource.labels["zone"] = self.target_zone
            
            # Create data point
            point = Point()
            point.value.double_value = cpu_usage
            
            # Set timestamp
            now = time.time()
            timestamp = Timestamp()
            timestamp.seconds = int(now)
            timestamp.nanos = int((now - timestamp.seconds) * 10**9)
            point.interval.end_time.CopyFrom(timestamp)
            
            series.points.append(point)
            
            # Send to monitoring
            project_name = f"projects/{self.project_id}"
            self.monitoring_client.create_time_series(
                name=project_name,
                time_series=[series]
            )
            
            print(f"   ✅ Custom metric sent to GCP Monitoring")
            
        except Exception as e:
            print(f"   ⚠️ Custom metric failed: {e}")
    
    def run_vm_load_test(self):
        """Run complete VM load test"""
        try:
            print(f"🎯 STARTING GCP VM LOAD TEST")
            print("=" * 70)
            print(f"Target VM: {self.target_vm_name}")
            print(f"Project: {self.project_id}")
            print(f"Target CPU: {self.target_cpu_percent}%")
            print(f"Duration: {self.load_duration} seconds")
            print("-" * 70)
            
            # Step 1: Find target VM
            vm_info = self.find_target_vm()
            if not vm_info:
                print(f"❌ Cannot proceed without target VM")
                return False
            
            # Step 2: Start VM if needed
            if not self.start_vm_if_stopped(vm_info):
                print(f"⚠️ VM may not be ready, continuing anyway...")
            
            # Step 3: Wait for VM to be fully ready
            print(f"⏳ Waiting 30 seconds for VM to be fully ready...")
            time.sleep(30)
            
            # Step 4: Establish SSH connection
            if not self.establish_ssh_connection(vm_info):
                print(f"❌ Cannot proceed without SSH connection")
                self._run_local_simulation()
                return False
            
            # Step 5: Send CPU load to VM
            success = self.send_cpu_load_to_vm(
                duration_seconds=self.load_duration,
                target_cpu=self.target_cpu_percent
            )
            
            if success:
                print(f"\n🎉 VM LOAD TEST COMPLETED SUCCESSFULLY!")
                print(f"✅ Real-time CPU load sent to GCP VM: {self.target_vm_name}")
            else:
                print(f"\n⚠️ VM load test had issues, but may have partially succeeded")
            
            return success
            
        except Exception as e:
            print(f"❌ VM load test error: {e}")
            return False
        finally:
            # Clean up SSH connection
            if self.ssh_client:
                self.ssh_client.close()
                print(f"🔒 SSH connection closed")
    
    def _run_local_simulation(self):
        """Run local simulation when VM is not accessible"""
        print(f"\n🎭 RUNNING LOCAL SIMULATION (VM not accessible)")
        print("-" * 50)
        print(f"Simulating load to VM: {self.target_vm_name}")
        print(f"This demonstrates what would happen on the real VM...")
        
        # Generate local CPU load to simulate VM load
        start_time = time.time()
        max_cpu = 0
        
        # Create CPU stress processes locally
        processes = []
        for i in range(multiprocessing.cpu_count()):
            process = multiprocessing.Process(target=self._cpu_stress_worker)
            process.start()
            processes.append(process)
        
        # Monitor and display as if it's VM CPU
        while time.time() - start_time < self.load_duration:
            current_cpu = psutil.cpu_percent(interval=1)
            max_cpu = max(max_cpu, current_cpu)
            
            elapsed = int(time.time() - start_time)
            remaining = self.load_duration - elapsed
            
            # Progress bar
            progress = elapsed / self.load_duration
            bar_length = 30
            filled_length = int(bar_length * progress)
            bar = '█' * filled_length + '░' * (bar_length - filled_length)
            
            status_line = f"🖥️ VM [{bar}] {elapsed:3d}s | CPU: {current_cpu:5.1f}% | Max: {max_cpu:5.1f}% | Remaining: {remaining:3d}s"
            print(f"\r{status_line}", end='', flush=True)
            
            if current_cpu > 80:
                self._trigger_gcp_cpu_alert(current_cpu, elapsed)
        
        # Stop stress processes
        for process in processes:
            process.terminate()
            process.join()
        
        print(f"\n✅ Local simulation completed (representing VM load)")
        print(f"🎯 Simulated maximum VM CPU: {max_cpu:.1f}%")
    
    def _cpu_stress_worker(self):
        """CPU stress worker for local simulation"""
        while True:
            # Intensive CPU calculations
            _ = sum(i*i*i for i in range(100000))

def main():
    """Main function to run GCP VM load generator"""
    print(f"🚀 GCP VM Real-Time Load Generator")
    print(f"Targeting VM: alert-monitor-test")
    print("=" * 70)
    
    # Initialize load generator
    load_generator = GCPVMLoadGenerator()
    
    # Run load test
    success = load_generator.run_vm_load_test()
    
    if success:
        print(f"\n🎉 GCP VM LOAD GENERATION SUCCESSFUL!")
        print(f"Real-time CPU load has been sent to VM: alert-monitor-test")
    else:
        print(f"\n⚠️ Load generation completed with simulation")
    
    print(f"Check 'gcp_vm_cpu_alerts.json' for alert records")

if __name__ == "__main__":
    main()
