#!/usr/bin/env python3
"""
Enhanced Login Security Demo with Phone Number Attacks and GCP Integration
Demonstrates phone number attack detection, GCP alert policies, and Gmail notifications
"""

import sys
import os
import time
from datetime import datetime

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from login_security import LoginSecurityMonitor
from gcp_alert_manager import GCPAlertManager

def demo_phone_number_attacks():
    """Demonstrate phone number attack detection"""
    print("📱 Phone Number Attack Detection Demo")
    print("=" * 60)
    
    # Initialize security monitor
    monitor = LoginSecurityMonitor()
    
    print("🔧 Testing phone number attack detection...")
    
    # Simulate multiple login attempts with same phone number
    test_email = "attacker@badsite.com"
    test_phone = "+1234567890"
    test_ip = "203.0.113.50"
    
    print(f"\n🎯 Simulating 6 failed login attempts with phone: {test_phone}")
    
    for i in range(6):
        print(f"   Attempt {i+1}: ", end="")
        result = monitor.record_login_attempt(
            email=test_email,
            ip_address=test_ip,
            phone_number=test_phone,
            success=False
        )
        
        if result['blocked']:
            print(f"🚨 BLOCKED! Attack detected")
            break
        else:
            print(f"✅ Recorded")
        
        time.sleep(0.5)
    
    # Check if phone is blocked
    is_blocked, reason = monitor.is_blocked(
        email=test_email, 
        ip_address=test_ip, 
        phone_number=test_phone
    )
    
    print(f"\n📊 Attack Results:")
    print(f"   Phone blocked: {test_phone in monitor.blocked_phones}")
    print(f"   Email blocked: {test_email in monitor.blocked_emails}")
    print(f"   IP blocked: {test_ip in monitor.blocked_ips}")
    print(f"   Block reason: {reason if is_blocked else 'Not blocked'}")
    
    return monitor

def demo_protected_phone_numbers():
    """Demonstrate protected phone number handling"""
    print("\n🛡️ Protected Phone Number Demo")
    print("=" * 60)
    
    monitor = LoginSecurityMonitor()
    
    # Test with protected admin phone
    admin_email = "admin@project.com"
    admin_phone = "+1234567890"  # Protected phone number
    admin_ip = "192.168.1.100"
    
    print(f"🧪 Testing protected phone number: {admin_phone}")
    print(f"📧 Admin email: {admin_email}")
    
    # Simulate multiple failed attempts with admin phone
    for i in range(7):
        print(f"   Admin attempt {i+1}: ", end="")
        result = monitor.record_login_attempt(
            email=admin_email,
            ip_address=admin_ip,
            phone_number=admin_phone,
            success=False
        )
        
        if result['protected_account']:
            print(f"🛡️ Protected - recorded but not blocked")
        else:
            print(f"✅ Normal attempt")
        
        time.sleep(0.3)
    
    # Verify admin is not blocked
    is_blocked, reason = monitor.is_blocked(
        email=admin_email,
        ip_address=admin_ip,
        phone_number=admin_phone
    )
    
    print(f"\n📊 Protection Results:")
    print(f"   Admin phone blocked: {admin_phone in monitor.blocked_phones}")
    print(f"   Admin email blocked: {admin_email in monitor.blocked_emails}")
    print(f"   Admin IP blocked: {admin_ip in monitor.blocked_ips}")
    print(f"   Protection status: {'Protected' if not is_blocked else 'Failed'}")

def demo_gcp_integration():
    """Demonstrate GCP Alert Policy integration"""
    print("\n☁️ GCP Alert Policy Integration Demo")
    print("=" * 60)
    
    # Initialize GCP Alert Manager
    credentials_path = "../gcp-credentials.json"
    gcp_manager = GCPAlertManager(credentials_path=credentials_path)
    
    # Get alert status
    status = gcp_manager.get_alert_status()
    print(f"📊 GCP Connection Status: {status.get('status', 'unknown')}")
    
    if status.get('status') == 'connected':
        print(f"📋 Project ID: {status.get('project_id')}")
        print(f"🚨 Alert Policies: {len(status.get('policies', []))}")
        
        for policy in status.get('policies', []):
            print(f"   • {policy.get('display_name')} ({'Enabled' if policy.get('enabled') else 'Disabled'})")
    
    # Simulate triggering an alert
    print(f"\n🚨 Simulating GCP Alert Trigger...")
    
    test_data = {
        'email': 'hacker@malicious.com',
        'ip_address': '198.51.100.50',
        'phone_number': '+9876543210',
        'attempt_count': 8
    }
    
    success = gcp_manager.trigger_login_alert(**test_data)
    
    if success:
        print(f"✅ GCP Alert triggered successfully!")
        print(f"   📧 Email: {test_data['email']}")
        print(f"   🌐 IP: {test_data['ip_address']}")
        print(f"   📱 Phone: {test_data['phone_number']}")
        print(f"   🔢 Attempts: {test_data['attempt_count']}")
        print(f"   📮 Gmail notification sent")
        print(f"   📝 Incident logged to GCP Cloud Logging")
    else:
        print(f"⚠️ GCP Alert trigger failed (check credentials)")

def demo_admin_panel_features():
    """Demonstrate admin panel phone number management"""
    print("\n🔧 Admin Panel Phone Number Management Demo")
    print("=" * 60)
    
    monitor = LoginSecurityMonitor()
    
    # Create some test blocked phone numbers
    test_phones = ["+1111111111", "+2222222222", "+3333333333"]
    
    print(f"📱 Adding test blocked phone numbers...")
    for phone in test_phones:
        monitor.blocked_phones.add(phone)
    
    monitor.save_attempts_data()
    
    # Get blocked entities
    blocked_entities = monitor.get_blocked_entities()
    
    print(f"\n📊 Current Blocked Entities:")
    print(f"   📧 Emails: {len(blocked_entities['blocked_emails'])}")
    print(f"   🌐 IPs: {len(blocked_entities['blocked_ips'])}")
    print(f"   📱 Phones: {len(blocked_entities['blocked_phones'])}")
    print(f"   📋 Total: {blocked_entities['total_blocked']}")
    
    print(f"\n📱 Blocked Phone Numbers:")
    for phone in blocked_entities['blocked_phones']:
        print(f"   • {phone}")
    
    # Test individual unblocking
    if blocked_entities['blocked_phones']:
        test_phone = list(blocked_entities['blocked_phones'])[0]
        print(f"\n🔓 Testing individual unblock for: {test_phone}")
        
        if monitor.unblock_phone(test_phone):
            print(f"✅ Successfully unblocked {test_phone}")
        else:
            print(f"❌ Failed to unblock {test_phone}")
    
    # Test bulk unblocking
    if len(monitor.blocked_phones) > 0:
        print(f"\n🔓 Testing bulk phone unblocking...")
        count = monitor.unblock_all_phones()
        print(f"✅ Unblocked {count} phone numbers")
    
    # Test complete entity unblocking
    print(f"\n🔓 Testing complete entity unblocking...")
    total_count = monitor.unblock_all_entities()
    print(f"✅ Unblocked {total_count} total entities")

def demo_web_interface():
    """Demonstrate the web interface features"""
    print("\n🌐 Enhanced Web Interface Demo")
    print("=" * 60)
    
    print(f"🚀 Enhanced Login Security Web Interface Features:")
    print(f"")
    print(f"📝 Login Form Enhancements:")
    print(f"   • 📧 Email address field")
    print(f"   • 🔑 Password field")
    print(f"   • 📱 Phone number field (optional)")
    print(f"   • 🛡️ Real-time security validation")
    print(f"")
    print(f"👑 Admin Panel Enhancements:")
    print(f"   • 📊 Phone number attack statistics")
    print(f"   • 🛡️ Protected phone number display")
    print(f"   • 📱 Individual phone number unblocking")
    print(f"   • 🔓 Bulk phone number management")
    print(f"   • ☁️ GCP integration status")
    print(f"")
    print(f"🔧 Available Admin Actions:")
    print(f"   • Unblock individual phone numbers")
    print(f"   • Bulk unblock all phone numbers")
    print(f"   • View protected phone numbers")
    print(f"   • Monitor phone attack patterns")
    print(f"   • Trigger GCP alerts manually")
    print(f"")
    print(f"🌐 Access Instructions:")
    print(f"   1. Start web server: python3 login_app.py")
    print(f"   2. Open browser: http://localhost:5000")
    print(f"   3. Login as admin: admin@project.com / admin123")
    print(f"   4. Access admin panel: http://localhost:5000/admin")

def main():
    """Main demo function"""
    print("🎯 Enhanced Login Security System - Complete Demo")
    print("=" * 80)
    print(f"🕐 Demo started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    try:
        # Demo 1: Phone number attack detection
        monitor = demo_phone_number_attacks()
        
        # Demo 2: Protected phone number handling
        demo_protected_phone_numbers()
        
        # Demo 3: GCP integration
        demo_gcp_integration()
        
        # Demo 4: Admin panel features
        demo_admin_panel_features()
        
        # Demo 5: Web interface features
        demo_web_interface()
        
        print("\n🎉 Enhanced Demo Complete!")
        print("=" * 80)
        print("✅ All new features demonstrated:")
        print("   • 📱 Phone number attack detection")
        print("   • 🛡️ Protected phone number handling")
        print("   • ☁️ GCP Alert Policy integration")
        print("   • 📧 Gmail notifications via GCP")
        print("   • 🔧 Enhanced admin panel management")
        print("   • 🌐 Updated web interface")
        print()
        print("🚀 Ready for your final year project presentation!")
        
    except KeyboardInterrupt:
        print("\n⏹️ Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
