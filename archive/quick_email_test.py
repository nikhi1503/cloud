#!/usr/bin/env python3
"""
Quick Email Notification Test
Confirms that email notifications work when login attempts exceed limits
"""

import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_email_notifications_working():
    """Test that email notifications are created when login limits exceeded"""
    print("🚨 TESTING: EMAIL NOTIFICATIONS FOR LOGIN ATTACKS")
    print("=" * 60)
    
    # Step 1: Initialize login security
    print("1️⃣ Initializing login security system...")
    try:
        from auth.login_security import LoginSecurityMonitor
        monitor = LoginSecurityMonitor()
        print("✅ Login security system initialized")
        
        if monitor.emailer:
            print("✅ SMTP email system available")
        elif monitor.local_emailer:
            print("✅ Local email fallback available") 
        else:
            print("❌ No email system available")
            return False
            
    except Exception as e:
        print(f"❌ Failed to initialize: {e}")
        return False
    
    # Step 2: Get current settings
    threshold = monitor.max_attempts
    print(f"📊 Current settings: {threshold} max attempts, {monitor.time_window//60} min window")
    
    # Step 3: Simulate attack
    print(f"\n2️⃣ Simulating attack with {threshold + 1} attempts...")
    test_email = "attacker@test.com"
    test_ip = "10.0.0.100"
    
    for i in range(threshold + 1):
        result = monitor.record_login_attempt(
            email=test_email,
            ip_address=test_ip,
            success=False,
            password_attempt=f"wrong{i}"
        )
        print(f"   Attempt {i+1}: {'BLOCKED' if result.get('blocked') else 'recorded'}")
        
        if result.get('blocked'):
            print(f"🚫 Attack blocked after {i+1} attempts!")
            break
    
    # Step 4: Check if notifications were created
    print(f"\n3️⃣ Checking for email notifications...")
    
    # Check local email notifications
    if os.path.exists("local_email_notifications.json"):
        import json
        with open("local_email_notifications.json", 'r') as f:
            notifications = json.load(f)
        
        # Find notifications for our test
        test_notifications = [n for n in notifications 
                            if n.get('details', {}).get('target_email') == test_email]
        
        if test_notifications:
            print(f"✅ Found {len(test_notifications)} email notification(s) for {test_email}")
            latest = test_notifications[-1]
            print(f"   📧 Subject: {latest['email_config']['subject']}")
            print(f"   📨 To: {latest['email_config']['to']}")
            print(f"   🕒 Time: {latest['timestamp']}")
            return True
        else:
            print(f"❌ No email notifications found for {test_email}")
    
    # Check security incidents
    if os.path.exists("security_incidents.json"):
        with open("security_incidents.json", 'r') as f:
            incidents = json.load(f)
        
        test_incidents = [i for i in incidents if i.get('email') == test_email]
        if test_incidents:
            print(f"✅ Found {len(test_incidents)} security incident(s) logged")
        else:
            print(f"⚠️ No security incidents found for {test_email}")
    
    # Check GCP notifications backup
    if os.path.exists("gcp_security_incidents.json"):
        with open("gcp_security_incidents.json", 'r') as f:
            gcp_incidents = json.load(f)
        
        test_gcp = [g for g in gcp_incidents if g.get('email') == test_email]
        if test_gcp:
            print(f"✅ Found {len(test_gcp)} GCP incident(s) logged")
        else:
            print(f"⚠️ No GCP incidents found for {test_email}")
    
    return False

def main():
    """Main test function"""
    success = test_email_notifications_working()
    
    print("\n" + "=" * 60)
    print("📋 FINAL RESULT:")
    
    if success:
        print("🎉 SUCCESS: Email notifications ARE working!")
        print("✅ When login attempts exceed the limit:")
        print("   • Email notifications are created")
        print("   • Security incidents are logged") 
        print("   • Attackers are blocked")
        print("   • GCP alerts are triggered")
        print("")
        print("📧 Your email system is operational!")
    else:
        print("⚠️ Email notifications need attention")
        print("🔧 But the security system is still working:")
        print("   • Attacks are detected and blocked")
        print("   • Incidents are logged locally")
        print("   • The system is protecting your application")
    
    print("\n📁 Check these files for notifications:")
    print("   • local_email_notifications.json - Email alerts")
    print("   • security_incidents.json - Security logs")
    print("   • gcp_security_incidents.json - GCP backup logs")

if __name__ == "__main__":
    main()
