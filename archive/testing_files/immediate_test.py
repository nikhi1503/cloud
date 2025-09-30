#!/usr/bin/env python3
"""
Immediate GCP Metric Test - Push one metric right now
"""

import time
from google.cloud import monitoring_v3
from google.oauth2 import service_account
from google.protobuf import timestamp_pb2

# Initialize
credentials = service_account.Credentials.from_service_account_file('gcp-credentials.json')
client = monitoring_v3.MetricServiceClient(credentials=credentials)
project_name = "projects/mimetic-asset-462914-d9"

# Create metric
series = monitoring_v3.TimeSeries()
series.metric.type = "custom.googleapis.com/immediate_test_metric"
series.metric.labels["test"] = "now"
series.resource.type = "global"
series.resource.labels["project_id"] = "mimetic-asset-462914-d9"

# Add data point
point = monitoring_v3.Point()
point.value.double_value = 42.0  # Test value

# Timestamp
now = time.time()
timestamp = timestamp_pb2.Timestamp()
timestamp.seconds = int(now)
timestamp.nanos = int((now - int(now)) * 10**9)
point.interval.end_time.CopyFrom(timestamp)
series.points = [point]

# Push to GCP
try:
    client.create_time_series(name=project_name, time_series=[series])
    print("✅ SUCCESS: Metric pushed to GCP!")
    print("🔍 In Metrics Explorer, search for: custom.googleapis.com/immediate_test_metric")
except Exception as e:
    print(f"❌ Error: {e}")
