#!/usr/bin/env python3
"""
Email Notification Test Script
Tests if email notifications work for login security alerts
"""

import os
import sys
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_email_configuration():
    """Test email configuration from .env file"""
    print("🔧 Testing Email Configuration...")
    
    from dotenv import load_dotenv
    load_dotenv()
    
    sender_email = os.getenv('SENDER_EMAIL')
    sender_password = os.getenv('SENDER_PASSWORD')
    alert_email = os.getenv('ALERT_EMAIL')
    
    print(f"📧 Sender Email: {sender_email}")
    print(f"🔑 Password Set: {'Yes' if sender_password else 'No'}")
    print(f"📨 Alert Email: {alert_email}")
    
    if sender_email and sender_password and alert_email:
        print("✅ Email configuration looks good!")
        return True
    else:
        print("❌ Email configuration incomplete!")
        return False

def test_email_system():
    """Test the email notification system"""
    print("\n📧 Testing Email System...")
    
    try:
        from email_notifications import ThreatAlertEmailer
        print("✅ Email notifications module imported successfully")
        
        emailer = ThreatAlertEmailer()
        print("✅ ThreatAlertEmailer initialized successfully")
        
        return emailer
    except Exception as e:
        print(f"❌ Email system initialization failed: {e}")
        return None

def test_login_security_email():
    """Test login security email integration"""
    print("\n🔐 Testing Login Security Email Integration...")
    
    try:
        from auth.login_security import LoginSecurityMonitor
        print("✅ Login security module imported successfully")
        
        monitor = LoginSecurityMonitor()
        print("✅ LoginSecurityMonitor initialized successfully")
        
        if monitor.emailer:
            print("✅ Email system integrated with login security")
            return monitor
        else:
            print("❌ Email system not available in login security")
            return None
            
    except Exception as e:
        print(f"❌ Login security initialization failed: {e}")
        return None

def send_test_email():
    """Send a test email to verify functionality"""
    print("\n📨 Sending Test Email...")
    
    emailer = test_email_system()
    if not emailer:
        return False
    
    try:
        # Send a test DDoS alert using the existing method
        emailer.send_ddos_alert(
            max_network_traffic=1000,
            max_cpu_usage=95.5,
            attack_duration=300,
            timestamp=datetime.now()
        )
        print("✅ Test DDoS alert email sent successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Failed to send test email: {e}")
        return False

def simulate_login_attack():
    """Simulate a login attack to trigger email alerts"""
    print("\n🎯 Simulating Login Attack to Trigger Email Alert...")
    
    monitor = test_login_security_email()
    if not monitor:
        return False
    
    try:
        test_email = "attacker@example.com"
        test_ip = "192.168.1.100"
        
        print(f"🚀 Simulating attack from {test_email} ({test_ip})")
        
        # Record multiple failed attempts to trigger DDoS detection
        for i in range(6):  # 6 attempts (exceeds max of 5)
            success = monitor.record_login_attempt(
                email=test_email,
                ip_address=test_ip,
                success=False,
                password_attempt=f"wrong_password_{i}"
            )
            print(f"  📝 Attempt {i+1}: {'Blocked' if not success else 'Recorded'}")
        
        print("🎯 Attack simulation complete!")
        return True
        
    except Exception as e:
        print(f"❌ Attack simulation failed: {e}")
        return False

def main():
    """Main test function"""
    print("🧪 EMAIL NOTIFICATION TESTING SUITE")
    print("=" * 50)
    
    # Test 1: Configuration
    config_ok = test_email_configuration()
    
    # Test 2: Email System
    if config_ok:
        email_ok = test_email_system() is not None
    else:
        print("⏭️ Skipping email system test due to configuration issues")
        email_ok = False
    
    # Test 3: Login Security Integration
    if email_ok:
        login_ok = test_login_security_email() is not None
    else:
        print("⏭️ Skipping login security test due to email system issues")
        login_ok = False
    
    # Test 4: Send Test Email
    if email_ok:
        test_email_ok = send_test_email()
    else:
        print("⏭️ Skipping test email due to system issues")
        test_email_ok = False
    
    # Test 5: Simulate Attack
    if login_ok:
        attack_ok = simulate_login_attack()
    else:
        print("⏭️ Skipping attack simulation due to login security issues")
        attack_ok = False
    
    # Results Summary
    print("\n" + "=" * 50)
    print("📊 TEST RESULTS SUMMARY:")
    print(f"  📧 Email Configuration: {'✅ PASS' if config_ok else '❌ FAIL'}")
    print(f"  🔧 Email System: {'✅ PASS' if email_ok else '❌ FAIL'}")
    print(f"  🔐 Login Security: {'✅ PASS' if login_ok else '❌ FAIL'}")
    print(f"  📨 Test Email: {'✅ PASS' if test_email_ok else '❌ FAIL'}")
    print(f"  🎯 Attack Simulation: {'✅ PASS' if attack_ok else '❌ FAIL'}")
    
    if all([config_ok, email_ok, login_ok, test_email_ok, attack_ok]):
        print("\n🎉 ALL TESTS PASSED! Email notifications should be working!")
    else:
        print("\n⚠️ SOME TESTS FAILED. Check the error messages above.")
    
    print("\n💡 Check your email inbox for test messages!")

if __name__ == "__main__":
    main()
