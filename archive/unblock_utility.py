#!/usr/bin/env python3
"""
Unblock Utility - Clear all blocked IPs and emails
Use this to reset the security system blocking
"""

import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from auth.login_security import LoginSecurityMonitor

def unblock_all():
    """Unblock all IPs and emails"""
    print("🔧 Unblocking Utility - Clearing All Blocks")
    print("=" * 50)
    
    monitor = LoginSecurityMonitor()
    
    # Get current blocked entities
    blocked = monitor.get_blocked_entities()
    print(f"📊 Current blocks:")
    print(f"   • Blocked emails: {len(blocked['blocked_emails'])}")
    print(f"   • Blocked IPs: {len(blocked['blocked_ips'])}")
    
    if blocked['blocked_emails']:
        print(f"   📧 Blocked emails: {blocked['blocked_emails']}")
    
    if blocked['blocked_ips']:
        print(f"   🌐 Blocked IPs: {blocked['blocked_ips']}")
    
    # Unblock all
    if blocked['total_blocked'] > 0:
        total = monitor.unblock_all_entities()
        print(f"\n✅ Successfully unblocked {total} entities")
    else:
        print(f"\n✅ No entities were blocked")
    
    # Clear all history
    monitor.clear_all_history()
    print(f"🧹 Cleared all login attempt history")
    
    print(f"\n🚀 System reset complete - all users can login again!")

if __name__ == "__main__":
    unblock_all()
