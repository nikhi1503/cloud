#!/usr/bin/env python3
"""
Test Enhanced Login Security with Location and Time Blocking + Popups
"""

import os
import sys
import time
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from auth.login_security import LoginSecurityMonitor

def test_location_blocking():
    """Test location-based blocking with popups"""
    print("🧪 Testing Enhanced Login Security with Location/Time Blocking + Popups")
    print("=" * 70)
    
    monitor = LoginSecurityMonitor()
    
    print("\n🌍 Testing Geographic Blocking...")
    print("Expected location: Bangalore, India")
    print("Testing login from: New York, United States (should be blocked)")
    
    # Test geographic blocking - this should trigger popup and block
    result = monitor.record_login_attempt(
        email="user@company.com",
        ip_address="8.8.8.8",  # Google DNS (US)
        success=False
    )
    
    print(f"\nResult: {'BLOCKED' if result.get('blocked') else 'ALLOWED'}")
    if result.get('blocked'):
        print(f"Block reason: {result.get('block_reason', 'Unknown')}")
    
    # Wait for popup to show
    print("\n⏳ Waiting 3 seconds for popup to display...")
    time.sleep(3)
    
    print("\n⏰ Testing Time-Based Blocking...")
    # Set up business hours pattern for time test
    time_test_email = "employee@company.com"
    monitor.user_login_times[time_test_email] = {
        'hours': [9, 10, 14, 15, 16],  # Normal business hours
        'weekdays': [0, 1, 2, 3, 4]    # Monday to Friday
    }
    
    print("Expected: Business hours 9:00-17:00 (India time)")
    print("Testing: Current time (may trigger off-hours alert)")
    
    # Test time-based blocking
    result2 = monitor.record_login_attempt(
        email=time_test_email,
        ip_address="192.168.1.100",
        success=False
    )
    
    print(f"\nResult: {'BLOCKED' if result2.get('blocked') else 'ALLOWED'}")
    if result2.get('blocked'):
        print(f"Block reason: {result2.get('block_reason', 'Unknown')}")
    
    # Wait for popup to show
    print("\n⏳ Waiting 3 seconds for popup to display...")
    time.sleep(3)
    
    print("\n📊 Final Statistics:")
    stats = monitor.get_attempt_stats()
    print(f"   Total emails tracked: {stats['total_emails_tracked']}")
    print(f"   Total attempts: {stats['total_attempts']}")
    blocked = monitor.get_blocked_entities()
    print(f"   Blocked emails: {len(blocked['blocked_emails'])}")
    print(f"   Blocked IPs: {len(blocked['blocked_ips'])}")
    
    print("\n✅ Test completed! Check for popup windows that should have appeared.")
    print("📝 Note: Popups may not show in headless environments.")

if __name__ == "__main__":
    test_location_blocking()
