#!/usr/bin/env python3
"""
IP Blocking Test - Simulates attacks from different IPs
"""

import sys
import os
import time

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from auth.login_security import LoginSecurityMonitor

def test_ip_blocking():
    """Test IP blocking with various scenarios"""
    
    print("🧪 IP BLOCKING TEST")
    print("=" * 40)
    
    monitor = LoginSecurityMonitor()
    
    # Test scenarios
    scenarios = [
        {
            "name": "External IP Attack",
            "email": "hacker@malicious.com", 
            "ip": "8.8.8.8",  # External IP (not protected)
            "attempts": 6
        },
        {
            "name": "Different External IP", 
            "email": "attacker@evil.com",
            "ip": "1.1.1.1",  # Another external IP
            "attempts": 6
        },
        {
            "name": "Protected Admin IP",
            "email": "test@company.com",
            "ip": "192.168.1.142",  # Your protected IP
            "attempts": 6
        }
    ]
    
    for scenario in scenarios:
        print(f"\n🎯 Testing: {scenario['name']}")
        print(f"   Email: {scenario['email']}")
        print(f"   IP: {scenario['ip']}")
        
        # Check if IP is protected first
        from admin_ip_manager import AdminIPManager
        admin_mgr = AdminIPManager()
        protected = admin_mgr.is_ip_whitelisted(scenario['ip'])
        print(f"   Protected: {'✅ YES' if protected else '❌ NO'}")
        
        # Simulate failed login attempts
        for i in range(scenario['attempts']):
            result = monitor.record_login_attempt(
                email=scenario['email'],
                ip_address=scenario['ip'],
                success=False
            )
            
            if result['blocked']:
                print(f"   🚫 BLOCKED after {i+1} attempts")
                break
            else:
                print(f"   ⏱️ Attempt {i+1}: Not blocked yet")
            
            time.sleep(0.2)
        
        if not result['blocked']:
            print(f"   ✅ NOT BLOCKED after {scenario['attempts']} attempts")
    
    # Show final blocked status
    print(f"\n📊 FINAL STATUS:")
    blocked = monitor.get_blocked_entities()
    print(f"   Blocked IPs: {blocked['blocked_ips']}")
    print(f"   Blocked Emails: {blocked['blocked_emails']}")
    print(f"   Total Blocked: {blocked['total_blocked']}")

if __name__ == "__main__":
    test_ip_blocking()
