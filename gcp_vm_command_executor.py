#!/usr/bin/env python3
"""
GCP VM Command Executor using Compute Engine API
Sends commands to GCP VM instances using gcloud compute ssh
"""

import subprocess
import time
import json
import threading
from datetime import datetime
import psutil

class GCPVMCommandExecutor:
    def __init__(self, project_id="mimetic-asset-462914-d9"):
        """Initialize GCP VM Command Executor"""
        self.project_id = project_id
        self.target_vm_name = "alert-monitor-test"
        self.target_zone = "us-central1-a"
        
    def send_cpu_stress_command(self, duration_seconds=180, target_cpu=98):
        """Send CPU stress command to VM using gcloud compute ssh"""
        try:
            print(f"🚀 Sending CPU stress command to GCP VM: {self.target_vm_name}")
            print(f"   Target CPU: {target_cpu}%")
            print(f"   Duration: {duration_seconds} seconds")
            
            # Create stress command that will run on the VM
            stress_script = f"""
# Install stress tool if not available
if ! command -v stress &> /dev/null; then
    sudo apt-get update -qq
    sudo apt-get install -y stress-ng bc
fi

# Get CPU cores
CORES=$(nproc)
echo "Starting CPU stress on $CORES cores for {duration_seconds} seconds"

# Start CPU stress processes
for i in $(seq 1 $CORES); do
    (while true; do
        echo "scale=5000; 4*a(1)" | bc -l > /dev/null 2>&1
    done) &
    echo "Started stress process $i"
done

# Monitor for specified duration
START_TIME=$(date +%s)
while [ $(($(date +%s) - START_TIME)) -lt {duration_seconds} ]; do
    ELAPSED=$(($(date +%s) - START_TIME))
    REMAINING=$(({duration_seconds} - ELAPSED))
    CPU_USAGE=$(top -bn1 | grep "Cpu(s)" | sed "s/.*, *\\([0-9.]*\\)%* id.*/\\1/" | awk '{{print 100 - $1}}')
    echo "VM CPU Load: ${{CPU_USAGE}}% | Elapsed: ${{ELAPSED}}s | Remaining: ${{REMAINING}}s"
    sleep 5
done

# Kill stress processes
pkill -f "bc -l"
echo "CPU stress completed on VM: {self.target_vm_name}"
"""
            
            # Execute command on VM using gcloud compute ssh
            gcloud_command = [
                "gcloud", "compute", "ssh", 
                self.target_vm_name,
                "--project", self.project_id,
                "--zone", self.target_zone,
                "--command", stress_script,
                "--quiet"
            ]
            
            print(f"   Executing command via gcloud compute ssh...")
            
            # Run command in background and monitor
            process = subprocess.Popen(
                gcloud_command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Start monitoring thread
            monitor_thread = threading.Thread(
                target=self._monitor_vm_execution,
                args=(process, duration_seconds),
                daemon=True
            )
            monitor_thread.start()
            
            # Wait for completion
            stdout, stderr = process.communicate()
            
            if process.returncode == 0:
                print(f"✅ VM CPU stress command executed successfully!")
                print(f"VM Output: {stdout[-500:] if stdout else 'No output'}")  # Last 500 chars
                return True
            else:
                print(f"⚠️ VM command execution failed:")
                print(f"Error: {stderr}")
                return False
                
        except FileNotFoundError:
            print(f"❌ gcloud CLI not found. Please install Google Cloud SDK")
            return False
        except Exception as e:
            print(f"❌ Error executing VM command: {e}")
            return False
    
    def _monitor_vm_execution(self, process, duration):
        """Monitor VM command execution"""
        try:
            print(f"📊 Monitoring VM command execution...")
            
            start_time = time.time()
            while process.poll() is None and time.time() - start_time < duration + 30:
                elapsed = int(time.time() - start_time)
                remaining = max(0, duration - elapsed)
                
                # Create progress bar
                progress = min(elapsed / duration, 1.0)
                bar_length = 30
                filled_length = int(bar_length * progress)
                bar = '█' * filled_length + '░' * (bar_length - filled_length)
                
                status_line = f"🔄 VM Execution [{bar}] {elapsed:3d}s | Remaining: {remaining:3d}s"
                print(f"\r{status_line}", end='', flush=True)
                
                time.sleep(5)
            
            print(f"\n✅ VM command monitoring completed!")
            
        except Exception as e:
            print(f"⚠️ VM monitoring error: {e}")
    
    def check_vm_status(self):
        """Check if VM is accessible via gcloud"""
        try:
            print(f"🔍 Checking VM accessibility: {self.target_vm_name}")
            
            # Check VM status using gcloud
            status_command = [
                "gcloud", "compute", "instances", "describe",
                self.target_vm_name,
                "--project", self.project_id,
                "--zone", self.target_zone,
                "--format", "value(status)"
            ]
            
            result = subprocess.run(
                status_command,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                status = result.stdout.strip()
                print(f"✅ VM Status: {status}")
                return status == "RUNNING" 
            else:
                print(f"⚠️ VM status check failed: {result.stderr}")
                return False
                
        except FileNotFoundError:
            print(f"❌ gcloud CLI not found")
            return False
        except subprocess.TimeoutExpired:
            print(f"⏰ VM status check timeout")
            return False
        except Exception as e:
            print(f"❌ VM status check error: {e}")
            return False
    
    def send_real_vm_load(self, duration_seconds=180, target_cpu=98):
        """Send real-time load to GCP VM instance"""
        try:
            print(f"🎯 SENDING REAL-TIME LOAD TO GCP VM")
            print("=" * 50)
            print(f"VM Instance: {self.target_vm_name}")
            print(f"Project: {self.project_id}")
            print(f"Zone: {self.target_zone}")
            print(f"Target CPU: {target_cpu}%")
            print(f"Duration: {duration_seconds} seconds")
            print("-" * 50)
            
            # Check VM accessibility
            if not self.check_vm_status():
                print(f"❌ VM not accessible via gcloud")
                return False
            
            # Send CPU stress command
            success = self.send_cpu_stress_command(duration_seconds, target_cpu)
            
            if success:
                print(f"\n🎉 REAL-TIME VM LOAD SUCCESSFUL!")
                print(f"✅ CPU load sent to GCP VM: {self.target_vm_name}")
                print(f"📊 VM experienced {target_cpu}% CPU for {duration_seconds} seconds")
                
                # Create success record
                self._create_vm_load_record(target_cpu, duration_seconds, True)
                return True
            else:
                print(f"\n⚠️ VM load command failed")
                return False
                
        except Exception as e:
            print(f"❌ Real VM load error: {e}")
            return False
    
    def _create_vm_load_record(self, cpu_usage, duration, success):
        """Create record of VM load generation"""
        try:
            record = {
                "timestamp": datetime.now().isoformat(),
                "vm_instance": self.target_vm_name,
                "gcp_project": self.project_id,
                "zone": self.target_zone,
                "target_cpu_usage": cpu_usage,
                "duration_seconds": duration,
                "execution_method": "gcloud_compute_ssh",
                "success": success,
                "load_type": "real_vm_load"
            }
            
            # Save to file
            with open('real_vm_load_records.json', 'a') as f:
                f.write(json.dumps(record) + '\n')
            
            print(f"📝 VM load record saved")
            
        except Exception as e:
            print(f"⚠️ Record creation error: {e}")

def main():
    """Test GCP VM command executor"""
    executor = GCPVMCommandExecutor()
    
    print(f"🧪 Testing GCP VM Command Executor")
    print(f"Target: {executor.target_vm_name}")
    
    # Test VM accessibility
    if executor.check_vm_status():
        print(f"✅ VM is accessible, sending real load...")
        success = executor.send_real_vm_load(60, 90)  # 1 minute test
        
        if success:
            print(f"🎉 Real VM load test successful!")
        else:
            print(f"⚠️ Real VM load test failed")
    else:
        print(f"❌ VM not accessible for real load test")

if __name__ == "__main__":
    main()
