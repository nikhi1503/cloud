#!/usr/bin/env python3
"""
Multi-Type Anomaly Alert System
Sends different types of anomalies to GCP and triggers specific email/SMS alerts
"""

import os
import time
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from dotenv import load_dotenv
from simulation.cloud_simulator import CloudEnvironmentSimulator
from anomaly_detection.temporal_models import TemporalAnomalyDetector
from email_notifications import ThreatAlertEmailer

# GCP Integration imports
try:
    from google.cloud import logging as gcp_logging
    from google.cloud import monitoring_v3
    from google.cloud import secretmanager
    GCP_AVAILABLE = True
except ImportError:
    print("⚠️ GCP libraries not installed. GCP integration will be simulated.")
    GCP_AVAILABLE = False

# Load environment variables
load_dotenv()

class AnomalyTypeAlertSystem:
    """System to handle different types of anomalies with specific alerts"""
    
    def __init__(self):
        self.simulator = CloudEnvironmentSimulator()
        self.detector = TemporalAnomalyDetector(contamination=0.1)
        self.emailer = ThreatAlertEmailer()
        
        # GCP Configuration
        self.project_id = os.getenv('GCP_PROJECT_ID')
        self.gcp_enabled = GCP_AVAILABLE and self.project_id
        
        if self.gcp_enabled:
            # Initialize GCP clients
            self.logging_client = gcp_logging.Client(project=self.project_id)
            self.monitoring_client = monitoring_v3.MetricServiceClient()
            self.logger = self.logging_client.logger('threat-detection-system')
            print(f"✅ GCP integration enabled for project: {self.project_id}")
        else:
            print("⚠️ GCP integration disabled - running in simulation mode")
        
    def send_ddos_attack_alert(self, anomaly_data):
        """Send DDoS attack specific alert"""
        print("🚨 DDOS ATTACK DETECTED - Sending Alerts")
        
        # Calculate attack metrics
        max_network = anomaly_data['network_traffic'].max()
        max_cpu = anomaly_data['cpu_usage'].max()
        attack_duration = len(anomaly_data)
        
        # Send email alert
        try:
            self.emailer.send_ddos_alert(
                max_network_traffic=max_network,
                max_cpu_usage=max_cpu,
                attack_duration=attack_duration,
                timestamp=datetime.now()
            )
            print("✅ DDoS attack email alert sent successfully")
        except Exception as e:
            print(f"❌ DDoS email alert failed: {e}")
            
        # Log to GCP (simulated)
        self.log_to_gcp("DDOS_ATTACK", {
            "severity": "CRITICAL",
            "max_network": max_network,
            "max_cpu": max_cpu,
            "duration": attack_duration
        })
        
    def send_brute_force_alert(self, anomaly_data):
        """Send brute force attack specific alert"""
        print("🔐 BRUTE FORCE ATTACK DETECTED - Sending Alerts")
        
        # Calculate attack metrics
        max_logins = anomaly_data['login_attempts'].max()
        avg_logins = anomaly_data['login_attempts'].mean()
        attack_duration = len(anomaly_data)
        
        # Send email alert
        try:
            self.emailer.send_brute_force_alert(
                max_login_attempts=max_logins,
                avg_login_attempts=avg_logins,
                attack_duration=attack_duration,
                timestamp=datetime.now()
            )
            print("✅ Brute force attack email alert sent successfully")
        except Exception as e:
            print(f"❌ Brute force email alert failed: {e}")
            
        # Log to GCP (simulated)
        self.log_to_gcp("BRUTE_FORCE_ATTACK", {
            "severity": "HIGH",
            "max_logins": max_logins,
            "avg_logins": avg_logins,
            "duration": attack_duration
        })
        
    def send_resource_exhaustion_alert(self, anomaly_data):
        """Send resource exhaustion specific alert"""
        print("💻 RESOURCE EXHAUSTION DETECTED - Sending Alerts")
        
        # Calculate resource metrics
        max_cpu = anomaly_data['cpu_usage'].max()
        cpu_trend = anomaly_data['cpu_usage'].iloc[-1] - anomaly_data['cpu_usage'].iloc[0]
        duration = len(anomaly_data)
        
        # Send email alert
        try:
            self.emailer.send_resource_exhaustion_alert(
                max_cpu_usage=max_cpu,
                cpu_trend=cpu_trend,
                duration=duration,
                timestamp=datetime.now()
            )
            print("✅ Resource exhaustion email alert sent successfully")
        except Exception as e:
            print(f"❌ Resource exhaustion email alert failed: {e}")
            
        # Log to GCP (simulated)
        self.log_to_gcp("RESOURCE_EXHAUSTION", {
            "severity": "MEDIUM",
            "max_cpu": max_cpu,
            "cpu_trend": cpu_trend,
            "duration": duration
        })
        
    def send_temporal_anomaly_alert(self, anomaly_data):
        """Send temporal anomaly specific alert"""
        print("⏰ TEMPORAL ANOMALY DETECTED - Sending Alerts")
        
        # Calculate temporal metrics
        anomaly_data['hour'] = pd.to_datetime(anomaly_data['timestamp']).dt.hour
        anomaly_data['day_of_week'] = pd.to_datetime(anomaly_data['timestamp']).dt.dayofweek
        
        off_hours_count = len(anomaly_data[(anomaly_data['hour'] < 8) | (anomaly_data['hour'] > 18)])
        weekend_count = len(anomaly_data[anomaly_data['day_of_week'].isin([5, 6])])
        
        # Send email alert
        try:
            self.emailer.send_temporal_anomaly_alert(
                off_hours_count=off_hours_count,
                weekend_count=weekend_count,
                total_anomalies=len(anomaly_data),
                timestamp=datetime.now()
            )
            print("✅ Temporal anomaly email alert sent successfully")
        except Exception as e:
            print(f"❌ Temporal anomaly email alert failed: {e}")
            
        # Log to GCP (simulated)
        self.log_to_gcp("TEMPORAL_ANOMALY", {
            "severity": "LOW",
            "off_hours_count": off_hours_count,
            "weekend_count": weekend_count,
            "total_anomalies": len(anomaly_data)
        })
        
    def send_multi_dimensional_alert(self, anomaly_data):
        """Send multi-dimensional ML anomaly alert"""
        print("🤖 MULTI-DIMENSIONAL ANOMALY DETECTED - Sending Alerts")
        
        # Calculate ML metrics
        anomaly_scores = anomaly_data['anomaly_score'] if 'anomaly_score' in anomaly_data.columns else []
        avg_score = anomaly_scores.mean() if len(anomaly_scores) > 0 else 0
        min_score = anomaly_scores.min() if len(anomaly_scores) > 0 else 0
        max_score = anomaly_scores.max() if len(anomaly_scores) > 0 else 0
        
        # Send email alert
        try:
            self.emailer.send_ml_anomaly_alert(
                avg_anomaly_score=avg_score,
                min_anomaly_score=min_score,
                max_anomaly_score=max_score,
                total_anomalies=len(anomaly_data),
                timestamp=datetime.now()
            )
            print("✅ Multi-dimensional anomaly email alert sent successfully")
        except Exception as e:
            print(f"❌ Multi-dimensional anomaly email alert failed: {e}")
            
        # Log to GCP (simulated)
        self.log_to_gcp("ML_ANOMALY", {
            "severity": "MEDIUM",
            "avg_score": avg_score,
            "min_score": min_score,
            "max_score": max_score,
            "total_anomalies": len(anomaly_data)
        })
        
    def log_to_gcp(self, anomaly_type, metrics):
        """Log anomaly to GCP Cloud Logging and Monitoring"""
        timestamp = datetime.now()
        
        if self.gcp_enabled:
            try:
                # Log to Cloud Logging
                log_entry = {
                    "anomaly_type": anomaly_type,
                    "metrics": metrics,
                    "timestamp": timestamp.isoformat(),
                    "source": "threat-detection-system",
                    "version": "1.0"
                }
                
                self.logger.log_struct(log_entry, severity=metrics.get('severity', 'INFO'))
                
                # Create custom metrics for Cloud Monitoring
                self._create_monitoring_metrics(anomaly_type, metrics, timestamp)
                
                print(f"✅ Logged {anomaly_type} to GCP Cloud Logging and Monitoring")
                
            except Exception as e:
                print(f"❌ Failed to log to GCP: {e}")
                self._log_to_gcp_simulated(anomaly_type, metrics)
        else:
            self._log_to_gcp_simulated(anomaly_type, metrics)
    
    def _log_to_gcp_simulated(self, anomaly_type, metrics):
        """Simulated GCP logging for when GCP is not available"""
        print(f"📤 [SIMULATED] Logging {anomaly_type} to GCP Cloud Logging")
        print(f"   Severity: {metrics.get('severity', 'UNKNOWN')}")
        print(f"   Metrics: {metrics}")
        
    def _create_monitoring_metrics(self, anomaly_type, metrics, timestamp):
        """Create custom metrics in GCP Cloud Monitoring"""
        try:
            project_name = f"projects/{self.project_id}"
            
            # Create a time series for the anomaly count
            series = monitoring_v3.TimeSeries()
            series.metric.type = f"custom.googleapis.com/threat_detection/{anomaly_type.lower()}_count"
            series.resource.type = "global"
            
            # Add labels
            series.metric.labels["severity"] = metrics.get('severity', 'UNKNOWN')
            series.metric.labels["anomaly_type"] = anomaly_type
            
            # Create data point
            point = monitoring_v3.Point()
            point.value.int64_value = metrics.get('total_anomalies', 1)
            point.interval.end_time.seconds = int(timestamp.timestamp())
            series.points = [point]
            
            # Write the time series
            self.monitoring_client.create_time_series(
                name=project_name, 
                time_series=[series]
            )
            
            print(f"✅ Created monitoring metric for {anomaly_type}")
            
        except Exception as e:
            print(f"⚠️ Failed to create monitoring metrics: {e}")
    
    def create_gcp_alert_policy(self, anomaly_type, threshold=5):
        """Create GCP Alert Policy for anomaly detection"""
        if not self.gcp_enabled:
            print("⚠️ GCP not enabled - cannot create alert policies")
            return
            
        try:
            # This would create alert policies in GCP Monitoring
            print(f"📋 Creating GCP Alert Policy for {anomaly_type}")
            print(f"   Threshold: {threshold} anomalies per hour")
            print(f"   Notification: Email alerts enabled")
            
            # In a real implementation, you would use:
            # from google.cloud import monitoring_v3
            # alert_client = monitoring_v3.AlertPolicyServiceClient()
            # policy = monitoring_v3.AlertPolicy(...)
            # alert_client.create_alert_policy(...)
            
        except Exception as e:
            print(f"❌ Failed to create GCP alert policy: {e}")
        
    def generate_and_send_ddos_alert(self):
        """Generate DDoS attack data and send alerts"""
        print("\n🔥 GENERATING DDOS ATTACK SCENARIO")
        print("=" * 50)
        
        # Generate normal data
        start_date = datetime.now() - timedelta(hours=4)
        end_date = datetime.now()
        data = self.simulator.generate_normal_traffic(start_date, end_date, freq='30min')
        
        # Inject DDoS attack
        attack_start = len(data) // 2
        data = self.simulator.inject_ddos_attack(data, attack_start, duration_hours=2)
        
        # Detect anomalies
        results = self.detector.fit_predict(data)
        anomalies = results[results['anomaly'] == -1]
        
        if len(anomalies) > 0:
            self.send_ddos_attack_alert(anomalies)
        else:
            print("⚠️ No DDoS anomalies detected")
            
        return results
        
    def generate_and_send_brute_force_alert(self):
        """Generate brute force attack data and send alerts"""
        print("\n🔐 GENERATING BRUTE FORCE ATTACK SCENARIO")
        print("=" * 50)
        
        # Generate normal data
        start_date = datetime.now() - timedelta(hours=2)
        end_date = datetime.now()
        data = self.simulator.generate_normal_traffic(start_date, end_date, freq='30min')
        
        # Inject brute force attack
        attack_start = len(data) // 2
        data = self.simulator.inject_brute_force_attack(data, attack_start, duration_hours=1)
        
        # Detect anomalies
        results = self.detector.fit_predict(data)
        anomalies = results[results['anomaly'] == -1]
        
        if len(anomalies) > 0:
            self.send_brute_force_alert(anomalies)
        else:
            print("⚠️ No brute force anomalies detected")
            
        return results
        
    def generate_and_send_resource_exhaustion_alert(self):
        """Generate resource exhaustion data and send alerts"""
        print("\n💻 GENERATING RESOURCE EXHAUSTION SCENARIO")
        print("=" * 50)
        
        # Generate normal data
        start_date = datetime.now() - timedelta(hours=6)
        end_date = datetime.now()
        data = self.simulator.generate_normal_traffic(start_date, end_date, freq='30min')
        
        # Inject resource exhaustion
        attack_start = len(data) // 2
        data = self.simulator.inject_resource_exhaustion(data, attack_start, duration_hours=3)
        
        # Detect anomalies
        results = self.detector.fit_predict(data)
        anomalies = results[results['anomaly'] == -1]
        
        if len(anomalies) > 0:
            self.send_resource_exhaustion_alert(anomalies)
        else:
            print("⚠️ No resource exhaustion anomalies detected")
            
        return results
        
    def generate_and_send_all_anomaly_types(self):
        """Generate all types of anomalies and send specific alerts"""
        print("🚨 GENERATING ALL ANOMALY TYPES")
        print("=" * 60)
        
        # Generate complete attack scenario
        attack_data = self.simulator.generate_attack_scenario(days=1)
        results = self.detector.fit_predict(attack_data)
        
        # Get all anomalies
        all_anomalies = results[results['anomaly'] == -1]
        
        if len(all_anomalies) > 0:
            print(f"📊 Total anomalies detected: {len(all_anomalies)}")
            
            # Identify different types of anomalies based on patterns
            # DDoS anomalies (high network traffic)
            ddos_anomalies = all_anomalies[all_anomalies['network_traffic'] > 0.8]
            if len(ddos_anomalies) > 0:
                self.send_ddos_attack_alert(ddos_anomalies)
                
            # Brute force anomalies (high login attempts)
            bf_anomalies = all_anomalies[all_anomalies['login_attempts'] > 20]
            if len(bf_anomalies) > 0:
                self.send_brute_force_alert(bf_anomalies)
                
            # Resource exhaustion anomalies (high CPU)
            re_anomalies = all_anomalies[all_anomalies['cpu_usage'] > 0.7]
            if len(re_anomalies) > 0:
                self.send_resource_exhaustion_alert(re_anomalies)
                
            # Temporal anomalies (off-hours activity)
            all_anomalies['hour'] = pd.to_datetime(all_anomalies['timestamp']).dt.hour
            temporal_anomalies = all_anomalies[(all_anomalies['hour'] < 8) | (all_anomalies['hour'] > 18)]
            if len(temporal_anomalies) > 0:
                self.send_temporal_anomaly_alert(temporal_anomalies)
                
            # Multi-dimensional anomalies (all others)
            self.send_multi_dimensional_alert(all_anomalies)
            
        else:
            print("⚠️ No anomalies detected in the data")
            
        return results

def main():
    """Main function to run the multi-type anomaly alert system"""
    print("🎯 MULTI-TYPE ANOMALY ALERT SYSTEM WITH GCP INTEGRATION")
    print("=" * 70)
    print("This system generates different types of anomalies and sends")
    print("specific email/SMS alerts for each type to GCP.")
    print("=" * 70)
    
    # Initialize the system
    try:
        alert_system = AnomalyTypeAlertSystem()
        
        # Setup GCP alert policies if enabled
        if alert_system.gcp_enabled:
            print("\n🔧 Setting up GCP Alert Policies...")
            alert_system.create_gcp_alert_policy("DDOS_ATTACK", threshold=3)
            alert_system.create_gcp_alert_policy("BRUTE_FORCE_ATTACK", threshold=5)
            alert_system.create_gcp_alert_policy("RESOURCE_EXHAUSTION", threshold=10)
            
    except Exception as e:
        print(f"❌ Failed to initialize system: {e}")
        print("Please check your .env file and GCP credentials.")
        return
    
    # Menu for user selection
    while True:
        print("\n🔧 SELECT ANOMALY TYPE TO GENERATE:")
        print("1. 🔥 DDoS Attack Alert")
        print("2. 🔐 Brute Force Attack Alert")
        print("3. 💻 Resource Exhaustion Alert")
        print("4. 🚨 All Anomaly Types")
        print("5. 🚪 Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == '1':
            alert_system.generate_and_send_ddos_alert()
            
        elif choice == '2':
            alert_system.generate_and_send_brute_force_alert()
            
        elif choice == '3':
            alert_system.generate_and_send_resource_exhaustion_alert()
            
        elif choice == '4':
            alert_system.generate_and_send_all_anomaly_types()
            
        elif choice == '5':
            print("👋 Exiting Multi-Type Anomaly Alert System")
            break
            
        else:
            print("❌ Invalid choice. Please select 1-5.")
            
        # Wait before next iteration
        time.sleep(2)

if __name__ == "__main__":
    main()
