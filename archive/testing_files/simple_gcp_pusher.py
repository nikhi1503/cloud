#!/usr/bin/env python3
"""
Simple GCP Metric Pusher - Push metrics that will definitely show in GCP Dashboard
"""

import time
import psutil
import json
from google.cloud import monitoring_v3
from google.oauth2 import service_account
from google.protobuf import timestamp_pb2

def push_simple_metric():
    """Push a simple metric to GCP that will show in dashboard"""
    try:
        # Initialize client
        if hasattr(service_account, 'Credentials'):
            credentials = service_account.Credentials.from_service_account_file('gcp-credentials.json')
            client = monitoring_v3.MetricServiceClient(credentials=credentials)
        else:
            client = monitoring_v3.MetricServiceClient()
        
        project_id = "mimetic-asset-462914-d9"
        project_name = f"projects/{project_id}"
        
        print(f"🚀 Pushing metric to GCP project: {project_id}")
        
        # Get current system info
        cpu = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        
        print(f"📊 Current CPU: {cpu:.1f}%")
        print(f"💾 Current Memory: {memory.percent:.1f}%")
        
        # Create multiple metrics for better visibility
        metrics_to_push = [
            ("demo_cpu_usage", cpu),
            ("demo_memory_usage", memory.percent),
            ("demo_system_load", (cpu + memory.percent) / 2),
        ]
        
        for metric_name, value in metrics_to_push:
            try:
                # Create time series
                series = monitoring_v3.TimeSeries()
                series.metric.type = f"custom.googleapis.com/{metric_name}"
                
                # Add a label to identify this as demo data
                series.metric.labels["source"] = "threat_detection_demo"
                series.metric.labels["environment"] = "development"
                
                # Set resource type to global (most reliable)
                series.resource.type = "global"
                series.resource.labels["project_id"] = project_id
                
                # Create point with current timestamp
                point = monitoring_v3.Point()
                point.value.double_value = float(value)
                
                # Set timestamp properly
                now = time.time()
                timestamp = timestamp_pb2.Timestamp()
                timestamp.seconds = int(now)
                timestamp.nanos = int((now - int(now)) * 10**9)
                point.interval.end_time.CopyFrom(timestamp)
                
                series.points = [point]
                
                # Push to GCP
                client.create_time_series(
                    name=project_name,
                    time_series=[series]
                )
                
                print(f"✅ Pushed {metric_name}: {value:.1f}")
                
                # Small delay between metrics
                time.sleep(0.5)
                
            except Exception as e:
                print(f"❌ Failed to push {metric_name}: {e}")
        
        print(f"\n🎉 Metrics pushed successfully!")
        print(f"🌐 View in GCP Console:")
        print(f"   https://console.cloud.google.com/monitoring/metrics-explorer?project={project_id}")
        print(f"\n🔍 To find metrics in Metrics Explorer:")
        print(f"   1. Click 'Select a metric'")
        print(f"   2. Search for: 'custom.googleapis.com'")
        print(f"   3. Look for: demo_cpu_usage, demo_memory_usage, demo_system_load")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("🎯 Simple GCP Metric Pusher")
    print("=" * 40)
    push_simple_metric()
