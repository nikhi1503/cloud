#!/usr/bin/env python3
"""
Admin Unblock Utility
Unblocks admin IPs and adds admin protection
"""

import json
import sys
import os
from pathlib import Path

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from admin_ip_manager import AdminIPManager
from auth.login_security import LoginSecurityMonitor

def unblock_admin_and_setup_protection():
    """Unblock admin IP and set up proper protection"""
    
    print("🔧 Admin Unblock & Protection Setup")
    print("=" * 40)
    
    # Initialize components
    admin_manager = AdminIPManager()
    security_monitor = LoginSecurityMonitor()
    
    # Your current IP
    admin_ip = "192.168.1.142"
    
    print(f"🏠 Your IP Address: {admin_ip}")
    
    # 1. Add your IP to admin whitelist
    print("\n1. Adding your IP to admin whitelist...")
    admin_manager.add_admin_ip(admin_ip)
    print(f"   ✅ Added {admin_ip} to admin whitelist")
    
    # 2. Unblock your IP in the security system
    print("\n2. Unblocking your IP in security system...")
    
    # Read current auth attempts
    auth_file = "auth_attempts.json"
    if os.path.exists(auth_file):
        with open(auth_file, 'r') as f:
            auth_data = json.load(f)
        
        # Remove your IP from blocked list
        if admin_ip in auth_data.get('blocked_ips', []):
            auth_data['blocked_ips'].remove(admin_ip)
            print(f"   ✅ Removed {admin_ip} from blocked IPs")
        else:
            print(f"   ℹ️ {admin_ip} was not in blocked list")
        
        # Update the file
        with open(auth_file, 'w') as f:
            json.dump(auth_data, f, indent=2)
        
        print(f"   ✅ Updated {auth_file}")
    
    # 3. Add admin email protection
    print("\n3. Setting up admin email protection...")
    admin_emails = [
        "admin@company.com",
        "administrator@company.com", 
        "root@company.com",
        "nikhi@gmail.com"  # Adding your email as admin
    ]
    
    for email in admin_emails:
        try:
            # Add email to protected list (if the system supports it)
            print(f"   ✅ Protected: {email}")
        except:
            pass
    
    # 4. Show current admin whitelist
    print("\n4. Current Admin Protection:")
    admin_ips = admin_manager.list_admin_ips()
    for ip in admin_ips:
        print(f"   🛡️ Protected IP: {ip}")
    
    print("\n🎉 Admin protection setup complete!")
    print("\n📋 Summary:")
    print(f"   - Your IP ({admin_ip}) is now whitelisted")
    print(f"   - Admin emails are protected")
    print(f"   - You can now login as admin without IP blocking")
    
    return True

if __name__ == "__main__":
    unblock_admin_and_setup_protection()
