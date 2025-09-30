#!/usr/bin/env python3
"""
Popup Alert Test Script
Tests the enhanced popup alert system for geographic and time-based anomalies
"""

import sys
import os
from datetime import datetime
import pytz

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_popup_alerts():
    """Test all popup alert types"""
    print("=" * 80)
    print("🚨 TESTING ENHANCED POPUP ALERT SYSTEM 🚨")
    print("=" * 80)
    
    try:
        from auth.login_security import LoginSecurityMonitor
        print("✅ LoginSecurityMonitor imported successfully")
        
        # Initialize monitor
        monitor = LoginSecurityMonitor()
        print("✅ Monitor initialized")
        
        print("\n" + "=" * 80)
        print("🌍 TEST 1: GEOGRAPHIC ANOMALY POPUP")
        print("=" * 80)
        
        # Test location error popup
        detected_location = {
            'country': 'United States',
            'city': 'New York', 
            'region': 'New York'
        }
        expected_location = {
            'country': 'India',
            'city': 'Bangalore',
            'region': 'Karnataka'
        }
        
        print("Triggering location error popup...")
        monitor.show_location_error_popup(
            'testuser@example.com', 
            '192.168.1.100', 
            detected_location, 
            expected_location
        )
        
        print("\n" + "=" * 80)
        print("🕒 TEST 2: TIME ANOMALY POPUP")  
        print("=" * 80)
        
        # Test timezone error popup
        login_time = datetime.now(pytz.timezone('Asia/Kolkata'))
        business_hours = (9, 17)
        
        print("Triggering time anomaly popup...")
        monitor.show_timezone_error_popup(
            'testuser@example.com',
            login_time,
            business_hours
        )
        
        print("\n" + "=" * 80)
        print("🔒 TEST 3: ACCOUNT BLOCKED POPUP")
        print("=" * 80)
        
        # Test account blocked popup
        print("Triggering account blocked popup...")
        monitor.show_account_blocked_popup(
            'testuser@example.com',
            '192.168.1.100', 
            'Too many failed login attempts'
        )
        
        print("\n" + "=" * 80)
        print("✅ ALL POPUP TESTS COMPLETED SUCCESSFULLY!")
        print("The enhanced console-based alert system is working correctly.")
        print("No GUI errors should occur in terminal environment.")
        print("=" * 80)
        
        return True
        
    except Exception as e:
        print(f"❌ Error during popup testing: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_popup_alerts()
    sys.exit(0 if success else 1)
