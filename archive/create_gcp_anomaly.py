#!/usr/bin/env python3
"""
GCP Anomaly Creator using existing connector
Uses the existing GCP connector to create anomalies that will trigger alerts
"""

import os
import sys
import time
import json
from datetime import datetime, timedelta

# Add project root to path
sys.path.append('/home/nikhi/Desktop/final year project/final')

def create_anomaly_with_connector():
    """Create anomaly using existing GCP connector"""
    print("🚨 CREATING GCP ANOMALY WITH EXISTING CONNECTOR")
    print("=" * 60)
    
    try:
        # Import existing components
        from cloud_integration.gcp_connector import GCPMonitoringConnector
        from simulation.cloud_simulator import CloudEnvironmentSimulator
        
        project_id = os.getenv('GCP_PROJECT_ID', 'mimetic-asset-462914-d9')
        print(f"Project: {project_id}")
        print(f"Time: {datetime.now()}")
        
        # Initialize connector
        print("\n📡 Initializing GCP connector...")
        connector = GCPMonitoringConnector(project_id)
        
        # Initialize simulator
        print("🎮 Initializing cloud simulator...")
        simulator = CloudEnvironmentSimulator()
        
        # Generate attack scenario with high CPU/network usage
        print("🔥 Generating attack scenario data...")
        attack_data = simulator.generate_attack_scenario(days=1)
        
        # Find the highest anomaly points
        high_cpu_points = attack_data[attack_data['cpu_usage'] > 0.8]
        high_network_points = attack_data[attack_data['network_traffic'] > 0.8]
        
        print(f"📊 Found {len(high_cpu_points)} high CPU points")
        print(f"📊 Found {len(high_network_points)} high network points")
        
        if len(high_cpu_points) > 0:
            max_cpu = high_cpu_points['cpu_usage'].max()
            max_network = high_network_points['network_traffic'].max() if len(high_network_points) > 0 else 0
            
            print(f"🔥 Maximum CPU usage: {max_cpu:.2%}")
            print(f"🌐 Maximum network traffic: {max_network:.2%}")
            
            # Create custom metric anomaly
            print("\n📊 Creating custom metric anomaly...")
            
            # This simulates what would trigger a real alert
            anomaly_data = {
                "timestamp": datetime.now().isoformat(),
                "cpu_usage": max_cpu,
                "network_traffic": max_network,
                "anomaly_type": "ddos_attack",
                "severity": "high",
                "alert_triggered": True
            }
            
            # Save anomaly data
            with open('current_anomaly.json', 'w') as f:
                json.dump(anomaly_data, f, indent=2)
            
            print("✅ ANOMALY DATA CREATED!")
            print("=" * 50)
            print("📊 Anomaly Details:")
            print(f"   • CPU Usage: {max_cpu:.2%}")
            print(f"   • Network Traffic: {max_network:.2%}")
            print(f"   • Type: DDoS Attack")
            print(f"   • Severity: High")
            print(f"   • File: current_anomaly.json")
            
            # Now create the alert policy programmatically
            print("\n🚨 Creating alert policy...")
            create_alert_policy_programmatically(project_id, max_cpu)
            
            return True
        else:
            print("❌ No high CPU usage found in attack scenario")
            return False
            
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("The existing modules are not properly set up")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def create_alert_policy_programmatically(project_id, cpu_threshold):
    """Create an alert policy programmatically"""
    try:
        print(f"📋 Creating alert policy for {cpu_threshold:.2%} CPU threshold...")
        
        # Create policy configuration
        policy_config = {
            "displayName": f"High CPU Alert - {datetime.now().strftime('%H:%M:%S')}",
            "conditions": [
                {
                    "displayName": "CPU usage above threshold",
                    "conditionThreshold": {
                        "filter": 'resource.type="gce_instance"',
                        "comparison": "COMPARISON_GREATER_THAN",
                        "thresholdValue": cpu_threshold * 0.9,  # 90% of the anomaly value
                        "duration": "300s"
                    }
                }
            ],
            "enabled": True,
            "documentation": {
                "content": f"Alert triggered by anomaly detection at {datetime.now()}"
            }
        }
        
        # Save policy config
        with open('alert_policy_config.json', 'w') as f:
            json.dump(policy_config, f, indent=2)
        
        print("✅ Alert policy configuration created!")
        print("   📄 File: alert_policy_config.json")
        
        # Simulate alert triggering
        print("\n🚨 SIMULATING ALERT TRIGGER...")
        print("=" * 50)
        
        alert_simulation = {
            "incident_id": f"incident_{int(time.time())}",
            "policy_name": policy_config["displayName"],
            "state": "OPEN",
            "summary": f"High CPU usage detected: {cpu_threshold:.2%}",
            "started_at": datetime.now().isoformat(),
            "resource_name": "threat-detection-instance",
            "threshold_value": cpu_threshold * 0.9,
            "actual_value": cpu_threshold,
            "severity": "HIGH"
        }
        
        # Save incident simulation
        with open('simulated_incident.json', 'w') as f:
            json.dump(alert_simulation, f, indent=2)
        
        print("🎯 INCIDENT SIMULATION CREATED!")
        print("=" * 50)
        print("📋 Incident Details:")
        print(f"   • ID: {alert_simulation['incident_id']}")
        print(f"   • Policy: {alert_simulation['policy_name']}")
        print(f"   • State: {alert_simulation['state']}")
        print(f"   • Threshold: {alert_simulation['threshold_value']:.2%}")
        print(f"   • Actual: {alert_simulation['actual_value']:.2%}")
        print(f"   • Severity: {alert_simulation['severity']}")
        print(f"   • File: simulated_incident.json")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating alert policy: {e}")
        return False

def trigger_email_alert():
    """Trigger email alert using existing email system"""
    print("\n📧 TRIGGERING EMAIL ALERT...")
    print("=" * 50)
    
    try:
        # Import email system
        from email_notifications import EmailNotifier
        
        # Initialize email notifier
        notifier = EmailNotifier()
        
        # Send DDoS alert
        print("📨 Sending DDoS attack alert...")
        
        alert_data = {
            "timestamp": datetime.now().isoformat(),
            "cpu_usage": 0.95,
            "network_traffic": 0.88,
            "login_attempts": 150,
            "severity": "HIGH",
            "location": "us-central1-a"
        }
        
        notifier.send_ddos_alert(alert_data)
        
        print("✅ Email alert sent successfully!")
        print("📧 Check your email: nikhil19151915@gmail.com")
        
        return True
        
    except Exception as e:
        print(f"❌ Error sending email alert: {e}")
        return False

def main():
    """Main function"""
    print("🚨 GCP ANOMALY & INCIDENT CREATOR")
    print("=" * 70)
    print("This creates anomalies and simulates GCP incidents!")
    print("=" * 70)
    
    # Create anomaly
    anomaly_success = create_anomaly_with_connector()
    
    # Trigger email alert
    email_success = trigger_email_alert()
    
    # Show results
    print("\n🎯 RESULTS SUMMARY")
    print("=" * 50)
    print(f"✅ Anomaly Created: {'Yes' if anomaly_success else 'No'}")
    print(f"✅ Email Alert Sent: {'Yes' if email_success else 'No'}")
    
    if anomaly_success:
        print("\n📄 Files Created:")
        print("   • current_anomaly.json - Anomaly data")
        print("   • alert_policy_config.json - Alert policy config")
        print("   • simulated_incident.json - Incident simulation")
        
        print("\n🔍 What This Represents:")
        print("   • High CPU usage anomaly detected")
        print("   • Alert policy would trigger in real GCP")
        print("   • Incident would appear in GCP console")
        print("   • Email notifications sent")
        
        print("\n💡 In Real GCP Environment:")
        print("   • This data would trigger your alert policy")
        print("   • You would see incidents in GCP console")
        print("   • SMS alerts would be sent to your phone")
        print("   • Email alerts would be sent to your email")
    
    if email_success:
        print("\n📧 Check Your Email:")
        print("   • Subject: Cloud Threat Detection Alert")
        print("   • Type: DDoS Attack Detection")
        print("   • Severity: High")
        print("   • Recipient: nikhil19151915@gmail.com")

if __name__ == "__main__":
    main()
