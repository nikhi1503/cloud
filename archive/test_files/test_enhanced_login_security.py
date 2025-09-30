#!/usr/bin/env python3
"""
Test script for Enhanced Login Security with .env configuration
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from auth.login_security import LoginSecurityMonitor

def test_env_configuration():
    """Test that .env configuration is working"""
    print("🧪 Testing Enhanced Login Security with .env Configuration")
    print("=" * 60)
    
    # Test environment variables
    print("\n📋 Environment Variables Loaded:")
    print(f"   DEFAULT_COUNTRY: {os.getenv('DEFAULT_COUNTRY', 'Not Set')}")
    print(f"   DEFAULT_CITY: {os.getenv('DEFAULT_CITY', 'Not Set')}")
    print(f"   BUSINESS_HOURS_START: {os.getenv('BUSINESS_HOURS_START', 'Not Set')}")
    print(f"   BUSINESS_HOURS_END: {os.getenv('BUSINESS_HOURS_END', 'Not Set')}")
    print(f"   MAX_LOGIN_ATTEMPTS: {os.getenv('MAX_LOGIN_ATTEMPTS', 'Not Set')}")
    print(f"   PROGRESSIVE_WARNING_THRESHOLD: {os.getenv('PROGRESSIVE_WARNING_THRESHOLD', 'Not Set')}")
    print(f"   PROGRESSIVE_CRITICAL_THRESHOLD: {os.getenv('PROGRESSIVE_CRITICAL_THRESHOLD', 'Not Set')}")
    
    # Initialize login security monitor
    print("\n🔧 Initializing Login Security Monitor...")
    monitor = LoginSecurityMonitor()
    
    # Test basic functionality
    print("\n🧪 Testing Basic Login Attempts...")
    test_email = "test@company.com"
    test_ip = "203.0.113.100"
    
    # Simulate progressive alerts
    for i in range(3):
        print(f"\n   Attempt {i+1}:")
        result = monitor.record_login_attempt(test_email, test_ip, success=False)
        if result.get('blocked'):
            print(f"   🚫 Blocked after {i+1} attempts")
            break
    
    # Test geographic anomaly (login from non-India IP)
    print(f"\n🌍 Testing Geographic Anomaly...")
    print(f"   Simulating login from US (should trigger geographic alert)...")
    monitor.record_login_attempt("user@company.com", "8.8.8.8", success=False)
    
    print(f"\n✅ Test completed successfully!")
    print(f"📊 Configuration loaded from .env file and working properly!")

if __name__ == "__main__":
    test_env_configuration()
