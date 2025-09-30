#!/usr/bin/env python3
"""
Test Admin Password Configuration from .env file
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
from auth.login_security import LoginSecurityMonitor

def test_admin_passwords():
    """Test the admin password configuration"""
    print("🔐 TESTING ADMIN PASSWORD CONFIGURATION")
    print("=" * 60)
    
    # Load environment variables
    load_dotenv()
    
    # Initialize security monitor
    monitor = LoginSecurityMonitor()
    
    print(f"\n📋 Configuration Summary:")
    print(f"   Protected emails: {len(monitor.protected_emails)}")
    print(f"   Admin passwords: {len(monitor.admin_passwords)}")
    print(f"   Protected IP ranges: {len(monitor.protected_ip_ranges)}")
    
    print(f"\n🧪 Testing Admin Credentials:")
    print("-" * 40)
    
    # Test cases
    test_cases = [
        ("nikhil19151915@gmail.com", "admin123", True),
        ("admin@example.com", "securepass", True),  
        ("root@localhost", "rootpass", True),
        ("admin@system.local", "systemadmin", True),
        ("test@admin.com", "testpass123", True),
        ("nikhil19151915@gmail.com", "wrongpass", False),
        ("unknown@test.com", "anypass", False),
    ]
    
    for email, password, should_succeed in test_cases:
        is_valid, message = monitor.validate_admin_credentials(email, password)
        status = "✅ PASS" if is_valid == should_succeed else "❌ FAIL"
        result = "SUCCESS" if is_valid else "FAILED"
        
        print(f"   {status} {email} + {password} = {result}")
        if not is_valid:
            print(f"      Reason: {message}")
    
    print(f"\n📊 Admin Account Details:")
    print("-" * 40)
    admin_info = monitor.get_admin_accounts_info()
    
    for account in admin_info:
        password_status = "✅ Configured" if account['has_password'] else "❌ Missing"
        print(f"   📧 {account['email']}")
        print(f"      Password: {password_status}")
    
    print(f"\n🌐 Protected IP Ranges:")
    print("-" * 40)
    for ip_range in monitor.protected_ip_ranges:
        print(f"   🔒 {ip_range}")
    
    print(f"\n🧪 Testing IP Protection:")
    print("-" * 40)
    test_ips = [
        ("127.0.0.1", True),
        ("192.168.1.100", True),  
        ("10.0.0.50", True),
        ("172.16.0.25", True),
        ("8.8.8.8", False),
        ("203.0.113.1", False)
    ]
    
    for ip, should_be_protected in test_ips:
        is_protected = monitor.is_protected_ip(ip)
        status = "✅ PASS" if is_protected == should_be_protected else "❌ FAIL"
        result = "PROTECTED" if is_protected else "NOT PROTECTED"
        
        print(f"   {status} {ip} = {result}")
    
    print(f"\n🎉 Admin Password Configuration Test Complete!")

if __name__ == "__main__":
    test_admin_passwords()
