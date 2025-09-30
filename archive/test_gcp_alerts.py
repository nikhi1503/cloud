#!/usr/bin/env python3
"""
TEST GCP ALERT FUNCTIONALITY
Tests if GCP alerts are triggered when login attempts exceed the threshold
"""

import requests
import time
import json

def test_gcp_alert_trigger():
    """Test if GCP alerts are triggered when exceeding login attempts"""
    print("🚨 TESTING GCP ALERT FUNCTIONALITY")
    print("=" * 60)
    print()
    
    # Test email for attack simulation
    test_email = "test_attacker@malicious.com"
    base_url = "http://localhost:5001"
    
    print(f"🎯 Testing with email: {test_email}")
    print(f"🔗 Login system: {base_url}")
    print()
    
    # Get current threshold from admin panel
    try:
        print("📊 Getting current login threshold...")
        response = requests.get(f"{base_url}/security-status", timeout=5)
        if response.status_code == 200:
            print("✅ Connected to login security system")
        else:
            print("⚠️ Could not connect to security status")
    except Exception as e:
        print(f"❌ Connection error: {e}")
        return
    
    print()
    print("🚀 SIMULATING ATTACK TO TRIGGER GCP ALERT...")
    print("-" * 40)
    
    # Simulate multiple failed login attempts
    attempts = 8  # Exceed the default threshold of 5
    success_count = 0
    
    for i in range(attempts):
        try:
            print(f"   Attempt {i+1}/{attempts}...")
            
            response = requests.post(f"{base_url}/login", data={
                "email": test_email,
                "password": "wrong_password_attack"
            }, timeout=5)
            
            if response.status_code in [200, 403]:
                success_count += 1
                if response.status_code == 403:
                    print(f"   🚫 BLOCKED after attempt {i+1}")
                    break
            
            time.sleep(1)  # Wait between attempts
            
        except Exception as e:
            print(f"   ❌ Request failed: {e}")
    
    print()
    print("🔍 CHECKING GCP ALERT STATUS...")
    print("-" * 40)
    
    # Check for GCP alert logs
    try:
        # Look for GCP notification files
        import os
        
        if os.path.exists('gcp_notifications.json'):
            with open('gcp_notifications.json', 'r') as f:
                notifications = json.load(f)
            
            if notifications:
                print("✅ GCP notifications found!")
                latest = notifications[-1] if isinstance(notifications, list) else notifications
                print(f"   📧 Target: {latest.get('target_email', 'Unknown')}")
                print(f"   📅 Time: {latest.get('timestamp', 'Unknown')}")
                print(f"   🚨 Alert: {latest.get('alert_type', 'Unknown')}")
            else:
                print("⚠️ No GCP notifications found in file")
        else:
            print("⚠️ GCP notifications file not found")
        
        # Check security incidents
        if os.path.exists('security_incidents.json'):
            with open('security_incidents.json', 'r') as f:
                incidents = json.load(f)
            
            if incidents:
                print("✅ Security incidents logged!")
                latest = incidents[-1] if isinstance(incidents, list) else incidents
                print(f"   🎯 Email: {latest.get('email', 'Unknown')}")
                print(f"   🌍 IP: {latest.get('ip_address', 'Unknown')}")
                print(f"   ⏰ Time: {latest.get('timestamp', 'Unknown')}")
            else:
                print("⚠️ No security incidents found")
        else:
            print("⚠️ Security incidents file not found")
            
    except Exception as e:
        print(f"❌ Error checking logs: {e}")
    
    print()
    print("📋 GCP ALERT MECHANISM EXPLANATION:")
    print("-" * 40)
    print("✅ When login attempts exceed threshold (default: 5):")
    print("   1. 🚨 DDoS attack is detected")
    print("   2. 📧 Email alert is sent")
    print("   3. ☁️ GCP Alert Policy is triggered")
    print("   4. 📱 GCP sends notifications")
    print("   5. 💾 Incident is logged to security_incidents.json")
    print("   6. 💾 GCP notification saved to gcp_notifications.json")
    print()
    
    print("🎯 TO VERIFY GCP ALERTS ARE WORKING:")
    print("   1. Check Google Cloud Console > Monitoring > Alerting")
    print("   2. Look for 'Login Security Alert' policies")
    print("   3. Check notification channels (email/SMS)")
    print("   4. Monitor 'security_incidents.json' file")
    print()
    
    print("🎉 GCP ALERT TESTING COMPLETE!")
    print("=" * 60)

if __name__ == "__main__":
    test_gcp_alert_trigger()
