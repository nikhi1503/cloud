#!/usr/bin/env python3
"""
Live Anomaly Creator for Dashboard and GCP Integration
Creates real anomalies that appear in both dashboard and GCP monitoring
"""

import sys
import os
import time
import subprocess
from datetime import datetime
import threading

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from cloud_integration.gcp_connector import GCPMonitoringConnector
    from email_notifications import ThreatAlertEmailer
    GCP_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Import error: {e}")
    GCP_AVAILABLE = False

class LiveAnomalyCreator:
    def __init__(self):
        self.project_id = "mimetic-asset-462914-d9"
        self.instance_name = "alert-monitor-test"
        self.zone = "us-central1-a"
        
        # Initialize GCP connector
        if GCP_AVAILABLE:
            try:
                self.gcp_connector = GCPMonitoringConnector(self.project_id)
                print("✅ GCP connector initialized")
            except Exception as e:
                print(f"⚠️ GCP connector failed: {e}")
                self.gcp_connector = None
        else:
            self.gcp_connector = None
        
        # Initialize email system
        try:
            self.emailer = ThreatAlertEmailer()
            print("✅ Email system initialized")
        except:
            self.emailer = None
            print("⚠️ Email system not available")
    
    def create_gcp_cpu_anomaly(self):
        """Create high CPU load on GCP instance"""
        print("🔥 CREATING GCP CPU ANOMALY")
        print("=" * 50)
        
        # Method 1: Try direct SSH
        ssh_commands = [
            "stress --cpu 2 --timeout 300s",
            "yes > /dev/null & yes > /dev/null & sleep 300; pkill yes",
            "python3 -c 'import time; [None for _ in range(10000000)]'"
        ]
        
        for i, cmd in enumerate(ssh_commands, 1):
            print(f"🚀 Attempt {i}: {cmd}")
            try:
                full_command = [
                    "gcloud", "compute", "ssh", self.instance_name,
                    "--project", self.project_id,
                    "--zone", self.zone,
                    "--command", cmd
                ]
                
                result = subprocess.run(
                    full_command, 
                    capture_output=True, 
                    text=True, 
                    timeout=10
                )
                
                if result.returncode == 0:
                    print(f"✅ CPU stress command started successfully")
                    return True
                else:
                    print(f"⚠️ Command failed: {result.stderr}")
                    
            except subprocess.TimeoutExpired:
                print("✅ Command started (timeout expected for stress test)")
                return True
            except Exception as e:
                print(f"❌ SSH attempt {i} failed: {e}")
        
        print("💡 Manual instruction: SSH to instance and run stress command")
        return False
    
    def create_dashboard_anomaly_data(self):
        """Create synthetic anomaly data for dashboard"""
        print("📊 CREATING DASHBOARD ANOMALY DATA")
        print("=" * 50)
        
        try:
            # Import dashboard simulation modules
            from simulation.cloud_simulator import CloudEnvironmentSimulator
            from anomaly_detection.temporal_models import TemporalAnomalyDetector
            
            # Create high anomaly scenario
            simulator = CloudEnvironmentSimulator()
            
            # Generate data with forced anomalies
            print("🎯 Generating high-anomaly scenario...")
            data = simulator.simulate_cloud_environment(
                start_date=datetime.now().strftime('%Y-%m-%d'),
                days=1,
                freq='5min'  # More frequent data points
            )
            
            # Force high values to trigger anomalies
            data.loc[data.index[-20:], 'cpu_usage'] = 0.95  # 95% CPU
            data.loc[data.index[-15:], 'network_traffic'] = 5.0  # 5x normal
            data.loc[data.index[-10:], 'failed_login_attempts'] = 100  # High login attempts
            
            # Detect anomalies
            detector = TemporalAnomalyDetector()
            detector.fit(data)
            anomaly_scores = detector.detect_anomalies(data)
            
            anomaly_count = sum(anomaly_scores > 0.5)
            print(f"✅ Created {anomaly_count} anomalies in dashboard data")
            
            # Save anomaly data for dashboard to pick up
            import pandas as pd
            anomaly_data = data.copy()
            anomaly_data['anomaly_score'] = anomaly_scores
            anomaly_data['is_anomaly'] = anomaly_scores > 0.5
            
            # Save to file that dashboard can read
            anomaly_data.to_csv('current_anomaly_data.csv')
            print("💾 Saved anomaly data to current_anomaly_data.csv")
            
            return True
            
        except Exception as e:
            print(f"❌ Dashboard anomaly creation failed: {e}")
            return False
    
    def log_anomaly_to_gcp(self, anomaly_type="HIGH_CPU", severity="CRITICAL"):
        """Log anomaly event to GCP Cloud Logging"""
        if not self.gcp_connector:
            print("⚠️ GCP connector not available for logging")
            return False
        
        try:
            logger = self.gcp_connector.logging_client.logger("threat-detection")
            
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "anomaly_type": anomaly_type,
                "severity": severity,
                "instance": self.instance_name,
                "zone": self.zone,
                "project": self.project_id,
                "message": f"Anomaly detected: {anomaly_type}",
                "metrics": {
                    "cpu_usage": 0.95,
                    "network_traffic": 5.0,
                    "login_attempts": 100
                }
            }
            
            logger.log_struct(log_entry, severity=severity)
            print(f"✅ Logged {anomaly_type} to GCP Cloud Logging")
            return True
            
        except Exception as e:
            print(f"❌ GCP logging failed: {e}")
            return False
    
    def send_anomaly_alert(self, anomaly_type="HIGH_CPU"):
        """Send email/SMS alert for anomaly"""
        if not self.emailer:
            print("⚠️ Email system not available")
            return False
        
        try:
            # Send email alert
            success = self.emailer.send_anomaly_alert(
                anomaly_type=anomaly_type,
                severity="CRITICAL",
                instance_name=self.instance_name,
                metrics={
                    "cpu_usage": 95.0,
                    "network_traffic": 500.0,
                    "login_attempts": 100
                }
            )
            
            if success:
                print(f"✅ Sent {anomaly_type} alert email")
            
            return success
            
        except Exception as e:
            print(f"❌ Alert sending failed: {e}")
            return False
    
    def create_comprehensive_anomaly(self):
        """Create anomaly that shows in both dashboard and GCP"""
        print("🎯 CREATING COMPREHENSIVE ANOMALY")
        print("🌟 This will appear in BOTH dashboard and GCP!")
        print("=" * 60)
        print(f"⏰ Time: {datetime.now()}")
        print(f"🎯 Target: {self.instance_name} in {self.zone}")
        print()
        
        results = {}
        
        # 1. Create GCP instance CPU anomaly
        print("1️⃣ CREATING GCP INSTANCE ANOMALY...")
        results['gcp_cpu'] = self.create_gcp_cpu_anomaly()
        print()
        
        # 2. Create dashboard anomaly data
        print("2️⃣ CREATING DASHBOARD ANOMALY DATA...")
        results['dashboard'] = self.create_dashboard_anomaly_data()
        print()
        
        # 3. Log to GCP Cloud Logging
        print("3️⃣ LOGGING TO GCP CLOUD LOGGING...")
        results['gcp_logging'] = self.log_anomaly_to_gcp("HIGH_CPU_DEMONSTRATION", "CRITICAL")
        print()
        
        # 4. Send email/SMS alerts
        print("4️⃣ SENDING ANOMALY ALERTS...")
        results['alerts'] = self.send_anomaly_alert("HIGH_CPU_DEMONSTRATION")
        print()
        
        # 5. Monitor for results
        print("5️⃣ MONITORING RESULTS...")
        self.monitor_anomaly_results()
        
        # Summary
        print("🎉 ANOMALY CREATION COMPLETE!")
        print("=" * 60)
        success_count = sum(results.values())
        total_count = len(results)
        
        print(f"✅ Successfully created: {success_count}/{total_count} anomaly components")
        
        if results.get('gcp_cpu'):
            print("🔥 GCP Instance: High CPU load active")
        if results.get('dashboard'):
            print("📊 Dashboard: Anomaly data generated")
        if results.get('gcp_logging'):
            print("📝 GCP Logging: Event logged")
        if results.get('alerts'):
            print("📧 Alerts: Notifications sent")
        
        print()
        print("🎯 WHERE TO SEE ANOMALIES:")
        print("━" * 40)
        print("📊 Dashboard: http://localhost:8051")
        print("☁️  GCP Console: https://console.cloud.google.com/monitoring")
        print("🖥️  Instance Monitoring: Compute Engine → VM instances")
        print("📧 Email: Check inbox for alert notifications")
        print("📱 SMS: Check phone for text alerts")
        print()
        print("⏱️  EXPECTED TIMELINE:")
        print("• Now: Dashboard shows anomaly data")
        print("• 2-3 min: GCP alerts trigger (50% threshold)")
        print("• 5-6 min: High CPU alerts trigger (80% threshold)")
        print("• Immediately: Email/SMS notifications")
        
        return results
    
    def monitor_anomaly_results(self):
        """Monitor and display current status"""
        print("👀 CURRENT SYSTEM STATUS:")
        print("─" * 30)
        
        # Check dashboard
        try:
            import requests
            response = requests.get('http://localhost:8051', timeout=5)
            print(f"📊 Dashboard: HTTP {response.status_code} ({'✅ Active' if response.status_code == 200 else '❌ Issue'})")
        except:
            print("📊 Dashboard: ❌ Not accessible")
        
        # Check GCP instances
        try:
            result = subprocess.run([
                "gcloud", "compute", "instances", "list",
                "--project", self.project_id,
                "--filter", f"name={self.instance_name}",
                "--format", "value(status)"
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                status = result.stdout.strip()
                print(f"🖥️  Instance: {status} ({'✅ Running' if status == 'RUNNING' else '⚠️ Check status'})")
            else:
                print("🖥️  Instance: ❌ Status check failed")
        except:
            print("🖥️  Instance: ⏱️ Checking...")
        
        # Check alert policies
        try:
            result = subprocess.run([
                "gcloud", "alpha", "monitoring", "policies", "list",
                "--project", self.project_id,
                "--format", "value(displayName)"
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                policies = result.stdout.strip().split('\n')
                active_policies = [p for p in policies if p]
                print(f"🚨 Alert Policies: {len(active_policies)} active")
            else:
                print("🚨 Alert Policies: ❌ Check failed")
        except:
            print("🚨 Alert Policies: ⏱️ Checking...")

def main():
    print("🎯 LIVE ANOMALY CREATOR FOR DASHBOARD AND GCP")
    print("=" * 60)
    print("This will create anomalies visible in:")
    print("• 📊 Your threat detection dashboard")
    print("• ☁️  Google Cloud Platform monitoring")
    print("• 📧 Email and SMS notifications")
    print("• 📝 GCP Cloud Logging")
    print()
    
    creator = LiveAnomalyCreator()
    
    # Create comprehensive anomaly
    results = creator.create_comprehensive_anomaly()
    
    print()
    print("🎓 PERFECT FOR FINAL YEAR PROJECT DEMONSTRATION!")
    print("This shows real-time threat detection across multiple platforms")

if __name__ == "__main__":
    main()
