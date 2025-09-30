#!/usr/bin/env python3
"""
Anomaly Alert Trigger
Script to generate high anomaly data and trigger email/SMS alerts
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from simulation.cloud_simulator import CloudEnvironmentSimulator
from anomaly_detection.temporal_models import TemporalAnomalyDetector
from email_notifications import ThreatAlertEmailer
from reporting.advanced_reporter import ThreatDetectionReporter
import pandas as pd
from datetime import datetime, timedelta
import numpy as np

def generate_high_anomaly_data():
    """Generate data with high anomaly rate to trigger alerts"""
    print("🚨 Generating high anomaly attack scenario...")
    
    # Create simulator
    simulator = CloudEnvironmentSimulator()
    
    # Generate attack scenario with high anomaly rate
    data = simulator.generate_attack_scenario(
        duration_hours=2,
        samples_per_hour=30,
        attack_intensity=0.8  # High intensity for more anomalies
    )
    
    print(f"✅ Generated {len(data)} data points with attack scenario")
    return data

def trigger_anomaly_alerts():
    """Run anomaly detection and trigger alerts"""
    print("🎯 ANOMALY ALERT TRIGGER SYSTEM")
    print("=" * 60)
    
    try:
        # Generate high anomaly data
        data = generate_high_anomaly_data()
        
        # Initialize anomaly detector
        print("\n🧠 Training anomaly detection model...")
        detector = TemporalAnomalyDetector(contamination=0.3)  # Higher contamination for more anomalies
        
        # Detect anomalies
        print("🔍 Detecting anomalies in attack scenario...")
        results = detector.fit_predict(data)
        
        # Calculate anomaly statistics
        anomaly_count = len(results[results['anomaly'] == -1])
        total_points = len(results)
        anomaly_rate = (anomaly_count / total_points) * 100
        
        print(f"📊 Anomaly Detection Results:")
        print(f"   Total Data Points: {total_points}")
        print(f"   Anomalies Detected: {anomaly_count}")
        print(f"   Anomaly Rate: {anomaly_rate:.2f}%")
        
        # Check if alert threshold is exceeded
        threshold = float(os.getenv('ANOMALY_THRESHOLD', '0.7')) * 100
        
        if anomaly_rate > threshold:
            print(f"\n🚨 ALERT TRIGGERED!")
            print(f"   Anomaly rate ({anomaly_rate:.1f}%) exceeds threshold ({threshold:.1f}%)")
            
            # Send email alert
            print("\n📧 Sending email alert...")
            emailer = ThreatAlertEmailer()
            
            # Prepare alert data
            alert_data = {
                'anomaly_count': anomaly_count,
                'total_points': total_points,
                'anomaly_rate': anomaly_rate,
                'detection_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'threat_level': 'HIGH' if anomaly_rate > 80 else 'MEDIUM',
                'affected_systems': ['GCP Compute Engine', 'Network Security'],
                'recommended_actions': [
                    'Investigate suspicious network activity',
                    'Review access logs for unauthorized access',
                    'Check CPU and memory usage patterns',
                    'Monitor for additional anomalies'
                ]
            }
            
            # Send email
            email_sent = emailer.send_threat_alert(alert_data)
            
            if email_sent:
                print("✅ Email alert sent successfully!")
                print(f"   Recipient: {os.getenv('ALERT_EMAIL', 'Not configured')}")
            else:
                print("❌ Failed to send email alert")
            
            # Generate comprehensive report
            print("\n📈 Generating threat detection report...")
            reporter = ThreatDetectionReporter()
            anomaly_data = results[results['anomaly'] == -1]
            
            report_output = reporter.generate_comprehensive_report(
                data=results,
                anomalies=anomaly_data,
                output_dir="./reports/high_anomaly_alert"
            )
            
            print("✅ Comprehensive report generated!")
            
            # Simulate CPU spike to trigger GCP SMS/Email alerts
            print("\n🔥 Simulating CPU spike to trigger GCP alerts...")
            print("   (This would trigger SMS and additional email alerts)")
            print("   GCP Alert: 'Threat Detection - High CPU Load Alert'")
            print("   SMS: +916361659776")
            print("   Email: nikhil19151915@gmail.com, girishgowda5539@gmail.com")
            
        else:
            print(f"\n✅ No alert needed")
            print(f"   Anomaly rate ({anomaly_rate:.1f}%) is below threshold ({threshold:.1f}%)")
        
        # Summary
        print(f"\n" + "=" * 60)
        print("ANOMALY ALERT SUMMARY")
        print("=" * 60)
        print(f"Detection Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Anomaly Rate: {anomaly_rate:.2f}%")
        print(f"Alert Threshold: {threshold:.1f}%")
        print(f"Alert Triggered: {'✅ YES' if anomaly_rate > threshold else '❌ NO'}")
        print(f"Email Sent: {'✅ YES' if anomaly_rate > threshold else '❌ NO'}")
        print(f"GCP Alerts: {'🔥 Simulated' if anomaly_rate > threshold else '💤 Not triggered'}")
        
    except Exception as e:
        print(f"❌ Error in anomaly alert trigger: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    trigger_anomaly_alerts()
