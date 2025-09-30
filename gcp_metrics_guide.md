# 🌩️ GCP Metrics Explorer Guide for Threat Detection

## 📊 Essential Metrics for Your Final Year Project

### **🚨 Security & Threat Detection Metrics:**

#### **1. VM Instance Metrics (Most Important)**
```
Metric Type: compute.googleapis.com/instance/cpu/utilization
- Purpose: Monitor CPU spikes (potential attacks)
- Threshold: >80% for alerts
- Use Case: Detect resource exhaustion attacks

Metric Type: compute.googleapis.com/instance/disk/read_bytes_count
- Purpose: Monitor unusual disk activity
- Threshold: Baseline + 3 standard deviations
- Use Case: Detect data exfiltration

Metric Type: compute.googleapis.com/instance/network/received_bytes_count
- Purpose: Monitor network traffic
- Threshold: Unusual spikes
- Use Case: Detect DDoS or data injection
```

#### **2. Authentication & Access Metrics**
```
Metric Type: logging.googleapis.com/user/authentication_events
- Purpose: Monitor failed login attempts
- Threshold: >10 failures per minute
- Use Case: Detect brute force attacks

Metric Type: iam.googleapis.com/policy/bindings
- Purpose: Monitor permission changes
- Threshold: Any unexpected changes
- Use Case: Detect privilege escalation
```

#### **3. API Security Metrics**
```
Metric Type: serviceruntime.googleapis.com/api/request_count
- Purpose: Monitor API call patterns
- Threshold: Unusual request volumes
- Use Case: Detect API abuse

Metric Type: serviceruntime.googleapis.com/api/request_latencies
- Purpose: Monitor response times
- Threshold: Significant delays
- Use Case: Detect performance attacks
```

## 🎯 Step-by-Step Query Creation

### **Method 1: Using the GUI (What you're seeing)**

1. **Select Metric**:
   - Click "Select a metric"
   - Choose category (e.g., "VM Instance")
   - Pick specific metric (e.g., "CPU utilization")

2. **Apply Filters**:
   - Filter by instance name
   - Filter by zone/region
   - Filter by labels

3. **Set Aggregation**:
   - Choose time period (1 minute, 5 minutes, etc.)
   - Select aggregation method (mean, max, sum)

4. **Configure Display**:
   - Line chart, stacked area, etc.
   - Set time range (1 hour, 24 hours, 7 days)

### **Method 2: Using MQL (Monitoring Query Language)**

Click on "PromQL" button and switch to MQL for advanced queries:

```mql
# CPU Utilization Alert Query
fetch gce_instance
| metric 'compute.googleapis.com/instance/cpu/utilization'
| filter (resource.instance_id == 'your-instance-id')
| group_by 1m, [mean(value.utilization)]
| condition gt(value.utilization, 0.8)

# Network Traffic Anomaly Detection
fetch gce_instance
| metric 'compute.googleapis.com/instance/network/received_bytes_count'
| group_by 1m, [rate(value.received_bytes)]
| condition gt(rate, 1000000)  # Alert if >1MB/s

# Disk Activity Monitoring
fetch gce_instance
| metric 'compute.googleapis.com/instance/disk/read_bytes_count'
| group_by 5m, [rate(value.read_bytes)]
| condition gt(rate, 50000000)  # Alert if >50MB/5min
```

### **Method 3: Programmatic Creation (Like Your Project)**

Your `gcp_incident_monitor.py` creates queries programmatically:

```python
# This is what your project does automatically!
def create_cpu_query():
    interval = monitoring_v3.TimeInterval(
        {
            "end_time": {"seconds": int(time.time())},
            "start_time": {"seconds": int(time.time() - 3600)},
        }
    )
    
    results = client.list_time_series(
        request={
            "name": project_name,
            "filter": 'metric.type="compute.googleapis.com/instance/cpu/utilization"',
            "interval": interval,
            "view": monitoring_v3.ListTimeSeriesRequest.TimeSeriesView.FULL,
        }
    )
    
    return results
```

## 🚨 Pre-Built Queries for Threat Detection

### **Quick Setup - Copy these into Metrics Explorer:**

#### **1. High CPU Alert (Potential Attack)**
```
Resource Type: VM Instance
Metric: compute.googleapis.com/instance/cpu/utilization
Filter: All instances
Aggregation: Mean over 1 minute
Threshold: > 80%
```

#### **2. Unusual Network Traffic**
```
Resource Type: VM Instance  
Metric: compute.googleapis.com/instance/network/received_bytes_count
Filter: All instances
Aggregation: Rate over 5 minutes
Threshold: > 1MB/s sustained
```

#### **3. Disk Activity Spike**
```
Resource Type: VM Instance
Metric: compute.googleapis.com/instance/disk/read_bytes_count
Filter: All instances
Aggregation: Rate over 1 minute
Threshold: > 10MB/min
```

## 🎓 For Your Final Year Project Demo

### **Demo Flow:**
1. **Show Manual Query**: Create a query in Metrics Explorer
2. **Show Automated System**: Run your `gcp_incident_monitor.py`
3. **Compare Results**: Prove they show the same data
4. **Highlight Advantage**: Your system does this automatically!

### **Key Points to Mention:**
- ✅ **Real-time Monitoring**: Your system queries these metrics continuously
- ✅ **Machine Learning**: Adds anomaly detection to the raw metrics
- ✅ **Automation**: No manual intervention required
- ✅ **Scalability**: Monitors multiple instances simultaneously

## 🔧 Advanced Configuration

### **Alert Policy Integration:**
Your metrics can trigger alert policies that your system monitors:

```python
# Your system reads these policies automatically
alert_policies = list(alert_client.list_alert_policies(name=project_name))
for policy in alert_policies:
    print(f"Policy: {policy.display_name}")
    # Your threat detection system processes these
```

### **Custom Dashboards:**
Create custom dashboards combining multiple metrics for comprehensive monitoring.

---

**🎯 Remember**: The Metrics Explorer is the manual way to do what your automated threat detection system does programmatically with machine learning enhancement!
