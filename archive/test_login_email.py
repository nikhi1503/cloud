#!/usr/bin/env python3
"""
Login Attack Email Test
Tests email notifications when maximum login attempts are exceeded
"""

import os
import sys
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_login_attack_email():
    """Test email notifications for login attacks"""
    print("🧪 TESTING LOGIN ATTACK EMAIL NOTIFICATIONS")
    print("=" * 50)
    
    try:
        # Import and initialize login security
        from auth.login_security import LoginSecurityMonitor
        print("✅ Login security module imported")
        
        monitor = LoginSecurityMonitor()
        print("✅ LoginSecurityMonitor initialized")
        
        if not monitor.emailer:
            print("❌ Email system not available!")
            return False
        
        print(f"📧 Email configured to send alerts to: {monitor.emailer.alert_email}")
        
        # Test attack simulation
        test_email = "hacker@example.com"
        test_ip = "192.168.1.999"
        
        print(f"\n🎯 Simulating login attack:")
        print(f"   📧 Target email: {test_email}")
        print(f"   🌐 Attacker IP: {test_ip}")
        print(f"   🔢 Threshold: {monitor.max_attempts} attempts")
        
        # Record multiple failed attempts
        for i in range(monitor.max_attempts + 2):  # Exceed threshold by 2
            success = monitor.record_login_attempt(
                email=test_email,
                ip_address=test_ip,
                success=False,
                password_attempt=f"wrong_password_{i+1}"
            )
            
            if success:
                print(f"   📝 Attempt {i+1}: Recorded")
            else:
                print(f"   🚫 Attempt {i+1}: BLOCKED! (Email should be sent)")
                break
        
        print(f"\n📊 Attack results:")
        print(f"   📧 Blocked emails: {len(monitor.blocked_emails)}")
        print(f"   🌐 Blocked IPs: {len(monitor.blocked_ips)}")
        
        if test_email in monitor.blocked_emails:
            print("✅ Email address was blocked successfully!")
            print("📧 Check your email inbox for the alert notification!")
            return True
        else:
            print("❌ Email address was not blocked!")
            return False
            
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_direct_email():
    """Test sending email directly"""
    print("\n🧪 TESTING DIRECT EMAIL SENDING")
    print("=" * 50)
    
    try:
        from email_notifications import ThreatAlertEmailer
        print("✅ Email module imported")
        
        emailer = ThreatAlertEmailer()
        print("✅ ThreatAlertEmailer initialized")
        print(f"📧 Configured to send from: {emailer.sender_email}")
        print(f"📨 Configured to send to: {emailer.alert_email}")
        
        # Send a test DDoS alert
        print("\n📧 Sending test DDoS alert...")
        emailer.send_ddos_alert(
            max_network_traffic=1500,
            max_cpu_usage=95.5,
            attack_duration=300,
            timestamp=datetime.now()
        )
        print("✅ Test email sent successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Direct email test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚨 EMAIL NOTIFICATION TESTING SUITE")
    print("Testing email alerts for maximum login attempts")
    print("=" * 60)
    
    # Test 1: Direct email sending
    direct_test = test_direct_email()
    
    # Test 2: Login attack simulation
    login_test = test_login_attack_email()
    
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS:")
    print(f"   📧 Direct Email Test: {'✅ PASS' if direct_test else '❌ FAIL'}")
    print(f"   🎯 Login Attack Test: {'✅ PASS' if login_test else '❌ FAIL'}")
    
    if direct_test and login_test:
        print("\n🎉 ALL TESTS PASSED!")
        print("📧 Check your email inbox for notifications!")
    else:
        print("\n⚠️ SOME TESTS FAILED!")
        print("🔧 Check your email configuration in .env file")
    
    print("\n💡 Make sure to check your spam folder too!")
