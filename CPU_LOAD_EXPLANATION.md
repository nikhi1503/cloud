# 🔥 CPU LOAD GENERATION - HOW IT WORKS

## 📋 **Understanding CPU Load Generation in final_presentation_complete.py**

### 🎯 **When You Run the File:**
When you execute `python3 final_presentation_complete.py`, it will:

1. **Target the CURRENT VM Instance** where the script is running
2. **Generate Maximum CPU Load** (Target: 98% CPU usage)
3. **Trigger GCP Alerts** when CPU exceeds 80% threshold
4. **Monitor Real-time** and display CPU usage

### 🖥️ **Which VM Instance Will Be Affected:**

The script affects **THE VM INSTANCE WHERE YOU RUN THE SCRIPT**:

```python
# The CPU stress affects the local system (current VM)
def simulate_high_cpu_load(self):
    # This runs on the CURRENT VM instance
    cpu_count = multiprocessing.cpu_count()  # Current VM's CPU cores
    total_threads = cpu_count * 3  # 3x threads per core
    
    # Each thread generates maximum CPU load
    for i in range(total_threads):
        thread = threading.Thread(target=maximum_cpu_stress, daemon=True)
        thread.start()  # Runs on CURRENT VM
```

### 🔍 **Identification Process:**

1. **Current VM**: The script runs on whatever VM instance you execute it from
2. **GCP Project**: `mimetic-asset-462914-d9` (as configured in your code)
3. **Instance Name**: Will be detected automatically based on metadata
4. **Zone**: Detected from the current VM's zone

### ⚡ **CPU Load Generation Process:**

```python
# Target Configuration (from your code)
target_cpu_load = 98%        # Maximum CPU target
cpu_duration = 180 seconds   # 3 minutes duration  
cpu_threshold = 80%          # Alert trigger threshold
stress_intensity = 3         # 3x CPU cores in threads
```

### 📊 **Expected Behavior:**

| Time | CPU Usage | Action |
|------|-----------|--------|
| 0-5s | 0-20% | Warmup phase |
| 5-10s | 20-80% | Ramping up |
| 10s+ | 80-98% | **GCP ALERT TRIGGERED** |
| 3min | Back to normal | Load test complete |

### 🚨 **GCP Alert Trigger:**

When CPU > 80%, your script will:
- ✅ Send GCP Custom Metric
- ✅ Trigger Alert Policy: "High CPU Utilization Alert - Real Instance"  
- ✅ Log Security Incident
- ✅ Generate Email Notifications
- ✅ Save Alert Records

### 🎯 **To Identify Your Target VM:**

Run this command to see which VM will be affected:

```bash
# Check current VM instance info
curl -H "Metadata-Flavor: Google" http://metadata.google.internal/computeMetadata/v1/instance/name
curl -H "Metadata-Flavor: Google" http://metadata.google.internal/computeMetadata/v1/instance/zone
```

### 📋 **Your Configured VM Instances:**

Based on your code, these are the VMs in your project:
- `alert-monitor-test` (us-central1-a) - Likely your main instance
- `monitor-test-1752933147` (us-central1-a) - Test instance  
- `threat-detect-1752933450` (us-central1-a) - Detection instance

### ⚠️ **IMPORTANT SAFETY NOTES:**

1. **Current VM Only**: The load affects ONLY the VM where you run the script
2. **3 Minute Duration**: Stress test runs for exactly 3 minutes
3. **Automatic Cleanup**: CPU returns to normal after test
4. **GCP Monitoring**: All CPU spikes are logged to GCP
5. **Alert Policies**: Will trigger actual GCP alerts

### 🚀 **To Run Maximum CPU Load Test:**

```bash
# This will push the CURRENT VM to 98% CPU
python3 final_presentation_complete.py

# Monitor the process:
# - Watch CPU climb to 98%
# - See GCP alerts trigger at 80%  
# - Observe 3-minute duration
# - Verify automatic cleanup
```

### 📈 **Monitoring During Test:**

The script provides real-time monitoring:
```
⏱️ Time: 00:30 | CPU: 95.2% | Max: 95.2% | Remaining: 02:30
🚨 TRIGGERING GCP CPU ALERT!
📊 Current CPU Usage: 95.2%
⏱️ Duration: 30 seconds  
🎯 Threshold: 80%
```

### 🎯 **Result:**
**Your CURRENT VM instance will experience 98% CPU usage for 3 minutes, triggering all GCP monitoring and alert systems as designed for your threat detection demonstration.**
