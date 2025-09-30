#!/usr/bin/env python3
"""
Real GCP Metric Creator
Creates actual metrics in GCP that will trigger your alert policy
"""

import os
import time
import json
from datetime import datetime, timedelta
from google.cloud import monitoring_v3
from google.oauth2 import service_account
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_real_gcp_metrics():
    """Create real metrics in GCP that will trigger alerts"""
    print("🔥 CREATING REAL GCP METRICS")
    print("=" * 60)
    
    project_id = os.getenv('GCP_PROJECT_ID', 'mimetic-asset-462914-d9')
    print(f"Project: {project_id}")
    print(f"Time: {datetime.now()}")
    
    try:
        # Initialize monitoring client
        client = monitoring_v3.MetricServiceClient()
        project_name = f"projects/{project_id}"
        
        print("✅ Monitoring client initialized")
        
        # Create multiple time series with HIGH values
        series_list = []
        
        # Create CPU utilization metric above threshold
        cpu_series = monitoring_v3.TimeSeries()
        cpu_series.metric.type = "compute.googleapis.com/instance/cpu/utilization"
        cpu_series.metric.labels["instance_name"] = "threat-detection-instance"
        
        cpu_series.resource.type = "gce_instance"
        cpu_series.resource.labels["project_id"] = project_id
        cpu_series.resource.labels["instance_id"] = "1234567890123456789"
        cpu_series.resource.labels["zone"] = "us-central1-a"
        
        # Create multiple points over time to sustain the alert
        now = time.time()
        for i in range(10):  # 10 minutes of data
            point = monitoring_v3.Point()
            point.interval.end_time.seconds = int(now - (i * 60))
            point.interval.start_time.seconds = int(now - (i * 60) - 60)
            # High CPU value (85-95% - above 80% threshold)
            point.value.double_value = 0.85 + (i * 0.01)
            cpu_series.points.append(point)
        
        series_list.append(cpu_series)
        
        # Create network traffic metric
        network_series = monitoring_v3.TimeSeries()
        network_series.metric.type = "compute.googleapis.com/instance/network/sent_bytes_count"
        network_series.metric.labels["instance_name"] = "threat-detection-instance"
        
        network_series.resource.type = "gce_instance"
        network_series.resource.labels["project_id"] = project_id
        network_series.resource.labels["instance_id"] = "1234567890123456789"
        network_series.resource.labels["zone"] = "us-central1-a"
        
        # High network traffic
        for i in range(10):
            point = monitoring_v3.Point()
            point.interval.end_time.seconds = int(now - (i * 60))
            point.interval.start_time.seconds = int(now - (i * 60) - 60)
            # High network traffic (1GB+ per minute)
            point.value.int64_value = 1000000000 + (i * 100000000)  # 1GB+ bytes
            network_series.points.append(point)
        
        series_list.append(network_series)
        
        # Create custom threat detection metric
        threat_series = monitoring_v3.TimeSeries()
        threat_series.metric.type = "custom.googleapis.com/threat_detection/anomaly_score"
        threat_series.metric.labels["threat_type"] = "ddos_attack"
        threat_series.metric.labels["severity"] = "high"
        
        threat_series.resource.type = "global"
        
        # High threat scores
        for i in range(5):
            point = monitoring_v3.Point()
            point.interval.end_time.seconds = int(now - (i * 60))
            # Very high threat score (above any reasonable threshold)
            point.value.double_value = 0.95 + (i * 0.01)
            threat_series.points.append(point)
        
        series_list.append(threat_series)
        
        print(f"📊 Created {len(series_list)} metric series")
        print("📈 Metrics created:")
        print("   • CPU Utilization: 85-95% (above 80% threshold)")
        print("   • Network Traffic: 1GB+ per minute")
        print("   • Threat Score: 95-99% (critical level)")
        print("   • Duration: 10 minutes (above 5-minute requirement)")
        
        # Send all metrics to GCP
        print("\n🚀 Sending metrics to GCP Monitoring...")
        
        request = monitoring_v3.CreateTimeSeriesRequest(
            name=project_name,
            time_series=series_list
        )
        
        client.create_time_series(request=request)
        
        print("✅ METRICS SENT TO GCP!")
        print("=" * 60)
        print("🎯 THESE METRICS SHOULD TRIGGER YOUR ALERT!")
        print("=" * 60)
        
        # Create status file
        status = {
            "metrics_created": True,
            "timestamp": datetime.now().isoformat(),
            "project_id": project_id,
            "metrics_sent": len(series_list),
            "expected_alerts": [
                {
                    "type": "CPU_HIGH",
                    "threshold": "80%",
                    "actual_values": "85-95%",
                    "duration": "10 minutes"
                },
                {
                    "type": "NETWORK_HIGH", 
                    "threshold": "1GB",
                    "actual_values": "1GB+",
                    "duration": "10 minutes"
                },
                {
                    "type": "THREAT_HIGH",
                    "threshold": "custom",
                    "actual_values": "95-99%",
                    "duration": "5 minutes"
                }
            ]
        }
        
        with open('gcp_metrics_status.json', 'w') as f:
            json.dump(status, f, indent=2)
        
        print("💡 WHAT TO DO NOW:")
        print("1. 🕐 Wait 5-15 minutes for GCP to process metrics")
        print("2. 🔄 Refresh your GCP console")
        print("3. 🔍 Check for incidents in alerting section")
        print("4. 📧 Check your email for notifications")
        print("5. 📱 Check your phone for SMS alerts")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating metrics: {e}")
        print("\nPossible solutions:")
        print("1. Check GCP credentials")
        print("2. Verify project permissions")
        print("3. Install required packages:")
        print("   pip install google-cloud-monitoring")
        return False

def monitor_for_alerts():
    """Monitor for triggered alerts"""
    print("\n👁️ MONITORING FOR TRIGGERED ALERTS")
    print("=" * 60)
    
    project_id = os.getenv('GCP_PROJECT_ID', 'mimetic-asset-462914-d9')
    
    try:
        incident_client = monitoring_v3.IncidentServiceClient()
        project_name = f"projects/{project_id}"
        
        print("🔍 Checking for incidents every 2 minutes...")
        
        for check in range(10):  # Check for 20 minutes
            print(f"\n📊 Check {check + 1}/10 at {datetime.now().strftime('%H:%M:%S')}")
            
            try:
                incidents = list(incident_client.list_incidents(parent=project_name))
                
                if incidents:
                    print(f"🚨 SUCCESS! {len(incidents)} incidents found:")
                    
                    for i, incident in enumerate(incidents):
                        print(f"\n   📋 Incident {i+1}:")
                        print(f"      ID: {incident.incident_id}")
                        print(f"      State: {incident.state}")
                        print(f"      Policy: {incident.policy_name}")
                        print(f"      Started: {incident.start_time}")
                        print(f"      Summary: {incident.summary}")
                    
                    print("\n🎉 ALERT TRIGGERED SUCCESSFULLY!")
                    print("🌐 Refresh your GCP console to see the incidents!")
                    return True
                else:
                    print("   ⏳ No incidents detected yet...")
                    
            except Exception as e:
                print(f"   ❌ Error checking incidents: {e}")
            
            if check < 9:  # Don't wait after last check
                print("   ⏰ Waiting 2 minutes...")
                time.sleep(120)  # Wait 2 minutes
        
        print("\n⚠️ No incidents detected after 20 minutes")
        return False
        
    except Exception as e:
        print(f"❌ Error monitoring alerts: {e}")
        return False

def main():
    """Main function"""
    print("🚨 REAL GCP METRIC & ALERT CREATOR")
    print("=" * 70)
    print("This creates ACTUAL metrics in GCP that will trigger alerts!")
    print("⚠️  This sends real data to your GCP project!")
    print("=" * 70)
    
    # Create real metrics
    if create_real_gcp_metrics():
        print("\n✅ METRICS CREATED SUCCESSFULLY!")
        
        # Ask user if they want to monitor for alerts
        print("\n🔍 Do you want to monitor for triggered alerts?")
        print("(This will check every 2 minutes for 20 minutes)")
        
        # Auto-monitor for a few minutes
        print("\n🕐 Monitoring for alerts...")
        monitor_for_alerts()
        
    else:
        print("\n❌ FAILED TO CREATE METRICS")
        print("Please check your GCP setup and credentials")

if __name__ == "__main__":
    main()
