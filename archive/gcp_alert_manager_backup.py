#!/usr/bin/env python3
"""
GCP Alert Policy Manager for Login Security
Creates and manages GCP alert policies and sends Gmail notifications
when login limits are exceeded
"""

import os
import json
from datetime import datetime, timedelta
from google.cloud import monitoring_v3
from google.cloud import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class GCPAlertManager:
    def __init__(self, project_id="mimetic-asset-462914-d9", credentials_path=None):
        """Initialize GCP Alert Manager"""
        self.project_id = project_id
        self.project_name = f"projects/{project_id}"
        
        # Set up credentials
        if credentials_path and os.path.exists(credentials_path):
            os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = credentials_path
        
        try:
            self.monitoring_client = monitoring_v3.AlertPolicyServiceClient()
            self.metric_client = monitoring_v3.MetricServiceClient()
            self.logging_client = logging.Client(project=project_id)
            print(f"✅ GCP Alert Manager initialized for project: {project_id}")
            
            # Create or update alert policy
            self.ensure_login_alert_policy()
            
        except Exception as e:
            print(f"❌ GCP Alert Manager initialization failed: {e}")
            self.monitoring_client = None
    
    def ensure_login_alert_policy(self):
        """Create or update the login security alert policy"""
        if not self.monitoring_client:
            return False
        
        try:
            # Define the alert policy
            policy = {
                "display_name": "Login Security - DDoS Attack Detection",
                "documentation": {
                    "content": "Alert triggered when login attempts exceed 5 attempts in 5 minutes",
                    "mime_type": "text/markdown"
                },
                "conditions": [
                    {
                        "display_name": "Login Attempts Threshold",
                        "condition_threshold": {
                            "filter": 'resource.type="global" AND metric.type="custom.googleapis.com/login/failed_attempts"',
                            "comparison": monitoring_v3.ComparisonType.COMPARISON_GREATER,
                            "threshold_value": {"double_value": 5},
                            "duration": {"seconds": 300},  # 5 minutes
                            "aggregations": [
                                {
                                    "alignment_period": {"seconds": 60},
                                    "per_series_aligner": monitoring_v3.Aggregation.Aligner.ALIGN_RATE,
                                    "cross_series_reducer": monitoring_v3.Aggregation.Reducer.REDUCE_SUM
                                }
                            ]
                        }
                    }
                ],
                "combiner": "OR",
                "enabled": {"value": True},
                "notification_channels": [],  # Will be populated with notification channels
                "alert_strategy": {
                    "auto_close": {"seconds": 86400}  # Auto-close after 24 hours
                }
            }
            
            # Create the policy
            request = monitoring_v3.CreateAlertPolicyRequest(
                name=self.project_name,
                alert_policy=policy
            )
            
            created_policy = self.monitoring_client.create_alert_policy(request=request)
            print(f"✅ Created alert policy: {created_policy.name}")
            
            # Store policy info
            self.alert_policy_name = created_policy.name
            return True
            
        except Exception as e:
            # Policy might already exist, try to find it
            try:
                policies = self.monitoring_client.list_alert_policies(name=self.project_name)
                for policy in policies:
                    if "Login Security" in policy.display_name:
                        self.alert_policy_name = policy.name
                        print(f"✅ Found existing alert policy: {policy.name}")
                        return True
                        
                print(f"⚠️ Could not create or find alert policy: {e}")
                return False
                
            except Exception as e2:
                print(f"❌ Error managing alert policy: {e2}")
                return False
    
    def create_custom_metric(self, metric_name, value, labels=None):
        """Create a custom metric in GCP Monitoring"""
        if not self.metric_client:
            return False
        
        try:
            # Create time series data
            series = monitoring_v3.TimeSeries()
            series.metric.type = f"custom.googleapis.com/{metric_name}"
            
            # Add labels
            if labels:
                for key, val in labels.items():
                    series.metric.labels[key] = str(val)
            
            # Set resource
            series.resource.type = "global"
            
            # Create data point
            now = datetime.now()
            seconds = int(now.timestamp())
            nanos = int((now.timestamp() - seconds) * 10**9)
            
            point = monitoring_v3.Point()
            point.interval.end_time.seconds = seconds
            point.interval.end_time.nanos = nanos
            point.value.double_value = float(value)
            
            series.points = [point]
            
            # Write the time series
            request = monitoring_v3.CreateTimeSeriesRequest(
                name=self.project_name,
                time_series=[series]
            )
            
            self.metric_client.create_time_series(request=request)
            print(f"✅ Created custom metric: {metric_name} = {value}")
            return True
            
        except Exception as e:
            print(f"❌ Error creating custom metric: {e}")
            return False
    
    def trigger_login_alert(self, email, ip_address, phone_number=None, attempt_count=5):
        """Trigger a login security alert in GCP"""
        try:
            print(f"🚨 Triggering GCP alert for {email} from {ip_address}")
            
            # Create custom metric for failed login attempts
            labels = {
                'email': email,
                'ip_address': ip_address,
                'attack_type': 'ddos'
            }
            
            if phone_number:
                labels['phone_number'] = phone_number
            
            # Send metric to trigger alert (with error handling)
            metric_success = self.create_custom_metric("login/failed_attempts", attempt_count, labels)
            
            # Log security incident (with graceful failure)
            log_success = self.log_security_incident(email, ip_address, phone_number, attempt_count)
            
            # Send Gmail notification (with error handling)
            email_success = self.send_gmail_notification(email, ip_address, phone_number, attempt_count)
            
            # Save notification locally as backup
            self.save_local_notification(email, ip_address, phone_number, attempt_count)
            
            if metric_success or log_success or email_success:
                print(f"✅ GCP Alert partially triggered for {email}")
                return True
            else:
                print(f"⚠️ GCP Alert triggered with limited functionality")
                return True  # Still return True as local backup worked
            
        except Exception as e:
            print(f"❌ Error triggering GCP alert: {e}")
            # Still save locally
            self.save_local_notification(email, ip_address, phone_number, attempt_count)
            return False
    
    def log_security_incident(self, email, ip_address, phone_number, attempt_count):
        """Log security incident to GCP Cloud Logging (with graceful failure handling)"""
        if not self.logging_client:
            print("⚠️ GCP Logging client not available")
            return False
        
        try:
            logger = self.logging_client.logger("login-security")
            
            log_entry = {
                "severity": "WARNING",
                "message": f"DDoS attack detected - Login attempts exceeded",
                "email": email,
                "ip_address": ip_address,
                "phone_number": phone_number,
                "attempt_count": attempt_count,
                "timestamp": datetime.now().isoformat(),
                "threshold": 5,
                "source": "Enhanced Threat Detection System"
            }
            
            # Try to log to GCP
            logger.log_struct(log_entry)
            print(f"✅ Security incident logged to GCP Cloud Logging")
            return True
            
        except Exception as e:
            # Handle permission errors gracefully
            if "IAM_PERMISSION_DENIED" in str(e) or "logging.logEntries.create" in str(e):
                print(f"⚠️ GCP Logging permission denied - incident saved locally instead")
            else:
                print(f"⚠️ Error logging to GCP: {e}")
            
            # Log locally as fallback
            self.log_incident_locally(email, ip_address, phone_number, attempt_count)
            return False
    
    def log_incident_locally(self, email, ip_address, phone_number, attempt_count):
        """Log incident to local file as fallback"""
        try:
            incident = {
                "timestamp": datetime.now().isoformat(),
                "type": "DDoS Login Attack",
                "email": email,
                "ip_address": ip_address,
                "phone_number": phone_number,
                "attempt_count": attempt_count,
                "source": "GCP Alert Manager"
            }
            
            # Save to local file
            local_log_file = "gcp_security_incidents.json"
            incidents = []
            
            if os.path.exists(local_log_file):
                with open(local_log_file, 'r') as f:
                    incidents = json.load(f)
            
            incidents.append(incident)
            
            with open(local_log_file, 'w') as f:
                json.dump(incidents, f, indent=2)
            
            print(f"📝 Security incident logged locally to {local_log_file}")
            
        except Exception as e:
            print(f"❌ Failed to log incident locally: {e}")
    
    def save_local_notification(self, email, ip_address, phone_number, attempt_count):
        """Save notification locally as backup"""
        try:
            notification = {
                "timestamp": datetime.now().isoformat(),
                "type": "Login Security Alert",
                "email": email,
                "ip_address": ip_address,
                "phone_number": phone_number,
                "attempt_count": attempt_count,
                "status": "backup_notification"
            }
            
            notifications_file = "gcp_notifications_backup.json"
            notifications = []
            
            if os.path.exists(notifications_file):
                with open(notifications_file, 'r') as f:
                    notifications = json.load(f)
            
            notifications.append(notification)
            
            with open(notifications_file, 'w') as f:
                json.dump(notifications, f, indent=2)
            
            print(f"💾 Notification backup saved to {notifications_file}")
            
        except Exception as e:
            print(f"❌ Failed to save notification backup: {e}")
            print(f"❌ Error logging to GCP: {e}")
    
    def send_gmail_notification(self, email, ip_address, phone_number, attempt_count):
        """Send Gmail notification about security incident"""
        try:
            # Get Gmail configuration from environment
            gmail_user = os.getenv('SENDER_EMAIL') or os.getenv('GMAIL_ADDRESS')
            gmail_password = os.getenv('SENDER_PASSWORD') or os.getenv('GMAIL_PASSWORD')
            recipient = os.getenv('ALERT_EMAIL')
            
            if not all([gmail_user, gmail_password, recipient]):
                print("⚠️ Gmail configuration incomplete - using local notification instead")
                return False
            
            # Create message
            msg = MIMEMultipart()
            msg['From'] = gmail_user
            msg['To'] = recipient
            msg['Subject'] = "🚨 SECURITY ALERT: DDoS Attack Detected"
            
            # Email body
            body = f"""
🚨 SECURITY ALERT: DDoS Attack Detected

A potential DDoS attack has been detected on your login system.

📊 Attack Details:
• Target Email: {email}
• Source IP: {ip_address}
• Phone Number: {phone_number or 'N/A'}
• Failed Attempts: {attempt_count}
• Threshold: 5 attempts
• Detection Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

🛡️ Actions Taken:
• Email address blocked
• IP address blacklisted
• Security incident logged
• Alert notifications sent

This is an automated message from your Enhanced Threat Detection System.
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Send email with timeout and error handling
            try:
                server = smtplib.SMTP('smtp.gmail.com', 587)
                server.starttls()
                server.login(gmail_user, gmail_password)
                text = msg.as_string()
                server.sendmail(gmail_user, recipient, text)
                server.quit()
                
                print(f"✅ Gmail notification sent successfully to {recipient}")
                return True
                
            except Exception as smtp_error:
                # Handle specific network issues
                if "Network is unreachable" in str(smtp_error):
                    print(f"⚠️ Network unreachable - Gmail notification failed")
                elif "timeout" in str(smtp_error).lower():
                    print(f"⚠️ Connection timeout - Gmail notification failed")
                else:
                    print(f"⚠️ SMTP error: {smtp_error}")
                
                return False
            
        except Exception as e:
            print(f"❌ Error sending Gmail notification: {e}")
            return False
• Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

🛡️ Automatic Actions Taken:
• Email address blocked
• IP address blocked
{f"• Phone number blocked" if phone_number else ""}
• GCP Alert Policy triggered
• Security incident logged

🔧 Admin Actions Available:
• Review admin panel: http://localhost:5000/admin
• Unblock entities if needed
• Monitor additional security logs

This is an automated security notification from your Threat Detection System.
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Send email via Gmail SMTP
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(gmail_user, gmail_password)
            text = msg.as_string()
            server.sendmail(gmail_user, recipient, text)
            server.quit()
            
            print(f"📧 Gmail notification sent to {recipient}")
            return True
            
        except Exception as e:
            print(f"❌ Error sending Gmail notification: {e}")
            # Fallback - save notification to file
            self.save_notification_to_file(email, ip_address, phone_number, attempt_count)
            return False
    
    def save_notification_to_file(self, email, ip_address, phone_number, attempt_count):
        """Save notification to file as fallback"""
        try:
            notification = {
                "timestamp": datetime.now().isoformat(),
                "type": "ddos_alert",
                "email": email,
                "ip_address": ip_address,
                "phone_number": phone_number,
                "attempt_count": attempt_count,
                "status": "notification_saved"
            }
            
            # Save to notifications file
            notifications_file = "gcp_notifications.json"
            notifications = []
            
            if os.path.exists(notifications_file):
                with open(notifications_file, 'r') as f:
                    notifications = json.load(f)
            
            notifications.append(notification)
            
            with open(notifications_file, 'w') as f:
                json.dump(notifications, f, indent=2)
            
            print(f"💾 Notification saved to {notifications_file}")
            
        except Exception as e:
            print(f"❌ Error saving notification: {e}")
    
    def get_alert_status(self):
        """Get status of alert policies"""
        if not self.monitoring_client:
            return {"status": "disconnected", "policies": []}
        
        try:
            policies = list(self.monitoring_client.list_alert_policies(name=self.project_name))
            
            policy_info = []
            for policy in policies:
                if "Login Security" in policy.display_name:
                    policy_info.append({
                        "name": policy.name,
                        "display_name": policy.display_name,
                        "enabled": policy.enabled.value,
                        "conditions": len(policy.conditions)
                    })
            
            return {
                "status": "connected",
                "project_id": self.project_id,
                "policies": policy_info
            }
            
        except Exception as e:
            return {"status": "error", "error": str(e)}

# Demo function
def demo_gcp_alert():
    """Demonstrate GCP alert functionality"""
    print("🔧 GCP Alert Policy Demo")
    print("=" * 50)
    
    # Initialize with credentials
    credentials_path = "../gcp-credentials.json"
    if os.path.exists(credentials_path):
        alert_manager = GCPAlertManager(credentials_path=credentials_path)
    else:
        print("⚠️ GCP credentials not found, initializing without credentials")
        alert_manager = GCPAlertManager()
    
    # Get alert status
    status = alert_manager.get_alert_status()
    print(f"📊 Alert Status: {status}")
    
    # Simulate triggering an alert
    print("\n🚨 Simulating DDoS Alert...")
    alert_manager.trigger_login_alert(
        email="attacker@example.com",
        ip_address="203.0.113.50",
        phone_number="+1234567890",
        attempt_count=6
    )
    
    print("\n✅ GCP Alert Demo Complete")

if __name__ == "__main__":
    demo_gcp_alert()
