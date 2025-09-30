#!/usr/bin/env python3
"""
GCP Metric Pusher - Send local system metrics to GCP Cloud Monitoring
This script sends your local system's CPU usage to GCP so it appears in the dashboard
"""

import time
import psutil
import json
import os
from google.cloud import monitoring_v3
from google.oauth2 import service_account

class GCPMetricPusher:
    def __init__(self, project_id="mimetic-asset-462914-d9"):
        self.project_id = project_id
        self.client = None
        self.setup_client()
        
    def setup_client(self):
        """Setup GCP monitoring client"""
        try:
            # Try to use service account credentials
            if os.path.exists('gcp-credentials.json'):
                credentials = service_account.Credentials.from_service_account_file(
                    'gcp-credentials.json'
                )
                self.client = monitoring_v3.MetricServiceClient(credentials=credentials)
                print("✅ GCP Monitoring client initialized with service account")
            else:
                # Use default credentials
                self.client = monitoring_v3.MetricServiceClient()
                print("✅ GCP Monitoring client initialized with default credentials")
                
        except Exception as e:
            print(f"⚠️ Could not initialize GCP client: {e}")
            self.client = None
    
    def get_system_metrics(self):
        """Get current system metrics"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            return {
                'cpu_utilization': cpu_percent,
                'memory_utilization': memory.percent,
                'disk_utilization': (disk.used / disk.total) * 100
            }
        except Exception as e:
            print(f"⚠️ Error getting system metrics: {e}")
            return {}
    
    def send_custom_metric(self, metric_name, value, resource_type="global"):
        """Send a custom metric to GCP Cloud Monitoring"""
        if not self.client:
            print("⚠️ No GCP client available")
            return False
            
        try:
            project_name = f"projects/{self.project_id}"
            
            # Create time series
            series = monitoring_v3.TimeSeries()
            series.metric.type = f"custom.googleapis.com/{metric_name}"
            
            # Set resource
            series.resource.type = resource_type
            if resource_type == "global":
                series.resource.labels["project_id"] = self.project_id
            
            # Create data point
            point = monitoring_v3.Point()
            point.value.double_value = float(value)
            
            # Set timestamp - fix the timestamp creation
            from google.protobuf import timestamp_pb2
            now = time.time()
            timestamp = timestamp_pb2.Timestamp()
            timestamp.seconds = int(now)
            timestamp.nanos = int((now - int(now)) * 10**9)
            point.interval.end_time.CopyFrom(timestamp)
            
            series.points = [point]
            
            # Send to GCP
            self.client.create_time_series(
                name=project_name,
                time_series=[series]
            )
            
            print(f"📊 Sent metric to GCP: {metric_name} = {value:.1f}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send metric: {e}")
            return False
    
    def push_system_metrics(self):
        """Push current system metrics to GCP"""
        metrics = self.get_system_metrics()
        
        if not metrics:
            return False
            
        success_count = 0
        for metric_name, value in metrics.items():
            if self.send_custom_metric(f"system/{metric_name}", value):
                success_count += 1
        
        return success_count > 0
    
    def continuous_monitoring(self, interval=30, duration=300):
        """Continuously push metrics for specified duration"""
        print(f"🚀 Starting continuous monitoring for {duration} seconds...")
        print(f"📊 Pushing metrics every {interval} seconds")
        print(f"🌐 Project: {self.project_id}")
        print("-" * 60)
        
        start_time = time.time()
        iteration = 0
        
        while time.time() - start_time < duration:
            iteration += 1
            current_time = time.strftime('%H:%M:%S')
            
            print(f"\n📅 Iteration {iteration} at {current_time}")
            
            # Get and display current metrics
            metrics = self.get_system_metrics()
            if metrics:
                for name, value in metrics.items():
                    print(f"   📈 {name}: {value:.1f}%")
                
                # Push to GCP
                if self.push_system_metrics():
                    print("   ✅ Metrics pushed to GCP successfully")
                else:
                    print("   ❌ Failed to push metrics to GCP")
            
            # Wait for next iteration
            time.sleep(interval)
        
        print(f"\n🏁 Monitoring completed after {duration} seconds")

def main():
    """Main function"""
    print("🎯 GCP Metric Pusher - Local System to Cloud Monitoring")
    print("=" * 60)
    
    pusher = GCPMetricPusher()
    
    if not pusher.client:
        print("❌ Could not initialize GCP client. Check credentials.")
        return
    
    # Push metrics continuously for 10 minutes (600 seconds) every 30 seconds
    pusher.continuous_monitoring(interval=30, duration=600)

if __name__ == "__main__":
    main()
