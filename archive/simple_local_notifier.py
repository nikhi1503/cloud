#!/usr/bin/env python3
"""
Simple Local Email Notifier
Fallback notification system when email service is not available
"""

import json
import os
from datetime import datetime
from pathlib import Path

class SimpleLocalNotifier:
    def __init__(self, output_dir=None):
        """Initialize the local notifier"""
        if output_dir is None:
            output_dir = Path(__file__).parent
        self.output_dir = Path(output_dir)
        self.notifications_file = self.output_dir / 'local_notifications.json'
        
    def send_alert(self, alert_type, subject, content, recipient="admin@company.com"):
        """Send a local notification (save to file)"""
        try:
            notification = {
                'timestamp': datetime.now().isoformat(),
                'alert_type': alert_type,
                'subject': subject,
                'content': content,
                'recipient': recipient,
                'status': 'LOCAL_NOTIFICATION',
                'method': 'File System'
            }
            
            # Load existing notifications
            notifications = []
            if self.notifications_file.exists():
                with open(self.notifications_file, 'r') as f:
                    notifications = json.load(f)
            
            # Add new notification
            notifications.append(notification)
            
            # Save updated notifications
            with open(self.notifications_file, 'w') as f:
                json.dump(notifications, f, indent=2)
            
            # Also save as separate file for this alert
            alert_file = self.output_dir / f"alert_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(alert_file, 'w') as f:
                json.dump(notification, f, indent=2)
            
            print(f"📧 Local notification saved: {alert_file.name}")
            return True
            
        except Exception as e:
            print(f"❌ Local notification failed: {e}")
            return False
    
    def send_ddos_alert(self, max_network_traffic, max_cpu_usage, attack_duration, timestamp):
        """Send DDoS alert notification"""
        subject = f"🚨 CRITICAL: DDoS Attack Detected - CPU {max_cpu_usage:.1f}%"
        content = f"""
CRITICAL SYSTEM ALERT - DDoS Attack Detected

Attack Details:
- Maximum CPU Usage: {max_cpu_usage:.1f}%
- Network Traffic: {max_network_traffic} packets/sec
- Attack Duration: {attack_duration} seconds
- Detection Time: {timestamp.strftime('%Y-%m-%d %H:%M:%S')}

System Status: UNDER ATTACK
Recommended Action: Immediate investigation required

This is an automated alert from the threat detection system.
"""
        return self.send_alert("DDoS Attack", subject, content)
    
    def get_notifications(self, limit=10):
        """Get recent notifications"""
        try:
            if self.notifications_file.exists():
                with open(self.notifications_file, 'r') as f:
                    notifications = json.load(f)
                return notifications[-limit:] if len(notifications) > limit else notifications
            return []
        except Exception as e:
            print(f"❌ Error reading notifications: {e}")
            return []
    
    def clear_notifications(self):
        """Clear all notifications"""
        try:
            if self.notifications_file.exists():
                self.notifications_file.unlink()
            print("✅ Local notifications cleared")
            return True
        except Exception as e:
            print(f"❌ Error clearing notifications: {e}")
            return False

# Test function
def test_local_notifier():
    notifier = SimpleLocalNotifier()
    
    # Test basic alert
    success = notifier.send_alert(
        "Test Alert",
        "Test Subject",
        "This is a test notification content",
        "test@example.com"
    )
    
    if success:
        print("✅ Local notifier test successful")
        
        # Show recent notifications
        notifications = notifier.get_notifications(5)
        print(f"📧 Recent notifications: {len(notifications)}")
        
        for notif in notifications:
            print(f"   - {notif['timestamp']}: {notif['subject']}")
    else:
        print("❌ Local notifier test failed")

if __name__ == "__main__":
    test_local_notifier()
