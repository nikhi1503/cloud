#!/usr/bin/env python3
"""
GCP Alert Policy Creator for Threat Detection System
Creates alert policies in GCP for different types of anomalies
"""

import os
from dotenv import load_dotenv
from google.cloud import monitoring_v3
from google.cloud import logging

# Load environment variables
load_dotenv()

class GCPAlertPolicyManager:
    """Manages GCP Alert Policies for different anomaly types"""
    
    def __init__(self):
        self.project_id = os.getenv('GCP_PROJECT_ID')
        if not self.project_id:
            raise ValueError("GCP_PROJECT_ID must be set in .env file")
        
        self.monitoring_client = monitoring_v3.AlertPolicyServiceClient()
        self.notification_client = monitoring_v3.NotificationChannelServiceClient()
        self.project_name = f"projects/{self.project_id}"
        
    def create_notification_channel(self, email_address):
        """Create email notification channel"""
        notification_channel = monitoring_v3.NotificationChannel(
            type_="email",
            display_name="Threat Detection Email Alerts",
            description="Email notifications for threat detection alerts",
            labels={"email_address": email_address},
            enabled=True
        )
        
        try:
            channel = self.notification_client.create_notification_channel(
                name=self.project_name, 
                notification_channel=notification_channel
            )
            print(f"✅ Created notification channel: {channel.name}")
            return channel.name
        except Exception as e:
            print(f"❌ Failed to create notification channel: {e}")
            return None
    
    def create_ddos_alert_policy(self, notification_channel):
        """Create alert policy for DDoS attacks"""
        alert_policy = monitoring_v3.AlertPolicy(
            display_name="DDoS Attack Detection",
            documentation=monitoring_v3.AlertPolicy.Documentation(
                content="Alert triggered when DDoS attack anomalies are detected",
                mime_type="text/markdown"
            ),
            conditions=[
                monitoring_v3.AlertPolicy.Condition(
                    display_name="DDoS Attack Count Threshold",
                    condition_threshold=monitoring_v3.AlertPolicy.Condition.MetricThreshold(
                        filter='metric.type="custom.googleapis.com/threat_detection/ddos_attack_count"',
                        comparison=monitoring_v3.ComparisonType.COMPARISON_GT,
                        threshold_value=2.0,  # Alert if more than 2 DDoS attacks in time window
                        duration={"seconds": 300},  # 5 minutes
                        aggregations=[
                            monitoring_v3.Aggregation(
                                alignment_period={"seconds": 300},
                                per_series_aligner=monitoring_v3.Aggregation.Aligner.ALIGN_RATE,
                                cross_series_reducer=monitoring_v3.Aggregation.Reducer.REDUCE_SUM
                            )
                        ]
                    )
                )
            ],
            notification_channels=[notification_channel] if notification_channel else [],
            alert_strategy=monitoring_v3.AlertPolicy.AlertStrategy(
                auto_close={"seconds": 1800}  # Auto-close after 30 minutes
            ),
            enabled=True
        )
        
        return self._create_policy(alert_policy, "DDoS Attack")
    
    def create_brute_force_alert_policy(self, notification_channel):
        """Create alert policy for Brute Force attacks"""
        alert_policy = monitoring_v3.AlertPolicy(
            display_name="Brute Force Attack Detection",
            documentation=monitoring_v3.AlertPolicy.Documentation(
                content="Alert triggered when brute force attack anomalies are detected",
                mime_type="text/markdown"
            ),
            conditions=[
                monitoring_v3.AlertPolicy.Condition(
                    display_name="Brute Force Attack Count Threshold",
                    condition_threshold=monitoring_v3.AlertPolicy.Condition.MetricThreshold(
                        filter='metric.type="custom.googleapis.com/threat_detection/brute_force_attack_count"',
                        comparison=monitoring_v3.ComparisonType.COMPARISON_GT,
                        threshold_value=3.0,  # Alert if more than 3 brute force attacks
                        duration={"seconds": 600},  # 10 minutes
                        aggregations=[
                            monitoring_v3.Aggregation(
                                alignment_period={"seconds": 300},
                                per_series_aligner=monitoring_v3.Aggregation.Aligner.ALIGN_RATE,
                                cross_series_reducer=monitoring_v3.Aggregation.Reducer.REDUCE_SUM
                            )
                        ]
                    )
                )
            ],
            notification_channels=[notification_channel] if notification_channel else [],
            alert_strategy=monitoring_v3.AlertPolicy.AlertStrategy(
                auto_close={"seconds": 1800}
            ),
            enabled=True
        )
        
        return self._create_policy(alert_policy, "Brute Force Attack")
    
    def create_resource_exhaustion_alert_policy(self, notification_channel):
        """Create alert policy for Resource Exhaustion attacks"""
        alert_policy = monitoring_v3.AlertPolicy(
            display_name="Resource Exhaustion Detection",
            documentation=monitoring_v3.AlertPolicy.Documentation(
                content="Alert triggered when resource exhaustion anomalies are detected",
                mime_type="text/markdown"
            ),
            conditions=[
                monitoring_v3.AlertPolicy.Condition(
                    display_name="Resource Exhaustion Count Threshold",
                    condition_threshold=monitoring_v3.AlertPolicy.Condition.MetricThreshold(
                        filter='metric.type="custom.googleapis.com/threat_detection/resource_exhaustion_count"',
                        comparison=monitoring_v3.ComparisonType.COMPARISON_GT,
                        threshold_value=5.0,  # Alert if more than 5 resource exhaustion events
                        duration={"seconds": 900},  # 15 minutes
                        aggregations=[
                            monitoring_v3.Aggregation(
                                alignment_period={"seconds": 300},
                                per_series_aligner=monitoring_v3.Aggregation.Aligner.ALIGN_RATE,
                                cross_series_reducer=monitoring_v3.Aggregation.Reducer.REDUCE_SUM
                            )
                        ]
                    )
                )
            ],
            notification_channels=[notification_channel] if notification_channel else [],
            alert_strategy=monitoring_v3.AlertPolicy.AlertStrategy(
                auto_close={"seconds": 3600}  # Auto-close after 1 hour
            ),
            enabled=True
        )
        
        return self._create_policy(alert_policy, "Resource Exhaustion")
    
    def create_temporal_anomaly_alert_policy(self, notification_channel):
        """Create alert policy for Temporal anomalies"""
        alert_policy = monitoring_v3.AlertPolicy(
            display_name="Temporal Anomaly Detection",
            documentation=monitoring_v3.AlertPolicy.Documentation(
                content="Alert triggered when temporal anomalies (off-hours activities) are detected",
                mime_type="text/markdown"
            ),
            conditions=[
                monitoring_v3.AlertPolicy.Condition(
                    display_name="Temporal Anomaly Count Threshold",
                    condition_threshold=monitoring_v3.AlertPolicy.Condition.MetricThreshold(
                        filter='metric.type="custom.googleapis.com/threat_detection/temporal_anomaly_count"',
                        comparison=monitoring_v3.ComparisonType.COMPARISON_GT,
                        threshold_value=10.0,  # Alert if more than 10 temporal anomalies
                        duration={"seconds": 1800},  # 30 minutes
                        aggregations=[
                            monitoring_v3.Aggregation(
                                alignment_period={"seconds": 600},
                                per_series_aligner=monitoring_v3.Aggregation.Aligner.ALIGN_RATE,
                                cross_series_reducer=monitoring_v3.Aggregation.Reducer.REDUCE_SUM
                            )
                        ]
                    )
                )
            ],
            notification_channels=[notification_channel] if notification_channel else [],
            alert_strategy=monitoring_v3.AlertPolicy.AlertStrategy(
                auto_close={"seconds": 7200}  # Auto-close after 2 hours
            ),
            enabled=True
        )
        
        return self._create_policy(alert_policy, "Temporal Anomaly")
    
    def _create_policy(self, alert_policy, policy_type):
        """Helper method to create alert policy"""
        try:
            policy = self.monitoring_client.create_alert_policy(
                name=self.project_name, 
                alert_policy=alert_policy
            )
            print(f"✅ Created {policy_type} alert policy: {policy.name}")
            return policy
        except Exception as e:
            print(f"❌ Failed to create {policy_type} alert policy: {e}")
            return None
    
    def list_existing_policies(self):
        """List all existing alert policies"""
        print("\n📋 Existing Alert Policies:")
        print("=" * 50)
        
        try:
            policies = self.monitoring_client.list_alert_policies(name=self.project_name)
            for policy in policies:
                print(f"📌 {policy.display_name}")
                print(f"   Status: {'✅ Enabled' if policy.enabled else '❌ Disabled'}")
                print(f"   Conditions: {len(policy.conditions)}")
                print(f"   Notifications: {len(policy.notification_channels)}")
                print()
        except Exception as e:
            print(f"❌ Failed to list policies: {e}")
    
    def setup_all_alert_policies(self, email_address):
        """Set up all alert policies for threat detection"""
        print("🚨 SETTING UP GCP ALERT POLICIES")
        print("=" * 50)
        print(f"Project: {self.project_id}")
        print(f"Email: {email_address}")
        print()
        
        # Create notification channel
        notification_channel = self.create_notification_channel(email_address)
        
        # Create all alert policies
        policies = []
        policies.append(self.create_ddos_alert_policy(notification_channel))
        policies.append(self.create_brute_force_alert_policy(notification_channel))
        policies.append(self.create_resource_exhaustion_alert_policy(notification_channel))
        policies.append(self.create_temporal_anomaly_alert_policy(notification_channel))
        
        successful_policies = [p for p in policies if p is not None]
        
        print(f"\n📊 ALERT POLICY SETUP RESULTS:")
        print("=" * 40)
        print(f"✅ Successfully created: {len(successful_policies)}/4 policies")
        print(f"❌ Failed: {4 - len(successful_policies)}/4 policies")
        
        if len(successful_policies) == 4:
            print("\n🎉 All alert policies created successfully!")
            print("Your GCP project will now automatically detect and alert on:")
            print("  🔥 DDoS Attacks (CRITICAL)")
            print("  🔐 Brute Force Attacks (HIGH)")
            print("  💻 Resource Exhaustion (MEDIUM)")
            print("  ⏰ Temporal Anomalies (LOW)")
        
        return successful_policies

def main():
    """Main function to set up GCP alert policies"""
    try:
        manager = GCPAlertPolicyManager()
        
        # Get email from environment
        alert_email = os.getenv('ALERT_EMAIL')
        if not alert_email:
            alert_email = input("Enter email address for alerts: ")
        
        # List existing policies first
        manager.list_existing_policies()
        
        # Set up new policies
        manager.setup_all_alert_policies(alert_email)
        
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        print("Please check your GCP credentials and permissions.")

if __name__ == "__main__":
    main()
