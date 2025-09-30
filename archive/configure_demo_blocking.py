#!/usr/bin/env python3
"""
Demo IP Blocking Configuration
Temporarily disable admin IP protection for demonstration
"""

import json
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def configure_demo_blocking():
    """Configure system for IP blocking demonstration"""
    
    print("🎭 Configuring Demo IP Blocking")
    print("=" * 40)
    
    # 1. Backup current admin IP settings
    with open('admin_ips.json', 'r') as f:
        admin_config = json.load(f)
    
    with open('admin_ips_backup.json', 'w') as f:
        json.dump(admin_config, f, indent=2)
    print("✅ Backed up current admin IP settings")
    
    # 2. Create demo configuration (only protect localhost)
    demo_config = {
        "admin_ips": [
            "127.0.0.1"  # Only protect localhost for demo
        ],
        "ip_ranges": []  # Remove broad IP range protection
    }
    
    with open('admin_ips.json', 'w') as f:
        json.dump(demo_config, f, indent=2)
    print("✅ Updated admin IPs for demo (only localhost protected)")
    
    # 3. Clear current auth attempts to start fresh
    fresh_auth = {
        "attempts": {},
        "blocked_ips": [],
        "blocked_emails": [],
        "max_attempts": 5,
        "last_updated": "2025-09-11T12:14:00"
    }
    
    with open('auth_attempts.json', 'w') as f:
        json.dump(fresh_auth, f, indent=2)
    print("✅ Cleared auth attempts for fresh demo")
    
    print("\n🎯 Demo Configuration Complete!")
    print("📋 What Changed:")
    print(f"   - Your IP (192.168.1.142) is NO LONGER protected")
    print(f"   - Only localhost (127.0.0.1) remains protected")
    print(f"   - IP blocking will now work for demonstration")
    print(f"   - Email blocking still works as before")
    
    print("\n⚠️ After Demo:")
    print("   Run 'restore_admin_protection()' to restore admin settings")
    
    return True

def restore_admin_protection():
    """Restore original admin IP protection after demo"""
    
    print("🔧 Restoring Admin Protection")
    print("=" * 30)
    
    try:
        # Restore backup
        with open('admin_ips_backup.json', 'r') as f:
            original_config = json.load(f)
        
        with open('admin_ips.json', 'w') as f:
            json.dump(original_config, f, indent=2)
        
        print("✅ Admin IP protection restored")
        print(f"   - Your IP (192.168.1.142) is protected again")
        
        return True
        
    except FileNotFoundError:
        print("❌ Backup file not found")
        return False

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "restore":
        restore_admin_protection()
    else:
        configure_demo_blocking()
