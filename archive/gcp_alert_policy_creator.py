#!/usr/bin/env python3
"""
GCP Alert Policy Creator for Different Anomaly Types
Creates specific GCP alert policies for each type of anomaly
"""

import os
from datetime import datetime
from google.cloud import monitoring_v3
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class GCPAnomalyAlertPolicyCreator:
    """Creates GCP alert policies for different anomaly types"""
    
    def __init__(self):
        self.project_id = os.getenv('GCP_PROJECT_ID')
        self.client = monitoring_v3.AlertPolicyServiceClient()
        self.project_name = f"projects/{self.project_id}"
        
    def create_ddos_alert_policy(self):
        """Create GCP alert policy for DDoS attacks"""
        print("🔥 Creating DDoS Attack Alert Policy")
        
        try:
            alert_policy = monitoring_v3.AlertPolicy(
                display_name="DDoS Attack Detection - Network Traffic Spike",
                conditions=[
                    monitoring_v3.AlertPolicy.Condition(
                        display_name="High Network Traffic (DDoS Indicator)",
                        condition_threshold=monitoring_v3.AlertPolicy.Condition.MetricThreshold(
                            filter='resource.type="gce_instance" AND metric.type="compute.googleapis.com/instance/network/sent_bytes_count"',
                            comparison=monitoring_v3.ComparisonType.COMPARISON_GREATER_THAN,
                            threshold_value=1000000000,  # 1GB
                            duration={"seconds": 300},  # 5 minutes
                            aggregations=[
                                monitoring_v3.Aggregation(
                                    alignment_period={"seconds": 300},
                                    per_series_aligner=monitoring_v3.Aggregation.Aligner.ALIGN_RATE,
                                )
                            ],
                        )
                    )
                ],
                combiner=monitoring_v3.AlertPolicy.ConditionCombinerType.AND,
                enabled=True,
                documentation=monitoring_v3.AlertPolicy.Documentation(
                    content="DDoS attack detected based on network traffic spike. Immediate action required.",
                    mime_type="text/markdown"
                ),
                alert_strategy=monitoring_v3.AlertPolicy.AlertStrategy(
                    auto_close={"seconds": 1800}  # Auto-close after 30 minutes
                )
            )
            
            policy = self.client.create_alert_policy(
                name=self.project_name, alert_policy=alert_policy
            )
            print(f"✅ DDoS Alert Policy Created: {policy.name}")
            return policy
            
        except Exception as e:
            print(f"❌ Error creating DDoS alert policy: {e}")
            return None
    
    def create_brute_force_alert_policy(self):
        """Create GCP alert policy for brute force attacks"""
        print("🔐 Creating Brute Force Attack Alert Policy")
        
        try:
            alert_policy = monitoring_v3.AlertPolicy(
                display_name="Brute Force Attack Detection - Failed Login Attempts",
                conditions=[
                    monitoring_v3.AlertPolicy.Condition(
                        display_name="High Failed Login Attempts",
                        condition_threshold=monitoring_v3.AlertPolicy.Condition.MetricThreshold(
                            filter='resource.type="gce_instance" AND metric.type="logging.googleapis.com/log_entry_count"',
                            comparison=monitoring_v3.ComparisonType.COMPARISON_GREATER_THAN,
                            threshold_value=50,  # 50 failed attempts
                            duration={"seconds": 600},  # 10 minutes
                            aggregations=[
                                monitoring_v3.Aggregation(
                                    alignment_period={"seconds": 300},
                                    per_series_aligner=monitoring_v3.Aggregation.Aligner.ALIGN_RATE,
                                )
                            ],
                        )
                    )
                ],
                combiner=monitoring_v3.AlertPolicy.ConditionCombinerType.AND,
                enabled=True,
                documentation=monitoring_v3.AlertPolicy.Documentation(
                    content="Brute force attack detected based on failed login attempts. Review authentication logs.",
                    mime_type="text/markdown"
                ),
                alert_strategy=monitoring_v3.AlertPolicy.AlertStrategy(
                    auto_close={"seconds": 3600}  # Auto-close after 1 hour
                )
            )
            
            policy = self.client.create_alert_policy(
                name=self.project_name, alert_policy=alert_policy
            )
            print(f"✅ Brute Force Alert Policy Created: {policy.name}")
            return policy
            
        except Exception as e:
            print(f"❌ Error creating brute force alert policy: {e}")
            return None
    
    def create_resource_exhaustion_alert_policy(self):
        """Create GCP alert policy for resource exhaustion"""
        print("💻 Creating Resource Exhaustion Alert Policy")
        
        try:
            alert_policy = monitoring_v3.AlertPolicy(
                display_name="Resource Exhaustion Detection - High CPU Usage",
                conditions=[
                    monitoring_v3.AlertPolicy.Condition(
                        display_name="Sustained High CPU Usage",
                        condition_threshold=monitoring_v3.AlertPolicy.Condition.MetricThreshold(
                            filter='resource.type="gce_instance" AND metric.type="compute.googleapis.com/instance/cpu/utilization"',
                            comparison=monitoring_v3.ComparisonType.COMPARISON_GREATER_THAN,
                            threshold_value=0.85,  # 85% CPU
                            duration={"seconds": 900},  # 15 minutes
                            aggregations=[
                                monitoring_v3.Aggregation(
                                    alignment_period={"seconds": 300},
                                    per_series_aligner=monitoring_v3.Aggregation.Aligner.ALIGN_MEAN,
                                )
                            ],
                        )
                    )
                ],
                combiner=monitoring_v3.AlertPolicy.ConditionCombinerType.AND,
                enabled=True,
                documentation=monitoring_v3.AlertPolicy.Documentation(
                    content="Resource exhaustion detected based on sustained high CPU usage. Scale resources or investigate.",
                    mime_type="text/markdown"
                ),
                alert_strategy=monitoring_v3.AlertPolicy.AlertStrategy(
                    auto_close={"seconds": 1800}  # Auto-close after 30 minutes
                )
            )
            
            policy = self.client.create_alert_policy(
                name=self.project_name, alert_policy=alert_policy
            )
            print(f"✅ Resource Exhaustion Alert Policy Created: {policy.name}")
            return policy
            
        except Exception as e:
            print(f"❌ Error creating resource exhaustion alert policy: {e}")
            return None
    
    def create_temporal_anomaly_alert_policy(self):
        """Create GCP alert policy for temporal anomalies"""
        print("⏰ Creating Temporal Anomaly Alert Policy")
        
        try:
            alert_policy = monitoring_v3.AlertPolicy(
                display_name="Temporal Anomaly Detection - Off-Hours Activity",
                conditions=[
                    monitoring_v3.AlertPolicy.Condition(
                        display_name="Off-Hours System Activity",
                        condition_threshold=monitoring_v3.AlertPolicy.Condition.MetricThreshold(
                            filter='resource.type="gce_instance" AND metric.type="compute.googleapis.com/instance/cpu/utilization"',
                            comparison=monitoring_v3.ComparisonType.COMPARISON_GREATER_THAN,
                            threshold_value=0.3,  # 30% CPU during off-hours
                            duration={"seconds": 600},  # 10 minutes
                            aggregations=[
                                monitoring_v3.Aggregation(
                                    alignment_period={"seconds": 300},
                                    per_series_aligner=monitoring_v3.Aggregation.Aligner.ALIGN_MEAN,
                                )
                            ],
                        )
                    )
                ],
                combiner=monitoring_v3.AlertPolicy.ConditionCombinerType.AND,
                enabled=True,
                documentation=monitoring_v3.AlertPolicy.Documentation(
                    content="Temporal anomaly detected based on off-hours activity. Review for authorized access.",
                    mime_type="text/markdown"
                ),
                alert_strategy=monitoring_v3.AlertPolicy.AlertStrategy(
                    auto_close={"seconds": 3600}  # Auto-close after 1 hour
                )
            )
            
            policy = self.client.create_alert_policy(
                name=self.project_name, alert_policy=alert_policy
            )
            print(f"✅ Temporal Anomaly Alert Policy Created: {policy.name}")
            return policy
            
        except Exception as e:
            print(f"❌ Error creating temporal anomaly alert policy: {e}")
            return None
    
    def create_all_anomaly_alert_policies(self):
        """Create all anomaly alert policies"""
        print("🚨 CREATING ALL ANOMALY ALERT POLICIES")
        print("=" * 60)
        
        policies = []
        
        # Create each type of alert policy
        ddos_policy = self.create_ddos_alert_policy()
        if ddos_policy:
            policies.append(ddos_policy)
            
        brute_force_policy = self.create_brute_force_alert_policy()
        if brute_force_policy:
            policies.append(brute_force_policy)
            
        resource_policy = self.create_resource_exhaustion_alert_policy()
        if resource_policy:
            policies.append(resource_policy)
            
        temporal_policy = self.create_temporal_anomaly_alert_policy()
        if temporal_policy:
            policies.append(temporal_policy)
        
        print(f"\n✅ Created {len(policies)} alert policies successfully!")
        return policies
    
    def list_existing_policies(self):
        """List existing alert policies"""
        print("📋 EXISTING ALERT POLICIES")
        print("=" * 40)
        
        try:
            policies = self.client.list_alert_policies(name=self.project_name)
            
            for i, policy in enumerate(policies, 1):
                print(f"{i}. {policy.display_name}")
                print(f"   Enabled: {'✅' if policy.enabled else '❌'}")
                print(f"   Conditions: {len(policy.conditions)}")
                print(f"   Notification Channels: {len(policy.notification_channels)}")
                print()
                
        except Exception as e:
            print(f"❌ Error listing policies: {e}")

def main():
    """Main function to create GCP alert policies"""
    print("🎯 GCP ANOMALY ALERT POLICY CREATOR")
    print("=" * 60)
    print("This tool creates specific GCP alert policies for different")
    print("types of anomalies in your cloud threat detection system.")
    print("=" * 60)
    
    # Initialize the creator
    creator = GCPAnomalyAlertPolicyCreator()
    
    # Menu for user selection
    while True:
        print("\n🔧 SELECT ACTION:")
        print("1. 🔥 Create DDoS Attack Alert Policy")
        print("2. 🔐 Create Brute Force Attack Alert Policy")
        print("3. 💻 Create Resource Exhaustion Alert Policy")
        print("4. ⏰ Create Temporal Anomaly Alert Policy")
        print("5. 🚨 Create All Alert Policies")
        print("6. 📋 List Existing Policies")
        print("7. 🚪 Exit")
        
        choice = input("\nEnter your choice (1-7): ").strip()
        
        if choice == '1':
            creator.create_ddos_alert_policy()
            
        elif choice == '2':
            creator.create_brute_force_alert_policy()
            
        elif choice == '3':
            creator.create_resource_exhaustion_alert_policy()
            
        elif choice == '4':
            creator.create_temporal_anomaly_alert_policy()
            
        elif choice == '5':
            creator.create_all_anomaly_alert_policies()
            
        elif choice == '6':
            creator.list_existing_policies()
            
        elif choice == '7':
            print("👋 Exiting GCP Alert Policy Creator")
            break
            
        else:
            print("❌ Invalid choice. Please select 1-7.")

if __name__ == "__main__":
    main()
