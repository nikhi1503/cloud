#!/usr/bin/env python3
"""
Live Popup Demo - Trigger Real Geographic Anomaly Alert
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from auth.login_security import LoginSecurityMonitor

def main():
    print("🚨 LIVE POPUP DEMONSTRATION")
    print("=" * 50)
    print("Initializing enhanced login security system...")
    
    try:
        # Initialize monitor (loads .env configuration)
        monitor = LoginSecurityMonitor()
        print("✅ System initialized")
        print(f"📍 Expected Location: {monitor.default_location}")
        
        print("\n🔥 TRIGGERING GEOGRAPHIC ANOMALY:")
        print("Attempting login from US IP address...")
        print("-" * 50)
        
        # This will trigger the geographic anomaly detection and popup
        monitor.record_login_attempt(
            email='demo@example.com',
            ip_address='8.8.8.8',  # Google DNS (US)
            success=False,
            password_attempt='wrong_password'
        )
        
        print("\n✅ Popup demonstration completed!")
        print("The geographic anomaly alert should have appeared above.")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
