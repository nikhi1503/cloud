#!/usr/bin/env python3
"""
Test Admin Configuration from .env file
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("🔧 ADMIN CONFIGURATION TEST")
print("=" * 50)

print("\n📋 Environment Variables from .env:")
print(f"   ADMIN_EMAILS: {os.getenv('ADMIN_EMAILS')}")
print(f"   PROTECTED_ACCOUNTS: {os.getenv('PROTECTED_ACCOUNTS')}")
print(f"   ADMIN_IPS: {os.getenv('ADMIN_IPS')}")

# Test the parsing logic
admin_emails_str = os.getenv('ADMIN_EMAILS', '')
protected_accounts_str = os.getenv('PROTECTED_ACCOUNTS', '')
admin_ips_str = os.getenv('ADMIN_IPS', '')

# Parse protected emails
protected_emails = set()

if admin_emails_str:
    admin_emails = [email.strip().lower() for email in admin_emails_str.split(',') if email.strip()]
    protected_emails.update(admin_emails)
    print(f"\n📧 Admin emails parsed: {admin_emails}")

if protected_accounts_str:
    protected_accounts = [email.strip().lower() for email in protected_accounts_str.split(',') if email.strip()]
    protected_emails.update(protected_accounts)
    print(f"🛡️ Protected accounts parsed: {protected_accounts}")

# Parse protected IP ranges
protected_ip_ranges = []
if admin_ips_str:
    protected_ip_ranges = [ip.strip() for ip in admin_ips_str.split(',') if ip.strip()]
    print(f"\n🌐 Protected IP ranges parsed: {protected_ip_ranges}")

print(f"\n✅ Final Configuration:")
print(f"   Total protected emails: {len(protected_emails)}")
print(f"   Protected emails: {sorted(list(protected_emails))}")
print(f"   Total protected IP ranges: {len(protected_ip_ranges)}")
print(f"   Protected IP ranges: {protected_ip_ranges}")

# Test IP checking function
def is_protected_ip(ip_address):
    """Check if IP address is in protected admin ranges"""
    import ipaddress
    
    try:
        # Convert IP to ipaddress object
        ip = ipaddress.ip_address(ip_address)
        
        # Check against each protected range
        for ip_range in protected_ip_ranges:
            try:
                # Handle CIDR notation (e.g., 192.168.1.0/24)
                if '/' in ip_range:
                    network = ipaddress.ip_network(ip_range, strict=False)
                    if ip in network:
                        return True
                # Handle single IP
                else:
                    if ip == ipaddress.ip_address(ip_range):
                        return True
            except ValueError:
                continue
        
        return False
        
    except ValueError:
        # Invalid IP address format
        return False

print(f"\n🧪 Testing IP Protection:")
test_ips = ['127.0.0.1', '192.168.1.100', '10.0.0.50', '172.16.0.25', '203.0.113.1']

for test_ip in test_ips:
    is_protected = is_protected_ip(test_ip)
    status = "✅ PROTECTED" if is_protected else "❌ NOT PROTECTED"
    print(f"   {test_ip}: {status}")

print(f"\n🧪 Testing Email Protection:")
test_emails = ['nikhil19151915@gmail.com', 'admin@example.com', 'user@test.com', 'admin@system.local']

for test_email in test_emails:
    is_protected = test_email.lower() in protected_emails
    status = "✅ PROTECTED" if is_protected else "❌ NOT PROTECTED"
    print(f"   {test_email}: {status}")

print(f"\n🎉 Admin configuration test completed!")
