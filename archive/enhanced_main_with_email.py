"""
Enhanced Threat Detection Pipeline with Email Alerts
Integrates cloud monitoring, anomaly detection, and email notifications
"""

import pandas as pd
import numpy as np
import os
import sys
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def main():
    print("🚀 Starting Enhanced Threat Detection Pipeline with Email Alerts...")
    print("=" * 70)
    
    try:
        # Import modules
        from cloud_integration.gcp_connector import GCPMonitoringConnector
        from simulation.cloud_simulator import CloudEnvironmentSimulator
        from anomaly_detection.temporal_models import TemporalAnomalyDetector
        from reporting.advanced_reporter import ThreatDetectionReporter
        from email_notifications import ThreatAlertEmailer
        
        # Configuration
        project_id = "mimetic-asset-462914-d9"
        anomaly_threshold = float(os.getenv('ANOMALY_THRESHOLD', '0.1'))
        
        # Initialize components
        print("📊 Attempting to collect real GCP monitoring data...")
        gcp_connector = GCPMonitoringConnector(project_id)
        
        # Try to get real data from GCP
        real_data = gcp_connector.get_compute_metrics(hours=24)
        
        if real_data is not None and len(real_data) > 0:
            print(f"✅ Using real GCP data: {len(real_data)} data points")
            data = real_data
            data_source = "Real GCP Data"
        else:
            print("   ⚠️  No running GCP instances found, using simulation...")
            print("   ℹ️  Using simulated data: No real data available")
            
            # Generate simulated data
            print("📊 Generating simulated cloud environment data with attack scenarios...")
            simulator = CloudEnvironmentSimulator()
            data = simulator.generate_attack_scenario(days=7)
            data_source = "Simulated Data"
            print(f"   Generated {len(data)} data points over 7 days")
        
        # Anomaly detection
        print("\n🧠 Training temporal anomaly detection model...")
        detector = TemporalAnomalyDetector()
        
        print("🔍 Detecting anomalies in cloud environment data...")
        results = detector.fit_predict(data)
        
        # Calculate metrics (anomaly = -1 in sklearn)
        anomaly_count = len(results[results['anomaly'] == -1])
        total_points = len(results)
        anomaly_rate = (anomaly_count / total_points) * 100
        
        print(f"   Detected {anomaly_count} anomalies ({anomaly_rate:.2f}% of data)")
        
        # Check if email alert is needed
        print("\n📧 Checking if email alert is needed...")
        if anomaly_rate > (anomaly_threshold * 100):
            print(f"   🚨 Anomaly rate ({anomaly_rate:.1f}%) exceeds threshold ({anomaly_threshold * 100:.1f}%)")
            print("   📧 Sending email alert...")
            
            # Send email alert
            emailer = ThreatAlertEmailer()
            analysis_period = f"{results['timestamp'].min()} to {results['timestamp'].max()}"
            
            email_sent = emailer.send_threat_alert(
                total_data_points=total_points,
                anomalies_detected=anomaly_count,
                anomaly_rate=anomaly_rate,
                analysis_period=analysis_period
            )
            
            if email_sent:
                print("   ✅ Email alert sent successfully!")
            else:
                print("   ❌ Failed to send email alert")
        else:
            print(f"   ✅ Anomaly rate ({anomaly_rate:.1f}%) is below threshold ({anomaly_threshold * 100:.1f}%)")
            print("   📧 No email alert needed")
        
        # Generate reports
        print("\n📈 Generating comprehensive threat detection report...")
        reporter = ThreatDetectionReporter()
        
        # Calculate summary statistics
        summary_stats = {
            'avg_cpu': results['cpu_usage'].mean(),
            'max_cpu': results['cpu_usage'].max(),
            'avg_network': results['network_traffic'].mean(),
            'max_network': results['network_traffic'].max(),
            'avg_logins': results['login_attempts'].mean(),
            'max_logins': results['login_attempts'].max(),
        }
        
        # Generate reports
        reporter.generate_comprehensive_report(
            data=results,
            anomalies=results[results['anomaly'] == -1],
            output_dir='reports'
        )
        
        # Display summary
        print("\n" + "=" * 60)
        print("THREAT DETECTION SUMMARY WITH EMAIL ALERTS")
        print("=" * 60)
        print(f"Data Source: {data_source}")
        print(f"Total Data Points: {total_points}")
        print(f"Anomalies Detected: {anomaly_count}")
        print(f"Anomaly Rate: {anomaly_rate:.2f}%")
        print(f"Alert Threshold: {anomaly_threshold * 100:.1f}%")
        print(f"Email Alerts: {'Enabled' if os.getenv('SENDER_EMAIL') else 'Not Configured'}")
        print(f"Alert Recipient: {os.getenv('ALERT_EMAIL', 'Not configured')}")
        
        # Calculate analysis period from data
        if len(results) > 0:
            start_time = results['timestamp'].min()
            end_time = results['timestamp'].max()
            analysis_period = f"{start_time.strftime('%Y-%m-%d %H:%M')} to {end_time.strftime('%Y-%m-%d %H:%M')}"
        else:
            analysis_period = "No data available"
        
        print(f"Analysis Period: {analysis_period}")
        
        print(f"\nANOMALY CHARACTERISTICS:")
        print(f"  Average CPU Usage: {summary_stats['avg_cpu']:.3f}")
        print(f"  Peak CPU Usage: {summary_stats['max_cpu']:.3f}")
        print(f"  Average Network Traffic: {summary_stats['avg_network']:.3f}")
        print(f"  Peak Network Traffic: {summary_stats['max_network']:.3f}")
        print(f"  Average Login Attempts: {summary_stats['avg_logins']:.1f}")
        print(f"  Peak Login Attempts: {summary_stats['max_logins']:.1f}")
        
        print(f"\n📁 Reports generated in 'reports' directory:")
        print(f"   - threat_detection_report.html (comprehensive summary)")
        print(f"   - timeline_analysis.png (metrics timeline)")
        print(f"   - anomaly_distribution.png (anomaly patterns)")
        print(f"   - feature_correlation.png (feature relationships)")
        print(f"   - anomaly_scores.png (score distributions)")
        
        print("\n✅ Enhanced threat detection with email notifications completed!")
        
        # Check for missing configuration
        if not os.getenv('SENDER_EMAIL'):
            print("\n⚠️  EMAIL CONFIGURATION MISSING:")
            print("   To enable email alerts, configure these environment variables:")
            print(f"      export SENDER_EMAIL='your-gmail@gmail.com'")
            print(f"      export SENDER_PASSWORD='your-app-password'")
            print(f"      export ALERT_EMAIL='recipient@gmail.com'")
        
    except Exception as e:
        print(f"❌ Error in threat detection pipeline: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Threat detection pipeline completed successfully!")
    else:
        print("\n❌ Threat detection pipeline failed!")
        sys.exit(1)
