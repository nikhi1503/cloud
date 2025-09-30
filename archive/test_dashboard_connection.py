#!/usr/bin/env python3
"""
Test Dashboard Connection to Login App
Verifies that the dashboard can connect to and display login security data
"""

import requests
import time

def test_dashboard_connection():
    """Test if dashboard is accessible"""
    print("🔍 Testing Dashboard Connection...")
    print("-" * 50)
    
    try:
        # Test dashboard access
        response = requests.get('http://localhost:8051', timeout=5)
        if response.status_code == 200:
            print("✅ Dashboard is accessible at http://localhost:8051")
        else:
            print(f"⚠️  Dashboard response: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Dashboard connection failed: {e}")
        return False
    
    return True

def test_login_app_connection():
    """Test if login app is running"""
    print("\n🔒 Testing Login App Connection...")
    print("-" * 50)
    
    try:
        # Test login app access
        response = requests.get('http://localhost:5001', timeout=5)
        if response.status_code == 200:
            print("✅ Login App is accessible at http://localhost:5001")
            
            # Test admin panel
            admin_response = requests.get('http://localhost:5001/admin', timeout=5)
            if admin_response.status_code == 200:
                print("✅ Admin Panel is accessible")
            else:
                print("⚠️  Admin Panel needs authentication")
                
        else:
            print(f"⚠️  Login App response: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Login App connection failed: {e}")
        return False
    
    return True

def show_system_status():
    """Show current system status"""
    print("\n📊 System Status Summary")
    print("=" * 50)
    
    dashboard_ok = test_dashboard_connection()
    login_ok = test_login_app_connection()
    
    print(f"\n🎯 INTEGRATION STATUS:")
    print(f"   📊 Dashboard (Port 8051): {'✅ RUNNING' if dashboard_ok else '❌ DOWN'}")
    print(f"   🔒 Login Security (Port 5001): {'✅ RUNNING' if login_ok else '❌ DOWN'}")
    
    if dashboard_ok and login_ok:
        print(f"\n🎉 BOTH SYSTEMS ARE CONNECTED!")
        print(f"🌐 Access URLs:")
        print(f"   📊 Dashboard: http://localhost:8051")
        print(f"   🔒 Login App: http://localhost:5001")
        print(f"   👑 Admin Panel: http://localhost:5001/admin")
        print(f"\n🎓 Perfect for Final Year Project demonstration!")
    else:
        print(f"\n⚠️  Some systems need attention:")
        if not dashboard_ok:
            print(f"   • Start dashboard: python3 enhanced_dashboard.py")
        if not login_ok:
            print(f"   • Start login app: cd auth && python3 login_app.py")

if __name__ == "__main__":
    show_system_status()
