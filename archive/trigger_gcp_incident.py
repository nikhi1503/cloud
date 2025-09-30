#!/usr/bin/env python3
"""
Simple GCP Anomaly Trigger
Creates a custom metric anomaly that will trigger your GCP alert policy
"""

import os
import time
from datetime import datetime, timedelta
from google.cloud import monitoring_v3
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_high_cpu_metric_anomaly():
    """Create a custom high CPU metric that exceeds alert thresholds"""
    print("🔥 CREATING HIGH CPU ANOMALY IN GCP")
    print("=" * 50)
    
    project_id = os.getenv('GCP_PROJECT_ID')
    print(f"Project: {project_id}")
    print(f"Time: {datetime.now()}")
    
    try:
        # Initialize monitoring client
        client = monitoring_v3.MetricServiceClient()
        project_name = f"projects/{project_id}"
        
        # Create time series with high CPU usage
        series = monitoring_v3.TimeSeries()
        
        # Set metric type (simulate compute instance CPU)
        series.metric.type = "compute.googleapis.com/instance/cpu/utilization"
        series.metric.labels["instance_name"] = "anomaly-test-instance"
        
        # Set resource type
        series.resource.type = "gce_instance"
        series.resource.labels["project_id"] = project_id
        series.resource.labels["instance_id"] = "1234567890123456789"
        series.resource.labels["zone"] = "us-central1-a"
        
        # Create time points with HIGH CPU usage (above 80% threshold)
        now = time.time()
        points = []
        
        print("📊 Creating high CPU usage data points...")
        
        # Create 10 minutes of high CPU data
        for i in range(10):
            point = monitoring_v3.Point()
            
            # Set timestamp (going back in time)
            point.interval.end_time.seconds = int(now - (i * 60))
            point.interval.start_time.seconds = int(now - (i * 60) - 60)
            
            # Set HIGH CPU value (85-95% to trigger alert)
            cpu_value = 0.85 + (i * 0.01)  # 0.85 to 0.94
            point.value.double_value = cpu_value
            
            points.append(point)
            print(f"   📈 Point {i+1}: {cpu_value:.2%} CPU usage")
        
        series.points = points
        
        # Send to Google Cloud Monitoring
        print("\n🚀 Sending anomaly data to GCP Monitoring...")
        
        request = monitoring_v3.CreateTimeSeriesRequest(
            name=project_name,
            time_series=[series]
        )
        
        client.create_time_series(request=request)
        
        print("✅ HIGH CPU ANOMALY CREATED!")
        print("=" * 50)
        print("📊 Anomaly Details:")
        print(f"   • CPU Usage: 85-94% (above 80% threshold)")
        print(f"   • Duration: 10 minutes")
        print(f"   • Instance: anomaly-test-instance")
        print(f"   • Zone: us-central1-a")
        print()
        print("🎯 THIS SHOULD TRIGGER YOUR ALERT!")
        print("=" * 50)
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating anomaly: {e}")
        print("\nTrying alternative approach...")
        return False

def create_custom_threat_metric():
    """Create a custom threat detection metric"""
    print("🚨 CREATING CUSTOM THREAT DETECTION METRIC")
    print("=" * 50)
    
    project_id = os.getenv('GCP_PROJECT_ID')
    
    try:
        client = monitoring_v3.MetricServiceClient()
        project_name = f"projects/{project_id}"
        
        # Create custom metric for threat detection
        series = monitoring_v3.TimeSeries()
        
        # Custom metric type
        series.metric.type = "custom.googleapis.com/threat_detection/anomaly_intensity"
        series.metric.labels["threat_type"] = "ddos_attack"
        series.metric.labels["severity"] = "high"
        
        # Global resource
        series.resource.type = "global"
        
        # Create high-intensity anomaly points
        now = time.time()
        points = []
        
        print("📊 Creating high-intensity threat data...")
        
        # Create 5 minutes of high-intensity threat data
        for i in range(5):
            point = monitoring_v3.Point()
            
            # Set timestamp
            point.interval.end_time.seconds = int(now - (i * 60))
            
            # Set HIGH threat intensity (above normal thresholds)
            threat_intensity = 0.90 + (i * 0.02)  # 0.90 to 0.98
            point.value.double_value = threat_intensity
            
            points.append(point)
            print(f"   🚨 Point {i+1}: {threat_intensity:.2%} threat intensity")
        
        series.points = points
        
        # Send to monitoring
        request = monitoring_v3.CreateTimeSeriesRequest(
            name=project_name,
            time_series=[series]
        )
        
        client.create_time_series(request=request)
        
        print("✅ CUSTOM THREAT METRIC CREATED!")
        print("=" * 50)
        print("📊 Threat Details:")
        print(f"   • Threat Type: DDoS Attack")
        print(f"   • Intensity: 90-98% (critical level)")
        print(f"   • Duration: 5 minutes")
        print(f"   • Severity: High")
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating custom metric: {e}")
        return False

def monitor_for_incidents():
    """Monitor for triggered incidents"""
    print("👁️ MONITORING FOR TRIGGERED INCIDENTS")
    print("=" * 50)
    
    project_id = os.getenv('GCP_PROJECT_ID')
    
    try:
        incident_client = monitoring_v3.IncidentServiceClient()
        project_name = f"projects/{project_id}"
        
        print("🔍 Checking for incidents (this may take a few minutes)...")
        
        # Check for incidents multiple times
        for check in range(5):
            print(f"\n📊 Check {check + 1}/5:")
            
            try:
                incidents = list(incident_client.list_incidents(parent=project_name))
                
                if incidents:
                    print(f"🚨 INCIDENT FOUND! {len(incidents)} incidents detected:")
                    
                    for i, incident in enumerate(incidents):
                        print(f"\n   📋 Incident {i+1}:")
                        print(f"      ID: {incident.incident_id}")
                        print(f"      State: {incident.state}")
                        print(f"      Started: {incident.start_time}")
                        print(f"      Policy: {incident.policy_name}")
                        print(f"      Summary: {incident.summary}")
                    
                    print("\n✅ SUCCESS! Check your GCP console now!")
                    return True
                else:
                    print("   ⏳ No incidents detected yet...")
                    
            except Exception as e:
                print(f"   ❌ Error checking incidents: {e}")
            
            if check < 4:  # Don't wait after last check
                print("   ⏰ Waiting 2 minutes before next check...")
                time.sleep(120)  # Wait 2 minutes
        
        print("\n⚠️ No incidents detected after 10 minutes")
        print("   This might be due to:")
        print("   • Alert policy thresholds not met")
        print("   • Monitoring delay (can take 5-15 minutes)")
        print("   • API permissions")
        
        return False
        
    except Exception as e:
        print(f"❌ Error monitoring incidents: {e}")
        return False

def main():
    """Main function"""
    print("🚨 GCP INCIDENT GENERATOR")
    print("=" * 60)
    print("This will create metrics that should trigger your GCP alert policy!")
    print("=" * 60)
    
    success = False
    
    # Try creating high CPU anomaly first
    if create_high_cpu_metric_anomaly():
        success = True
    
    # Also create custom threat metric
    if create_custom_threat_metric():
        success = True
    
    if success:
        print("\n⏰ WAITING FOR ALERT PROCESSING...")
        print("GCP monitoring may take 5-15 minutes to process alerts")
        print("=" * 60)
        
        # Monitor for incidents
        incident_found = monitor_for_incidents()
        
        if incident_found:
            print("\n🎉 SUCCESS! INCIDENT CREATED!")
            print("=" * 60)
            print("🔍 Check your GCP console:")
            print("   https://console.cloud.google.com/monitoring/alerting")
            print("\n📧 Also check your email for notifications!")
        else:
            print("\n🤔 NO INCIDENTS DETECTED YET")
            print("=" * 60)
            print("But metrics were created! Check:")
            print("1. 🌐 GCP Console → Monitoring → Metrics Explorer")
            print("2. 📊 Look for custom.googleapis.com/threat_detection")
            print("3. 🖥️ Look for compute CPU utilization spikes")
            print("4. ⏰ Wait 15-20 minutes for alert processing")
    
    else:
        print("\n❌ FAILED TO CREATE ANOMALY METRICS")
        print("Check your GCP credentials and permissions")

if __name__ == "__main__":
    main()
