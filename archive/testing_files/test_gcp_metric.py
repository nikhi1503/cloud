#!/usr/bin/env python3
"""
Quick GCP Metric Test - Push one metric to test the connection
"""

from gcp_metric_pusher import GCPMetricPusher
import psutil

def test_gcp_metric():
    print("🧪 Testing GCP metric push...")
    
    pusher = GCPMetricPusher()
    
    if not pusher.client:
        print("❌ No GCP client")
        return False
    
    # Get current CPU
    cpu = psutil.cpu_percent(interval=1)
    print(f"📊 Current CPU: {cpu}%")
    
    # Push to GCP
    success = pusher.send_custom_metric("test_cpu_metric", cpu)
    
    if success:
        print("✅ Successfully pushed metric to GCP!")
        print("🌐 Check: https://console.cloud.google.com/monitoring/metrics-explorer")
        print("🔍 Search for: custom.googleapis.com/test_cpu_metric")
        return True
    else:
        print("❌ Failed to push metric")
        return False

if __name__ == "__main__":
    test_gcp_metric()
