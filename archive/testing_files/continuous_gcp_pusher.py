#!/usr/bin/env python3
"""
Continuous GCP Metric Pusher with Status File
"""

import time
import psutil
import json
import traceback
from datetime import datetime

def log_status(message):
    """Log status to both console and file"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_message = f"[{timestamp}] {message}"
    print(log_message)
    
    # Also write to status file
    with open("gcp_metric_status.txt", "a") as f:
        f.write(log_message + "\n")

def push_metrics_continuously():
    """Push metrics every 30 seconds for 5 minutes"""
    
    log_status("🚀 Starting Continuous GCP Metric Pusher")
    log_status("Duration: 5 minutes, Interval: 30 seconds")
    
    try:
        from google.cloud import monitoring_v3
        from google.oauth2 import service_account
        from google.protobuf import timestamp_pb2
        
        # Initialize client
        credentials = service_account.Credentials.from_service_account_file('gcp-credentials.json')
        client = monitoring_v3.MetricServiceClient(credentials=credentials)
        project_id = "mimetic-asset-462914-d9"
        project_name = f"projects/{project_id}"
        
        log_status(f"✅ Connected to GCP project: {project_id}")
        
        # Push metrics for 5 minutes
        end_time = time.time() + 300  # 5 minutes
        iteration = 0
        
        while time.time() < end_time:
            iteration += 1
            log_status(f"📊 Pushing metrics - Iteration {iteration}")
            
            try:
                # Get system metrics
                cpu = psutil.cpu_percent(interval=1)
                memory = psutil.virtual_memory()
                
                # Metrics to push
                metrics = [
                    ("continuous_cpu", cpu),
                    ("continuous_memory", memory.percent),
                    ("continuous_timestamp", time.time() % 1000)  # Unique value each time
                ]
                
                for metric_name, value in metrics:
                    # Create time series
                    series = monitoring_v3.TimeSeries()
                    series.metric.type = f"custom.googleapis.com/{metric_name}"
                    series.metric.labels["demo"] = "threat_detection"
                    
                    # Global resource
                    series.resource.type = "global" 
                    series.resource.labels["project_id"] = project_id
                    
                    # Data point
                    point = monitoring_v3.Point()
                    point.value.double_value = float(value)
                    
                    # Timestamp
                    now = time.time()
                    timestamp = timestamp_pb2.Timestamp()
                    timestamp.seconds = int(now)
                    timestamp.nanos = int((now - int(now)) * 10**9)
                    point.interval.end_time.CopyFrom(timestamp)
                    
                    series.points = [point]
                    
                    # Push to GCP
                    client.create_time_series(name=project_name, time_series=[series])
                
                log_status(f"✅ Successfully pushed 3 metrics (CPU: {cpu:.1f}%, Memory: {memory.percent:.1f}%)")
                
                # Wait 30 seconds
                log_status("⏳ Waiting 30 seconds...")
                time.sleep(30)
                
            except Exception as e:
                log_status(f"❌ Error in iteration {iteration}: {str(e)}")
                time.sleep(10)  # Wait shorter on error
        
        log_status("🏁 Completed 5-minute metric pushing session")
        log_status("🌐 Check GCP Metrics Explorer for: custom.googleapis.com/continuous_*")
        
    except Exception as e:
        log_status(f"❌ Fatal error: {str(e)}")
        log_status(f"📝 Traceback: {traceback.format_exc()}")

if __name__ == "__main__":
    # Clear previous status
    with open("gcp_metric_status.txt", "w") as f:
        f.write("")
    
    push_metrics_continuously()
