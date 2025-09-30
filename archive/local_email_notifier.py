#!/usr/bin/env python3
"""
Local Email Notification Workaround
Creates local email notifications when SMTP is not available
"""

import json
import os
from datetime import datetime
from dotenv import load_dotenv

class LocalEmailNotifier:
    def __init__(self):
        """Initialize local email notification system"""
        load_dotenv()
        self.sender_email = os.getenv('SENDER_EMAIL')
        self.alert_email = os.getenv('ALERT_EMAIL')
        self.notifications_file = "local_email_notifications.json"
        self.enabled = True
        
    def send_login_security_alert(self, target_email, attacker_ip, attempt_count, max_attempts, time_window):
        """Send login security alert notification"""
        try:
            notification = {
                "type": "LOGIN_SECURITY_ALERT",
                "timestamp": datetime.now().isoformat(),
                "details": {
                    "target_email": target_email,
                    "attacker_ip": attacker_ip,
                    "failed_attempts": attempt_count,
                    "threshold": max_attempts,
                    "time_window_minutes": time_window // 60,
                    "detection_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                },
                "email_config": {
                    "from": self.sender_email,
                    "to": self.alert_email,
                    "subject": f"🚨 LOGIN SECURITY ALERT: {attempt_count} Failed Attempts on {target_email}"
                },
                "actions_taken": [
                    "Email address temporarily blocked",
                    "IP address blacklisted", 
                    "Security incident logged",
                    "GCP alert triggered",
                    "Local notification created"
                ]
            }
            
            # Save to local notifications file
            self._save_notification(notification)
            
            # Print alert to console
            print(f"🚨 LOCAL EMAIL ALERT CREATED!")
            print(f"   📧 Alert Type: Login Security")
            print(f"   🎯 Target: {target_email}")
            print(f"   🌐 Attacker IP: {attacker_ip}")
            print(f"   🔢 Failed Attempts: {attempt_count}/{max_attempts}")
            print(f"   📨 Would send to: {self.alert_email}")
            print(f"   💾 Notification saved to: {self.notifications_file}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error creating local email notification: {e}")
            return False
    
    def send_ddos_alert(self, max_network_traffic, max_cpu_usage, attack_duration, timestamp):
        """Send DDoS attack alert notification"""
        try:
            notification = {
                "type": "DDOS_ALERT",
                "timestamp": timestamp.isoformat(),
                "details": {
                    "max_network_traffic": max_network_traffic,
                    "max_cpu_usage": max_cpu_usage,
                    "attack_duration": attack_duration,
                    "detection_time": timestamp.strftime('%Y-%m-%d %H:%M:%S')
                },
                "email_config": {
                    "from": self.sender_email,
                    "to": self.alert_email,
                    "subject": f"🚨 CRITICAL: DDoS Attack Detected - {timestamp.strftime('%Y-%m-%d %H:%M:%S')}"
                },
                "severity": "CRITICAL"
            }
            
            # Save to local notifications file
            self._save_notification(notification)
            
            # Print alert to console
            print(f"🚨 LOCAL EMAIL ALERT CREATED!")
            print(f"   📧 Alert Type: DDoS Attack")
            print(f"   📊 Network Traffic: {max_network_traffic}")
            print(f"   💻 CPU Usage: {max_cpu_usage}%")
            print(f"   📨 Would send to: {self.alert_email}")
            print(f"   💾 Notification saved to: {self.notifications_file}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error creating DDoS alert notification: {e}")
            return False
    
    def _save_notification(self, notification):
        """Save notification to local file"""
        try:
            notifications = []
            
            # Load existing notifications
            if os.path.exists(self.notifications_file):
                with open(self.notifications_file, 'r') as f:
                    notifications = json.load(f)
            
            # Add new notification
            notifications.append(notification)
            
            # Keep only the last 100 notifications
            if len(notifications) > 100:
                notifications = notifications[-100:]
            
            # Save back to file
            with open(self.notifications_file, 'w') as f:
                json.dump(notifications, f, indent=2)
                
        except Exception as e:
            print(f"❌ Error saving notification: {e}")
    
    def get_recent_notifications(self, limit=10):
        """Get recent notifications"""
        try:
            if os.path.exists(self.notifications_file):
                with open(self.notifications_file, 'r') as f:
                    notifications = json.load(f)
                return notifications[-limit:]
            return []
        except Exception as e:
            print(f"❌ Error reading notifications: {e}")
            return []
    
    def display_recent_alerts(self):
        """Display recent email alerts"""
        notifications = self.get_recent_notifications()
        
        if not notifications:
            print("📭 No recent email notifications")
            return
        
        print(f"📧 RECENT EMAIL NOTIFICATIONS ({len(notifications)} alerts)")
        print("=" * 60)
        
        for i, notif in enumerate(notifications, 1):
            print(f"\n{i}. {notif['type']} - {notif['timestamp']}")
            print(f"   📨 To: {notif['email_config']['to']}")
            print(f"   📝 Subject: {notif['email_config']['subject']}")
            
            if notif['type'] == 'LOGIN_SECURITY_ALERT':
                details = notif['details']
                print(f"   🎯 Target: {details['target_email']}")
                print(f"   🌐 IP: {details['attacker_ip']}")
                print(f"   🔢 Attempts: {details['failed_attempts']}/{details['threshold']}")
            
            elif notif['type'] == 'DDOS_ALERT':
                details = notif['details']
                print(f"   📊 Traffic: {details['max_network_traffic']}")
                print(f"   💻 CPU: {details['max_cpu_usage']}%")

if __name__ == "__main__":
    print("🧪 TESTING LOCAL EMAIL NOTIFICATION SYSTEM")
    print("=" * 60)
    
    notifier = LocalEmailNotifier()
    
    # Test login security alert
    print("\n🔐 Testing Login Security Alert...")
    notifier.send_login_security_alert(
        target_email="test@example.com",
        attacker_ip="192.168.1.100", 
        attempt_count=6,
        max_attempts=5,
        time_window=300
    )
    
    # Test DDoS alert  
    print("\n🚨 Testing DDoS Alert...")
    notifier.send_ddos_alert(
        max_network_traffic=1500,
        max_cpu_usage=95.5,
        attack_duration=300,
        timestamp=datetime.now()
    )
    
    # Display recent alerts
    print("\n📧 Recent Notifications:")
    notifier.display_recent_alerts()
    
    print("\n✅ Local email notification system is working!")
    print("📁 Check 'local_email_notifications.json' for all alerts")
