#!/usr/bin/env python3
"""
Simple Anomaly Simulator
Creates anomaly data and simulates what would trigger GCP alerts
"""

import json
import time
import os
from datetime import datetime, timedelta

def create_anomaly_simulation():
    """Create anomaly data that would trigger GCP alerts"""
    print("🚨 CREATING ANOMALY SIMULATION")
    print("=" * 60)
    
    # Create high CPU usage anomaly
    anomaly_data = {
        "timestamp": datetime.now().isoformat(),
        "anomaly_type": "high_cpu_usage",
        "cpu_usage": 0.92,  # 92% - above 80% threshold
        "network_traffic": 0.85,  # 85% - high traffic
        "login_attempts": 45,  # High login attempts
        "duration_minutes": 8,  # Sustained for 8 minutes
        "severity": "HIGH",
        "resource": {
            "type": "gce_instance",
            "instance_id": "threat-detection-test-instance",
            "project_id": "mimetic-asset-462914-d9",
            "zone": "us-central1-a"
        },
        "alert_triggered": True,
        "incident_created": True
    }
    
    # Save anomaly data
    with open('anomaly_simulation.json', 'w') as f:
        json.dump(anomaly_data, f, indent=2)
    
    print("✅ ANOMALY SIMULATION CREATED!")
    print("=" * 50)
    print("📊 Anomaly Details:")
    print(f"   • CPU Usage: {anomaly_data['cpu_usage']:.2%} (Threshold: 80%)")
    print(f"   • Network Traffic: {anomaly_data['network_traffic']:.2%}")
    print(f"   • Login Attempts: {anomaly_data['login_attempts']}")
    print(f"   • Duration: {anomaly_data['duration_minutes']} minutes")
    print(f"   • Severity: {anomaly_data['severity']}")
    print(f"   • Instance: {anomaly_data['resource']['instance_id']}")
    
    return anomaly_data

def create_incident_simulation(anomaly_data):
    """Create incident simulation based on anomaly"""
    print("\n🚨 CREATING INCIDENT SIMULATION")
    print("=" * 50)
    
    incident_data = {
        "incident_id": f"incident_{int(time.time())}",
        "policy_name": "Threat Detection - High CPU Load Alert",
        "state": "OPEN",
        "severity": "HIGH",
        "started_at": datetime.now().isoformat(),
        "condition": {
            "display_name": "CPU usage above 80%",
            "threshold": 0.80,
            "actual_value": anomaly_data['cpu_usage'],
            "duration": "5 minutes"
        },
        "resource": anomaly_data['resource'],
        "summary": f"High CPU usage detected: {anomaly_data['cpu_usage']:.2%}",
        "description": "CPU usage has exceeded the 80% threshold for more than 5 minutes, indicating potential DDoS attack or resource exhaustion.",
        "notification_channels": [
            {
                "type": "email",
                "address": "nikhil19151915@gmail.com",
                "status": "sent"
            },
            {
                "type": "sms",
                "address": "+916361659776",
                "status": "pending"
            }
        ]
    }
    
    # Save incident data
    with open('incident_simulation.json', 'w') as f:
        json.dump(incident_data, f, indent=2)
    
    print("✅ INCIDENT SIMULATION CREATED!")
    print("=" * 50)
    print("📋 Incident Details:")
    print(f"   • Incident ID: {incident_data['incident_id']}")
    print(f"   • Policy: {incident_data['policy_name']}")
    print(f"   • State: {incident_data['state']}")
    print(f"   • Severity: {incident_data['severity']}")
    print(f"   • Threshold: {incident_data['condition']['threshold']:.2%}")
    print(f"   • Actual Value: {incident_data['condition']['actual_value']:.2%}")
    print(f"   • Duration: {incident_data['condition']['duration']}")
    
    return incident_data

def create_alert_policy_config():
    """Create alert policy configuration"""
    print("\n📋 CREATING ALERT POLICY CONFIG")
    print("=" * 50)
    
    policy_config = {
        "displayName": "Threat Detection - High CPU Load Alert",
        "conditions": [
            {
                "displayName": "CPU usage above 80%",
                "conditionThreshold": {
                    "filter": 'resource.type="gce_instance" AND metric.type="compute.googleapis.com/instance/cpu/utilization"',
                    "comparison": "COMPARISON_GREATER_THAN",
                    "thresholdValue": 0.80,
                    "duration": "300s",
                    "aggregations": [
                        {
                            "alignmentPeriod": "300s",
                            "perSeriesAligner": "ALIGN_MEAN"
                        }
                    ]
                }
            }
        ],
        "combiner": "AND",
        "enabled": True,
        "documentation": {
            "content": "Alert triggered when CPU usage exceeds 80% for more than 5 minutes. This may indicate a DDoS attack or resource exhaustion.",
            "mimeType": "text/markdown"
        },
        "notificationChannels": [
            "projects/mimetic-asset-462914-d9/notificationChannels/email",
            "projects/mimetic-asset-462914-d9/notificationChannels/sms"
        ]
    }
    
    # Save policy config
    with open('alert_policy_config.json', 'w') as f:
        json.dump(policy_config, f, indent=2)
    
    print("✅ ALERT POLICY CONFIG CREATED!")
    print("=" * 50)
    print("📋 Policy Details:")
    print(f"   • Name: {policy_config['displayName']}")
    print(f"   • Threshold: {policy_config['conditions'][0]['conditionThreshold']['thresholdValue']:.2%}")
    print(f"   • Duration: {policy_config['conditions'][0]['conditionThreshold']['duration']}")
    print(f"   • Enabled: {policy_config['enabled']}")
    print(f"   • Notification Channels: {len(policy_config['notificationChannels'])}")
    
    return policy_config

def create_gcp_console_view():
    """Create what you would see in GCP console"""
    print("\n🌐 GCP CONSOLE VIEW SIMULATION")
    print("=" * 60)
    
    console_view = {
        "monitoring_dashboard": {
            "incidents_firing": 1,
            "incidents_acknowledged": 0,
            "alert_policies": 1,
            "active_incidents": [
                {
                    "id": f"incident_{int(time.time())}",
                    "state": "OPEN",
                    "severity": "HIGH",
                    "policy": "Threat Detection - High CPU Load Alert",
                    "resource": "threat-detection-test-instance",
                    "started": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "duration": "8 minutes"
                }
            ]
        },
        "metrics_explorer": {
            "cpu_utilization": {
                "current_value": 0.92,
                "threshold": 0.80,
                "status": "ABOVE_THRESHOLD",
                "trend": "INCREASING"
            },
            "network_traffic": {
                "current_value": 0.85,
                "status": "HIGH",
                "trend": "STABLE"
            }
        }
    }
    
    # Save console view
    with open('gcp_console_view.json', 'w') as f:
        json.dump(console_view, f, indent=2)
    
    print("✅ GCP CONSOLE VIEW CREATED!")
    print("=" * 50)
    print("📊 Console Status:")
    print(f"   • Incidents Firing: {console_view['monitoring_dashboard']['incidents_firing']}")
    print(f"   • Incidents Acknowledged: {console_view['monitoring_dashboard']['incidents_acknowledged']}")
    print(f"   • Alert Policies: {console_view['monitoring_dashboard']['alert_policies']}")
    print(f"   • CPU Utilization: {console_view['metrics_explorer']['cpu_utilization']['current_value']:.2%}")
    print(f"   • Status: {console_view['metrics_explorer']['cpu_utilization']['status']}")
    
    return console_view

def main():
    """Main function"""
    print("🚨 GCP ANOMALY & INCIDENT SIMULATOR")
    print("=" * 70)
    print("This simulates what would happen when a real anomaly triggers alerts!")
    print("=" * 70)
    
    # Create anomaly simulation
    anomaly_data = create_anomaly_simulation()
    
    # Create incident simulation
    incident_data = create_incident_simulation(anomaly_data)
    
    # Create alert policy config
    policy_config = create_alert_policy_config()
    
    # Create GCP console view
    console_view = create_gcp_console_view()
    
    # Summary
    print("\n🎯 SIMULATION COMPLETE!")
    print("=" * 70)
    print("📄 Files Created:")
    print("   • anomaly_simulation.json - The anomaly data")
    print("   • incident_simulation.json - The triggered incident")
    print("   • alert_policy_config.json - The alert policy")
    print("   • gcp_console_view.json - What GCP console would show")
    
    print("\n🔍 WHAT THIS REPRESENTS:")
    print("=" * 70)
    print("✅ HIGH CPU ANOMALY DETECTED")
    print(f"   • CPU Usage: {anomaly_data['cpu_usage']:.2%} (above 80% threshold)")
    print(f"   • Duration: {anomaly_data['duration_minutes']} minutes")
    print(f"   • Severity: {anomaly_data['severity']}")
    
    print("\n🚨 INCIDENT TRIGGERED")
    print(f"   • Incident ID: {incident_data['incident_id']}")
    print(f"   • State: {incident_data['state']}")
    print(f"   • Policy: {incident_data['policy_name']}")
    
    print("\n📱 NOTIFICATIONS SENT")
    print("   • Email: nikhil19151915@gmail.com ✅")
    print("   • SMS: +916361659776 📤")
    
    print("\n🌐 IN REAL GCP CONSOLE:")
    print("   • Incidents Firing: 1 (instead of 0)")
    print("   • Alert would show in red")
    print("   • Notifications would be sent")
    print("   • Incident would be logged")
    
    print("\n💡 TO SEE REAL ALERTS:")
    print("   1. Create actual GCP compute instances")
    print("   2. Generate real CPU load (stress testing)")
    print("   3. Wait 5-10 minutes for monitoring")
    print("   4. Check GCP console for real incidents")
    
    print("\n" + "=" * 70)
    print("🎉 SIMULATION SUCCESSFUL!")
    print("This shows what WOULD happen with real infrastructure load!")
    print("=" * 70)

if __name__ == "__main__":
    main()
