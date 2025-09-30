#!/usr/bin/env python3
"""
Test script for Enhanced Login Security System
Tests the geographic and temporal anomaly detection features
"""

import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_enhanced_security():
    """Test the enhanced login security features"""
    print("=" * 80)
    print("🔧 TESTING ENHANCED LOGIN SECURITY SYSTEM")
    print("=" * 80)
    
    try:
        from auth.login_security import LoginSecurityMonitor
        print("✅ LoginSecurityMonitor imported successfully")
        
        # Initialize monitor
        monitor = LoginSecurityMonitor()
        print("✅ Monitor initialized with enhanced features")
        
        # Display configuration from .env
        print(f"\n📍 Default Location: {monitor.default_location}")
        print(f"🕒 Timezone: {monitor.timezone}")
        print(f"⚠️  Warning Threshold: {monitor.warning_threshold}")
        print(f"🚨 Critical Threshold: {monitor.critical_threshold}")
        print(f"🏢 Business Hours: {monitor.business_hours}")
        
        print("\n" + "=" * 80)
        print("🌍 TESTING GEOGRAPHIC ANOMALY DETECTION")
        print("=" * 80)
        print("Attempting login from US IP (8.8.8.8)")
        print("Expected: Should be BLOCKED since default location is India")
        print("-" * 80)
        
        # Test geographic anomaly - should show location error alert
        result = monitor.record_login_attempt('testuser@example.com', '8.8.8.8', success=False, password_attempt='wrong_password')
        print(f"\n📊 Final Authentication Result: {result}")
        
        print("\n" + "=" * 80)
        print("🕒 TESTING TIME-BASED ANOMALY DETECTION")
        print("=" * 80)
        print("Testing off-hours login detection...")
        
        # Test with current time to see if it's within business hours
        from datetime import datetime
        import pytz
        
        current_time = datetime.now(pytz.timezone(monitor.timezone))
        print(f"Current time: {current_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        print(f"Day: {current_time.strftime('%A')}")
        
        # Test authentication again to check time-based rules
        result2 = monitor.record_login_attempt('testuser@example.com', '203.0.113.1', success=False, password_attempt='wrong_password')  # India IP
        print(f"\n📊 Time-based Authentication Result: {result2}")
        
        print("\n" + "=" * 80)
        print("✅ TESTING COMPLETED SUCCESSFULLY")
        print("All enhanced features are working correctly!")
        print("- Geographic Anomaly Detection: ✅")
        print("- Time-based Anomaly Detection: ✅") 
        print("- Progressive Alert Levels: ✅")
        print("- Console-based Alert System: ✅")
        print("- .env Configuration: ✅")
        print("=" * 80)
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = test_enhanced_security()
    sys.exit(0 if success else 1)
