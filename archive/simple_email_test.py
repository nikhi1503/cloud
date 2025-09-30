#!/usr/bin/env python3
"""
Simple Email Test
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("Testing Email Configuration...")
print(f"SENDER_EMAIL: {os.getenv('SENDER_EMAIL')}")
print(f"ALERT_EMAIL: {os.getenv('ALERT_EMAIL')}")
print(f"Password configured: {'Yes' if os.getenv('SENDER_PASSWORD') else 'No'}")

# Test email notifications import
try:
    from email_notifications import ThreatAlertEmailer
    print("✅ Email notifications imported successfully")
    
    emailer = ThreatAlertEmailer()
    print("✅ ThreatAlertEmailer created successfully")
    print(f"Configured to send from: {emailer.sender_email}")
    print(f"Configured to send to: {emailer.alert_email}")
    
except Exception as e:
    print(f"❌ Error: {e}")

# Test login security
try:
    from auth.login_security import LoginSecurityMonitor
    print("✅ Login security imported successfully")
    
    monitor = LoginSecurityMonitor()
    print("✅ LoginSecurityMonitor created successfully")
    print(f"Email system available: {'Yes' if monitor.emailer else 'No'}")
    
except Exception as e:
    print(f"❌ Login security error: {e}")
