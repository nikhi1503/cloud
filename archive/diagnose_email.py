#!/usr/bin/env python3
"""
Network and Email Diagnosis Tool
Diagnoses why emails aren't being sent and provides solutions
"""

import os
import sys
import socket
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_network_connectivity():
    """Test basic network connectivity"""
    print("🌐 NETWORK CONNECTIVITY TEST")
    print("=" * 40)
    
    # Test basic internet connectivity
    try:
        socket.create_connection(("8.8.8.8", 53), timeout=5)
        print("✅ Internet connectivity: WORKING")
    except Exception as e:
        print(f"❌ Internet connectivity: FAILED - {e}")
        return False
    
    # Test Gmail SMTP connectivity
    try:
        socket.create_connection(("smtp.gmail.com", 587), timeout=10)
        print("✅ Gmail SMTP (587): REACHABLE")
    except Exception as e:
        print(f"❌ Gmail SMTP (587): FAILED - {e}")
        try:
            socket.create_connection(("smtp.gmail.com", 25), timeout=10)
            print("✅ Gmail SMTP (25): REACHABLE (alternative)")
        except Exception as e2:
            print(f"❌ Gmail SMTP (25): FAILED - {e2}")
            return False
    
    return True

def test_email_configuration():
    """Test email configuration"""
    print("\n📧 EMAIL CONFIGURATION TEST")
    print("=" * 40)
    
    from dotenv import load_dotenv
    load_dotenv()
    
    sender_email = os.getenv('SENDER_EMAIL')
    sender_password = os.getenv('SENDER_PASSWORD')
    alert_email = os.getenv('ALERT_EMAIL')
    
    if not sender_email:
        print("❌ SENDER_EMAIL not configured in .env")
        return False
    if not sender_password:
        print("❌ SENDER_PASSWORD not configured in .env")
        return False
    if not alert_email:
        print("❌ ALERT_EMAIL not configured in .env")
        return False
        
    print(f"✅ Sender Email: {sender_email}")
    print(f"✅ Alert Email: {alert_email}")
    print(f"✅ Password: {'*' * len(sender_password) if sender_password else 'NOT SET'}")
    
    return True

def test_email_system_simple():
    """Test email system with simple SMTP"""
    print("\n📨 SIMPLE EMAIL TEST")
    print("=" * 40)
    
    try:
        import smtplib
        import ssl
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        from dotenv import load_dotenv
        
        load_dotenv()
        
        sender_email = os.getenv('SENDER_EMAIL')
        sender_password = os.getenv('SENDER_PASSWORD')
        alert_email = os.getenv('ALERT_EMAIL')
        
        print(f"📧 Attempting to send test email...")
        print(f"   From: {sender_email}")
        print(f"   To: {alert_email}")
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = alert_email
        msg['Subject'] = "TEST: Login Security System Email"
        
        body = f"""
TEST EMAIL - Login Security System

This is a test email sent at {datetime.now()}.

If you receive this email, your email notification system is working correctly!

Email Configuration:
- Sender: {sender_email}
- Recipient: {alert_email}
- Server: smtp.gmail.com:587

Best regards,
Enhanced Threat Detection System
        """
        
        msg.attach(MIMEText(body, 'plain'))
        
        # Send email
        context = ssl.create_default_context()
        
        print("📡 Connecting to Gmail SMTP server...")
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            print("🔐 Starting TLS encryption...")
            server.starttls(context=context)
            
            print("🔑 Logging in...")
            server.login(sender_email, sender_password)
            
            print("📤 Sending email...")
            server.send_message(msg)
            
        print("✅ TEST EMAIL SENT SUCCESSFULLY!")
        print("📧 Check your email inbox (and spam folder)!")
        return True
        
    except Exception as e:
        print(f"❌ Email test failed: {e}")
        return False

def test_login_security_integration():
    """Test login security email integration"""
    print("\n🔐 LOGIN SECURITY EMAIL INTEGRATION TEST")
    print("=" * 50)
    
    try:
        from auth.login_security import LoginSecurityMonitor
        
        print("✅ LoginSecurityMonitor imported successfully")
        
        monitor = LoginSecurityMonitor()
        print("✅ LoginSecurityMonitor initialized")
        
        if monitor.emailer:
            print("✅ Email system integrated")
            print(f"📧 Configured to send alerts to: {monitor.emailer.alert_email}")
        else:
            print("❌ Email system not available")
            return False
        
        # Test DDoS alert
        print("\n🎯 Testing DDoS alert email...")
        test_email = "test_attacker@malicious.com"
        test_ip = "192.168.1.999"
        
        try:
            monitor.send_ddos_alert(test_email, test_ip)
            print("✅ DDoS alert method executed (check for email)")
        except Exception as e:
            print(f"❌ DDoS alert failed: {e}")
            
        return True
        
    except Exception as e:
        print(f"❌ Login security integration test failed: {e}")
        return False

def provide_solutions():
    """Provide solutions for common email issues"""
    print("\n🔧 TROUBLESHOOTING SOLUTIONS")
    print("=" * 40)
    print("""
Common Email Issues and Solutions:

1. ❌ "Network is unreachable" Error:
   Solution: Check your internet connection
   Command: ping gmail.com

2. ❌ "Authentication failed" Error:
   Solution: Use App Password instead of regular password
   Steps: 
   - Go to Google Account settings
   - Enable 2-factor authentication
   - Generate App Password for email
   - Use App Password in .env file

3. ❌ "Connection timed out" Error:
   Solution: Check firewall/proxy settings
   Alternative: Try port 25 instead of 587

4. ❌ "SSL Certificate verification failed":
   Solution: Update certificates or use less secure apps
   Note: Enable "Less secure app access" in Gmail

5. ❌ Emails not received:
   Solution: Check spam folder, verify email addresses
   
6. ❌ "Permission denied" errors:
   Solution: Check Gmail account permissions
   
To fix your current issue:
1. Make sure you're using an App Password, not your regular Gmail password
2. Check that the .env file has the correct email settings
3. Try running this diagnosis script to identify the specific issue
    """)

def main():
    """Main diagnosis function"""
    print("🧪 EMAIL NOTIFICATION DIAGNOSIS TOOL")
    print("=" * 60)
    print(f"Timestamp: {datetime.now()}")
    print("=" * 60)
    
    # Run all tests
    network_ok = test_network_connectivity()
    config_ok = test_email_configuration()
    
    if network_ok and config_ok:
        email_ok = test_email_system_simple()
        if email_ok:
            integration_ok = test_login_security_integration()
        else:
            integration_ok = False
    else:
        email_ok = False
        integration_ok = False
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 DIAGNOSIS SUMMARY")
    print("=" * 60)
    print(f"🌐 Network Connectivity: {'✅ PASS' if network_ok else '❌ FAIL'}")
    print(f"⚙️ Email Configuration: {'✅ PASS' if config_ok else '❌ FAIL'}")
    print(f"📧 Email System Test: {'✅ PASS' if email_ok else '❌ FAIL'}")
    print(f"🔐 Login Security Integration: {'✅ PASS' if integration_ok else '❌ FAIL'}")
    
    if all([network_ok, config_ok, email_ok, integration_ok]):
        print("\n🎉 ALL TESTS PASSED!")
        print("Your email notification system should be working!")
        print("Try triggering a login attack to test alerts.")
    else:
        print("\n⚠️ SOME TESTS FAILED!")
        provide_solutions()

if __name__ == "__main__":
    main()
