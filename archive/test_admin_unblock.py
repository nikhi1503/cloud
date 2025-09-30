#!/usr/bin/env python3
"""
Test Admin Panel Unblock Functionality
Create some blocked entities and test the unblock features
"""

import sys
import os
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from auth.login_security import LoginSecurityMonitor

def test_admin_unblock_features():
    """Test the new admin unblock functionality"""
    print("🧪 Testing Admin Panel Unblock Features")
    print("=" * 60)
    
    # Initialize security monitor
    monitor = LoginSecurityMonitor()
    
    # Create some test blocked entities
    print("📝 Creating test blocked entities...")
    
    # Simulate DDoS attacks to create blocked entities
    test_victims = [
        ("victim1@test.com", "192.168.1.10"),
        ("victim2@test.com", "192.168.1.11"),
        ("victim3@test.com", "192.168.1.12"),
    ]
    
    for email, ip in test_victims:
        print(f"   Simulating attack on {email} from {ip}...")
        # Create 6 failed attempts to trigger blocking
        for i in range(6):
            result = monitor.record_login_attempt(email, ip, success=False)
            if result['blocked']:
                print(f"   ✅ {email} and {ip} are now blocked")
                break
    
    print()
    
    # Show current blocked entities
    blocked_data = monitor.get_blocked_entities()
    print("📊 Current Blocked Entities:")
    print(f"   Blocked emails: {len(blocked_data['blocked_emails'])}")
    for email in blocked_data['blocked_emails']:
        print(f"     📧 {email}")
    print(f"   Blocked IPs: {len(blocked_data['blocked_ips'])}")
    for ip in blocked_data['blocked_ips']:
        print(f"     🌐 {ip}")
    print(f"   Total blocked: {blocked_data['total_blocked']}")
    print()
    
    # Test individual unblocking
    print("🔓 Testing Individual Unblocking...")
    if blocked_data['blocked_emails']:
        first_email = list(monitor.blocked_emails)[0]
        success = monitor.unblock_email(first_email)
        print(f"   Unblock {first_email}: {'✅ Success' if success else '❌ Failed'}")
    
    if blocked_data['blocked_ips']:
        first_ip = list(monitor.blocked_ips)[0]
        success = monitor.unblock_ip(first_ip)
        print(f"   Unblock {first_ip}: {'✅ Success' if success else '❌ Failed'}")
    
    print()
    
    # Test bulk unblocking
    print("🔓 Testing Bulk Unblocking...")
    remaining_blocked = monitor.get_blocked_entities()
    print(f"   Remaining blocked entities: {remaining_blocked['total_blocked']}")
    
    if remaining_blocked['total_blocked'] > 0:
        total_unblocked = monitor.unblock_all_entities()
        print(f"   Bulk unblock result: {total_unblocked} entities unblocked")
    
    # Final status
    final_blocked = monitor.get_blocked_entities()
    print(f"   Final blocked count: {final_blocked['total_blocked']}")
    print()
    
    print("✅ Admin Panel Unblock Features Test Completed!")
    print()
    
    # Show admin panel access instructions
    print("🌐 Admin Panel Access:")
    print("   1. Start the web app: python3 login_app.py")
    print("   2. Login as admin: admin@project.com / admin123")
    print("   3. Access admin panel: http://localhost:5000/admin")
    print("   4. Use the unblock buttons to manage blocked entities")
    print()
    
    print("🎯 New Admin Features Available:")
    print("   • Individual email/IP unblock buttons")
    print("   • Bulk unblock all emails")
    print("   • Bulk unblock all IPs") 
    print("   • Unblock everything at once")
    print("   • Real-time blocked entity counts")

if __name__ == "__main__":
    test_admin_unblock_features()
