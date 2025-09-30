#!/usr/bin/env python3
"""
Test script to verify GCP real-time data integration
"""

import requests
import time
import json

def test_gcp_alerts():
    """Test GCP alerts with failed login attempts"""
    print("🧪 Testing GCP Real-time Data Integration")
    print("=" * 50)
    
    login_url = "http://localhost:5001/login"
    
    # Test data for simulating attacks
    test_attempts = [
        {"email": "test@realtime.com", "password": "wrong1"},
        {"email": "test@realtime.com", "password": "wrong2"},
        {"email": "test@realtime.com", "password": "wrong3"},
        {"email": "test@realtime.com", "password": "wrong4"},
        {"email": "test@realtime.com", "password": "wrong5"},
        {"email": "test@realtime.com", "password": "wrong6"},  # This should trigger alert
    ]
    
    print(f"🎯 Testing with {len(test_attempts)} failed login attempts...")
    print(f"📍 Target: {login_url}")
    
    for i, attempt in enumerate(test_attempts, 1):
        print(f"\n📝 Attempt {i}: {attempt['email']}")
        
        try:
            response = requests.post(login_url, data=attempt, timeout=10)
            print(f"   Response: {response.status_code}")
            
            if i >= 5:  # After 5th attempt, expect blocking
                if response.status_code == 403:
                    print(f"   ✅ Blocked after {i} attempts (Expected)")
                    break
                else:
                    print(f"   ⚠️ Not blocked yet, continuing...")
                    
        except Exception as e:
            print(f"   ❌ Request failed: {e}")
        
        # Small delay between attempts
        time.sleep(1)
    
    print(f"\n📊 Test completed!")
    print(f"✅ Check terminal output for GCP alert status")
    
    # Check if local files were created
    local_files = [
        "gcp_notifications.json",
        "gcp_security_incidents.json", 
        "auth/auth_attempts.json",
        "auth/security_incidents.json"
    ]
    
    print(f"\n📁 Checking local data files:")
    for file_path in local_files:
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
                print(f"   ✅ {file_path}: {len(data)} entries")
        except FileNotFoundError:
            print(f"   ⚠️ {file_path}: Not found")
        except Exception as e:
            print(f"   ❌ {file_path}: Error - {e}")

if __name__ == "__main__":
    test_gcp_alerts()
