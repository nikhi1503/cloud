#!/usr/bin/env python3
"""
GCP Alert Policy Creator for Different Anomaly Types
Creates specific alert policies in GCP Cloud Monitoring for threat detection
"""

import os
from datetime import datetime
from dotenv import load_dotenv
from google.cloud import monitoring_v3
from google.protobuf import duration_pb2

# Load environment variables
load_dotenv()

class GCPAnomalyAlertPolicyManager:
    """Creates and manages GCP alert policies for different anomaly types"""
    
    def __init__(self):
        self.project_id = os.getenv('GCP_PROJECT_ID')
        if not self.project_id:
            raise ValueError("GCP_PROJECT_ID must be set in .env file")
        
        self.alert_email = os.getenv('ALERT_EMAIL')
        if not self.alert_email:
            raise ValueError("ALERT_EMAIL must be set in .env file")
            
        self.monitoring_client = monitoring_v3.AlertPolicyServiceClient()
        self.notification_client = monitoring_v3.NotificationChannelServiceClient()
        self.project_name = f"projects/{self.project_id}"
        
        print(f"🌐 Initializing GCP Alert Policies for project: {self.project_id}")
        print(f"📧 Alert notifications will be sent to: {self.alert_email}")
    
    def create_email_notification_channel(self):
        """Create email notification channel for alerts"""
        print("\n📧 Creating Email Notification Channel...")
        
        notification_channel = monitoring_v3.NotificationChannel(
            type_="email",
            display_name="Threat Detection Email Channel",
            description="Email notifications for threat detection anomalies",
            labels={"email_address": self.alert_email},
            enabled=True
        )
        
        try:
            channel = self.notification_client.create_notification_channel(
                name=self.project_name, 
                notification_channel=notification_channel
            )
            print(f"✅ Email notification channel created: {channel.name}")
            return channel.name
        except Exception as e:
            print(f"❌ Failed to create email notification channel: {e}")
            # Try to find existing channel
            try:
                channels = self.notification_client.list_notification_channels(name=self.project_name)
                for channel in channels:
                    if (channel.type_ == "email" and 
                        channel.labels.get("email_address") == self.alert_email):
                        print(f"📧 Using existing email channel: {channel.name}")
                        return channel.name
            except:
                pass
            return None
    
    def create_ddos_attack_alert_policy(self, notification_channels):
        """Create alert policy specifically for DDoS attacks"""
        print("\n🔥 Creating DDoS Attack Alert Policy...")
        
        alert_policy = monitoring_v3.AlertPolicy(
            display_name="[CRITICAL] DDoS Attack Detection",
            documentation=monitoring_v3.AlertPolicy.Documentation(
                content="""
# DDoS Attack Alert Policy

This alert triggers when DDoS attacks are detected in the cloud environment.

## Detection Criteria:
- High network traffic patterns (> 80% utilization)
- Sustained attack duration
- Critical severity level

## Immediate Actions Required:
1. Enable DDoS protection services
2. Scale up infrastructure capacity
3. Block suspicious IP addresses
4. Monitor network traffic patterns
5. Contact security team immediately

**This is a CRITICAL security alert requiring immediate attention.**
                """,
                mime_type="text/markdown"
            ),
            conditions=[
                monitoring_v3.AlertPolicy.Condition(
                    display_name="DDoS Attack Count Threshold",
                    condition_threshold=monitoring_v3.AlertPolicy.Condition.MetricThreshold(
                        filter='metric.type="custom.googleapis.com/threat_detection/ddos_attack_count"',
                        comparison=monitoring_v3.ComparisonType.COMPARISON_GT,
                        threshold_value=1.0,  # Alert on ANY DDoS attack
                        duration=duration_pb2.Duration(seconds=60),  # 1 minute
                        aggregations=[
                            monitoring_v3.Aggregation(
                                alignment_period=duration_pb2.Duration(seconds=60),
                                per_series_aligner=monitoring_v3.Aggregation.Aligner.ALIGN_RATE,
                                cross_series_reducer=monitoring_v3.Aggregation.Reducer.REDUCE_SUM
                            )
                        ]
                    )
                )
            ],
            notification_channels=notification_channels,
            alert_strategy=monitoring_v3.AlertPolicy.AlertStrategy(
                auto_close=duration_pb2.Duration(seconds=1800)  # Auto-close after 30 minutes
            ),
            enabled=True
        )
        
        return self._create_alert_policy(alert_policy, "DDoS Attack")
    
    def create_brute_force_alert_policy(self, notification_channels):
        """Create alert policy specifically for Brute Force attacks"""
        print("\n🔐 Creating Brute Force Attack Alert Policy...")
        
        alert_policy = monitoring_v3.AlertPolicy(
            display_name="[HIGH] Brute Force Attack Detection",
            documentation=monitoring_v3.AlertPolicy.Documentation(
                content="""
# Brute Force Attack Alert Policy

This alert triggers when brute force authentication attacks are detected.

## Detection Criteria:
- Excessive login attempts (> 20 attempts)
- Sustained attack patterns
- High severity level

## Immediate Actions Required:
1. Enable account lockout policies
2. Implement CAPTCHA verification
3. Review authentication logs
4. Block suspicious IP addresses
5. Enable multi-factor authentication

**This is a HIGH priority security alert.**
                """,
                mime_type="text/markdown"
            ),
            conditions=[
                monitoring_v3.AlertPolicy.Condition(
                    display_name="Brute Force Attack Count Threshold",
                    condition_threshold=monitoring_v3.AlertPolicy.Condition.MetricThreshold(
                        filter='metric.type="custom.googleapis.com/threat_detection/brute_force_attack_count"',
                        comparison=monitoring_v3.ComparisonType.COMPARISON_GT,
                        threshold_value=2.0,  # Alert if > 2 brute force attacks
                        duration=duration_pb2.Duration(seconds=300),  # 5 minutes
                        aggregations=[
                            monitoring_v3.Aggregation(
                                alignment_period=duration_pb2.Duration(seconds=300),
                                per_series_aligner=monitoring_v3.Aggregation.Aligner.ALIGN_RATE,
                                cross_series_reducer=monitoring_v3.Aggregation.Reducer.REDUCE_SUM
                            )
                        ]
                    )
                )
            ],
            notification_channels=notification_channels,
            alert_strategy=monitoring_v3.AlertPolicy.AlertStrategy(
                auto_close=duration_pb2.Duration(seconds=3600)  # Auto-close after 1 hour
            ),
            enabled=True
        )
        
        return self._create_alert_policy(alert_policy, "Brute Force Attack")
    
    def create_resource_exhaustion_alert_policy(self, notification_channels):
        """Create alert policy specifically for Resource Exhaustion attacks"""
        print("\n💻 Creating Resource Exhaustion Alert Policy...")
        
        alert_policy = monitoring_v3.AlertPolicy(
            display_name="[MEDIUM] Resource Exhaustion Detection",
            documentation=monitoring_v3.AlertPolicy.Documentation(
                content="""
# Resource Exhaustion Alert Policy

This alert triggers when resource exhaustion attacks are detected.

## Detection Criteria:
- High CPU usage (> 70%)
- Sustained resource consumption
- Medium severity level

## Recommended Actions:
1. Monitor system resource usage
2. Scale up server resources
3. Identify resource-intensive processes
4. Implement resource limits
5. Check for denial-of-service patterns

**This is a MEDIUM priority system alert.**
                """,
                mime_type="text/markdown"
            ),
            conditions=[
                monitoring_v3.AlertPolicy.Condition(
                    display_name="Resource Exhaustion Count Threshold",
                    condition_threshold=monitoring_v3.AlertPolicy.Condition.MetricThreshold(
                        filter='metric.type="custom.googleapis.com/threat_detection/resource_exhaustion_count"',
                        comparison=monitoring_v3.ComparisonType.COMPARISON_GT,
                        threshold_value=3.0,  # Alert if > 3 resource exhaustion events
                        duration=duration_pb2.Duration(seconds=600),  # 10 minutes
                        aggregations=[
                            monitoring_v3.Aggregation(
                                alignment_period=duration_pb2.Duration(seconds=300),
                                per_series_aligner=monitoring_v3.Aggregation.Aligner.ALIGN_RATE,
                                cross_series_reducer=monitoring_v3.Aggregation.Reducer.REDUCE_SUM
                            )
                        ]
                    )
                )
            ],
            notification_channels=notification_channels,
            alert_strategy=monitoring_v3.AlertPolicy.AlertStrategy(
                auto_close=duration_pb2.Duration(seconds=7200)  # Auto-close after 2 hours
            ),
            enabled=True
        )
        
        return self._create_alert_policy(alert_policy, "Resource Exhaustion")
    
    def create_temporal_anomaly_alert_policy(self, notification_channels):
        """Create alert policy specifically for Temporal anomalies"""
        print("\n⏰ Creating Temporal Anomaly Alert Policy...")
        
        alert_policy = monitoring_v3.AlertPolicy(
            display_name="[LOW] Temporal Anomaly Detection",
            documentation=monitoring_v3.AlertPolicy.Documentation(
                content="""
# Temporal Anomaly Alert Policy

This alert triggers when unusual time-based activities are detected.

## Detection Criteria:
- Off-hours activities (before 8 AM, after 6 PM)
- Weekend activities
- Low severity level

## Review Actions:
1. Review off-hours system access
2. Check for scheduled maintenance
3. Verify authorized personnel activity
4. Monitor for pattern changes
5. Validate legitimate business activities

**This is a LOW priority informational alert.**
                """,
                mime_type="text/markdown"
            ),
            conditions=[
                monitoring_v3.AlertPolicy.Condition(
                    display_name="Temporal Anomaly Count Threshold",
                    condition_threshold=monitoring_v3.AlertPolicy.Condition.MetricThreshold(
                        filter='metric.type="custom.googleapis.com/threat_detection/temporal_anomaly_count"',
                        comparison=monitoring_v3.ComparisonType.COMPARISON_GT,
                        threshold_value=10.0,  # Alert if > 10 temporal anomalies
                        duration=duration_pb2.Duration(seconds=1800),  # 30 minutes
                        aggregations=[
                            monitoring_v3.Aggregation(
                                alignment_period=duration_pb2.Duration(seconds=600),
                                per_series_aligner=monitoring_v3.Aggregation.Aligner.ALIGN_RATE,
                                cross_series_reducer=monitoring_v3.Aggregation.Reducer.REDUCE_SUM
                            )
                        ]
                    )
                )
            ],
            notification_channels=notification_channels,
            alert_strategy=monitoring_v3.AlertPolicy.AlertStrategy(
                auto_close=duration_pb2.Duration(seconds=14400)  # Auto-close after 4 hours
            ),
            enabled=True
        )
        
        return self._create_alert_policy(alert_policy, "Temporal Anomaly")
    
    def create_ml_anomaly_alert_policy(self, notification_channels):
        """Create alert policy specifically for ML-detected anomalies"""
        print("\n🤖 Creating ML Anomaly Alert Policy...")
        
        alert_policy = monitoring_v3.AlertPolicy(
            display_name="[MEDIUM] ML Anomaly Detection",
            documentation=monitoring_v3.AlertPolicy.Documentation(
                content="""
# Machine Learning Anomaly Alert Policy

This alert triggers when multi-dimensional ML algorithms detect complex anomalies.

## Detection Criteria:
- Multi-dimensional pattern analysis
- Complex attack vectors
- Medium severity level

## Analysis Actions:
1. Review multi-dimensional patterns
2. Analyze feature correlations
3. Check for complex attack vectors
4. Validate ML model predictions
5. Investigate unknown threat patterns

**This is a MEDIUM priority analytical alert.**
                """,
                mime_type="text/markdown"
            ),
            conditions=[
                monitoring_v3.AlertPolicy.Condition(
                    display_name="ML Anomaly Count Threshold",
                    condition_threshold=monitoring_v3.AlertPolicy.Condition.MetricThreshold(
                        filter='metric.type="custom.googleapis.com/threat_detection/ml_anomaly_count"',
                        comparison=monitoring_v3.ComparisonType.COMPARISON_GT,
                        threshold_value=5.0,  # Alert if > 5 ML anomalies
                        duration=duration_pb2.Duration(seconds=900),  # 15 minutes
                        aggregations=[
                            monitoring_v3.Aggregation(
                                alignment_period=duration_pb2.Duration(seconds=300),
                                per_series_aligner=monitoring_v3.Aggregation.Aligner.ALIGN_RATE,
                                cross_series_reducer=monitoring_v3.Aggregation.Reducer.REDUCE_SUM
                            )
                        ]
                    )
                )
            ],
            notification_channels=notification_channels,
            alert_strategy=monitoring_v3.AlertPolicy.AlertStrategy(
                auto_close=duration_pb2.Duration(seconds=10800)  # Auto-close after 3 hours
            ),
            enabled=True
        )
        
        return self._create_alert_policy(alert_policy, "ML Anomaly")
    
    def _create_alert_policy(self, alert_policy, policy_type):
        """Helper method to create alert policy in GCP"""
        try:
            policy = self.monitoring_client.create_alert_policy(
                name=self.project_name, 
                alert_policy=alert_policy
            )
            print(f"✅ Successfully created {policy_type} alert policy")
            print(f"   Policy Name: {policy.name}")
            print(f"   Display Name: {policy.display_name}")
            print(f"   Severity: {policy.severity}")
            return policy
        except Exception as e:
            print(f"❌ Failed to create {policy_type} alert policy: {e}")
            return None
    
    def list_existing_alert_policies(self):
        """List all existing alert policies in the project"""
        print("\n📋 Listing Existing Alert Policies...")
        print("=" * 60)
        
        try:
            policies = self.monitoring_client.list_alert_policies(name=self.project_name)
            policy_count = 0
            
            for policy in policies:
                policy_count += 1
                status = "✅ ENABLED" if policy.enabled else "❌ DISABLED"
                severity = policy.severity.name if policy.severity else "UNSPECIFIED"
                
                print(f"\n📌 Policy #{policy_count}:")
                print(f"   Name: {policy.display_name}")
                print(f"   Status: {status}")
                print(f"   Severity: {severity}")
                print(f"   Conditions: {len(policy.conditions)}")
                print(f"   Notifications: {len(policy.notification_channels)}")
                
            if policy_count == 0:
                print("   No alert policies found.")
            else:
                print(f"\nTotal policies: {policy_count}")
                
        except Exception as e:
            print(f"❌ Failed to list alert policies: {e}")
    
    def create_all_anomaly_alert_policies(self):
        """Create all alert policies for different anomaly types"""
        print("🚨 CREATING GCP ALERT POLICIES FOR ALL ANOMALY TYPES")
        print("=" * 70)
        print(f"📅 Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🌐 Project: {self.project_id}")
        print(f"📧 Email: {self.alert_email}")
        
        # Create notification channel
        notification_channels = []
        email_channel = self.create_email_notification_channel()
        if email_channel:
            notification_channels.append(email_channel)
        
        # Create all alert policies
        print("\n🔧 Creating Alert Policies...")
        policies = []
        
        policies.append(self.create_ddos_attack_alert_policy(notification_channels))
        policies.append(self.create_brute_force_alert_policy(notification_channels))
        policies.append(self.create_resource_exhaustion_alert_policy(notification_channels))
        policies.append(self.create_temporal_anomaly_alert_policy(notification_channels))
        policies.append(self.create_ml_anomaly_alert_policy(notification_channels))
        
        # Count successful policies
        successful_policies = [p for p in policies if p is not None]
        
        print(f"\n📊 ALERT POLICY CREATION SUMMARY:")
        print("=" * 50)
        print(f"✅ Successfully created: {len(successful_policies)}/5 policies")
        print(f"❌ Failed: {5 - len(successful_policies)}/5 policies")
        
        if len(successful_policies) >= 4:
            print("\n🎉 Alert policies successfully created!")
            print("\n🛡️ Your GCP project will now automatically monitor and alert on:")
            print("   🔥 DDoS Attacks (CRITICAL - Immediate alert)")
            print("   🔐 Brute Force Attacks (HIGH - 5 minute window)")
            print("   💻 Resource Exhaustion (MEDIUM - 10 minute window)")
            print("   ⏰ Temporal Anomalies (LOW - 30 minute window)")
            print("   🤖 ML Anomalies (MEDIUM - 15 minute window)")
            
            print(f"\n📧 All alerts will be sent to: {self.alert_email}")
            print("🌐 Check GCP Console > Monitoring > Alerting to view policies")
        else:
            print("\n⚠️ Some policies failed to create.")
            print("Check your GCP permissions and try again.")
        
        return successful_policies

def main():
    """Main function to create GCP alert policies"""
    try:
        print("🚀 GCP ANOMALY ALERT POLICY CREATOR")
        print("=" * 50)
        
        # Initialize the alert policy manager
        manager = GCPAnomalyAlertPolicyManager()
        
        # List existing policies first
        manager.list_existing_alert_policies()
        
        # Ask user if they want to create new policies
        print("\n❓ Do you want to create new alert policies for anomaly detection?")
        response = input("Enter 'yes' to proceed or 'no' to cancel: ").lower().strip()
        
        if response in ['yes', 'y', '1']:
            # Create all alert policies
            policies = manager.create_all_anomaly_alert_policies()
            
            # List policies again to show the new ones
            print("\n" + "="*70)
            manager.list_existing_alert_policies()
            
        else:
            print("❌ Alert policy creation cancelled.")
        
    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
        print("Please check your .env file.")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        print("Please check your GCP credentials and permissions.")

if __name__ == "__main__":
    main()
