#!/usr/bin/env python3
"""
Demo: Login Attempts Threshold Configuration
Shows how to configure and test different login attempt thresholds
"""

import sys
import os
import time
from datetime import datetime

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from login_security import LoginSecurityMonitor

def demo_configurable_threshold():
    """Demonstrate configurable login attempts threshold"""
    print("⚙️ CONFIGURABLE LOGIN ATTEMPTS THRESHOLD DEMO")
    print("=" * 60)
    
    # Initialize security monitor
    monitor = LoginSecurityMonitor()
    
    print(f"📊 Current Configuration:")
    print(f"   Max Attempts: {monitor.max_attempts}")
    print(f"   Time Window: {monitor.time_window} seconds (5 minutes)")
    
    # Test updating threshold
    print(f"\n🔧 Testing Threshold Updates:")
    
    # Test valid update
    success, message = monitor.update_max_attempts(3)
    print(f"   Update to 3: {'✅' if success else '❌'} {message}")
    
    # Test invalid updates
    success, message = monitor.update_max_attempts(0)
    print(f"   Update to 0: {'✅' if success else '❌'} {message}")
    
    success, message = monitor.update_max_attempts(100)
    print(f"   Update to 100: {'✅' if success else '❌'} {message}")
    
    success, message = monitor.update_max_attempts("invalid")
    print(f"   Update to 'invalid': {'✅' if success else '❌'} {message}")
    
    # Reset to 3 for testing
    monitor.update_max_attempts(3)
    print(f"\n🎯 Testing with threshold = {monitor.max_attempts} attempts")
    
    # Test attack with new threshold
    test_email = "test@example.com"
    test_ip = "203.0.113.100"
    
    print(f"\n🚨 Simulating {monitor.max_attempts + 1} failed login attempts:")
    
    for i in range(monitor.max_attempts + 1):
        print(f"   Attempt {i+1}: ", end="")
        result = monitor.record_login_attempt(
            email=test_email,
            ip_address=test_ip,
            success=False
        )
        
        if result['blocked']:
            print(f"🚨 BLOCKED! Attack detected at attempt {i+1}")
            break
        else:
            print(f"✅ Recorded")
        
        time.sleep(0.3)
    
    # Check results
    is_blocked, reason = monitor.is_blocked(test_email, test_ip)
    print(f"\n📊 Results:")
    print(f"   Email blocked: {test_email in monitor.blocked_emails}")
    print(f"   IP blocked: {test_ip in monitor.blocked_ips}")
    print(f"   Block reason: {reason if is_blocked else 'Not blocked'}")
    
    # Test different thresholds
    print(f"\n🔄 Testing Different Thresholds:")
    
    thresholds_to_test = [1, 2, 5, 10]
    
    for threshold in thresholds_to_test:
        monitor.update_max_attempts(threshold)
        monitor.unblock_all_entities()  # Clear previous blocks
        
        print(f"\n   Threshold: {threshold} attempts")
        
        test_email_new = f"test{threshold}@example.com"
        test_ip_new = f"203.0.113.{100 + threshold}"
        
        # Test exactly at threshold
        for i in range(threshold):
            monitor.record_login_attempt(test_email_new, test_ip_new, success=False)
        
        is_blocked_at, _ = monitor.is_blocked(test_email_new, test_ip_new)
        print(f"   At {threshold} attempts: {'Blocked' if is_blocked_at else 'Not blocked'}")
        
        # Test one more attempt
        monitor.record_login_attempt(test_email_new, test_ip_new, success=False)
        is_blocked_over, _ = monitor.is_blocked(test_email_new, test_ip_new)
        print(f"   At {threshold + 1} attempts: {'Blocked' if is_blocked_over else 'Not blocked'}")

def demo_admin_panel_integration():
    """Demonstrate admin panel integration"""
    print(f"\n🔧 ADMIN PANEL INTEGRATION DEMO")
    print("=" * 60)
    
    print(f"🌐 Admin Panel Features:")
    print(f"   • View current login threshold")
    print(f"   • Update threshold via web interface")
    print(f"   • Real-time threshold display")
    print(f"   • Validation and error handling")
    
    print(f"\n📋 How to Access:")
    print(f"   1. Start web app: python3 login_app.py")
    print(f"   2. Login as admin: admin@project.com / admin123")
    print(f"   3. Go to admin panel: http://localhost:5001/admin")
    print(f"   4. Look for 'Security Settings' section")
    print(f"   5. Update 'Max Login Attempts' field")
    
    print(f"\n⚙️ Available Settings:")
    print(f"   • Min threshold: 1 attempt")
    print(f"   • Max threshold: 50 attempts")
    print(f"   • Current default: 5 attempts")
    print(f"   • Time window: 5 minutes (fixed)")

def demo_practical_scenarios():
    """Demonstrate practical security scenarios"""
    print(f"\n🎯 PRACTICAL SECURITY SCENARIOS")
    print("=" * 60)
    
    scenarios = [
        {
            "name": "High Security Environment",
            "threshold": 2,
            "description": "Banks, financial institutions - very low tolerance"
        },
        {
            "name": "Standard Corporate",
            "threshold": 5,
            "description": "Most corporate environments - balanced security"
        },
        {
            "name": "Public Services",
            "threshold": 10,
            "description": "Public websites - higher tolerance for user errors"
        },
        {
            "name": "Development/Testing",
            "threshold": 20,
            "description": "Development environments - minimal blocking"
        }
    ]
    
    monitor = LoginSecurityMonitor()
    
    for scenario in scenarios:
        print(f"\n📋 {scenario['name']}:")
        print(f"   Threshold: {scenario['threshold']} attempts")
        print(f"   Use case: {scenario['description']}")
        
        # Update and test
        monitor.update_max_attempts(scenario['threshold'])
        print(f"   ✅ Configured successfully")

def main():
    """Main demo function"""
    print("⚙️ LOGIN ATTEMPTS THRESHOLD CONFIGURATION DEMO")
    print("=" * 80)
    print(f"🕐 Demo started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    try:
        # Demo 1: Basic threshold configuration
        demo_configurable_threshold()
        
        # Demo 2: Admin panel integration
        demo_admin_panel_integration()
        
        # Demo 3: Practical scenarios
        demo_practical_scenarios()
        
        print("\n🎉 THRESHOLD CONFIGURATION DEMO COMPLETE!")
        print("=" * 80)
        print("✅ Features demonstrated:")
        print("   • ⚙️ Configurable login attempts threshold")
        print("   • 🔧 Admin panel threshold editor")
        print("   • ✅ Input validation and error handling")
        print("   • 🎯 Practical security scenarios")
        print("   • 📊 Real-time threshold testing")
        print()
        print("🚀 Your login security system now has configurable thresholds!")
        
    except KeyboardInterrupt:
        print("\n⏹️ Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
