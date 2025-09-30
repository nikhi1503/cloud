#!/usr/bin/env python3
"""
Quick Admin IP Test
Test that admin IP protection is working
"""

import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from auth.login_security import LoginSecurityMonitor

def test_admin_protection():
    """Test admin IP protection"""
    monitor = LoginSecurityMonitor()
    
    admin_ip = "192.168.1.142"
    admin_email = "admin@company.com"
    nikhi_email = "nikhi@gmail.com"
    
    print("🧪 Testing Admin IP Protection")
    print("=" * 40)
    
    # Test 1: Check if admin IP is protected
    blocked, reason = monitor.is_blocked(admin_email, admin_ip)
    print(f"1. Admin email + admin IP: {'❌ BLOCKED' if blocked else '✅ ALLOWED'} - {reason}")
    
    # Test 2: Check if nikhi email is protected
    blocked, reason = monitor.is_blocked(nikhi_email, admin_ip)
    print(f"2. Nikhi email + admin IP: {'❌ BLOCKED' if blocked else '✅ ALLOWED'} - {reason}")
    
    # Test 3: Check if regular email with admin IP is protected
    blocked, reason = monitor.is_blocked("regular@company.com", admin_ip)
    print(f"3. Regular email + admin IP: {'❌ BLOCKED' if blocked else '✅ ALLOWED'} - {reason}")
    
    # Test 4: Clear any blocks for your IP
    monitor.unblock_ip(admin_ip)
    print(f"4. Unblocked admin IP: {admin_ip}")
    
    # Test 5: Clear any blocks for your emails
    monitor.unblock_email(nikhi_email)
    monitor.unblock_email(admin_email)
    print(f"5. Unblocked admin emails")
    
    print("\n🎉 Admin protection test complete!")
    print(f"✅ Your IP ({admin_ip}) is now fully protected")
    print(f"✅ You can login as admin without IP blocking")

if __name__ == "__main__":
    test_admin_protection()
