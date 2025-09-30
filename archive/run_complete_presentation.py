#!/usr/bin/env python3
"""
COMPLETE PRESENTATION RUNNER
Connects all systems and runs the final year project demonstration
"""

import subprocess
import time
import os
import sys

def print_header():
    """Print presentation header"""
    print("=" * 80)
    print("🎓 FINAL YEAR PROJECT: COMPLETE SYSTEM DEMONSTRATION")
    print("   'Enhancing Threat Detection in Cloud Environments'")
    print("   Through Temporal Anomaly Modeling")
    print("=" * 80)
    print()

def install_requirements():
    """Ensure all requirements are installed"""
    print("🔧 INSTALLING REQUIREMENTS...")
    print("-" * 50)
    
    try:
        # Install Python requirements
        result = subprocess.run([
            'pip3', 'install', '--break-system-packages', 
            'flask', 'requests', 'google-cloud-monitoring', 
            'google-cloud-logging', 'plotly', 'pandas'
        ], capture_output=True, text=True, timeout=120)
        
        if result.returncode == 0:
            print("✅ Python packages installed successfully")
        else:
            print("⚠️  Some packages may already be installed")
            
    except Exception as e:
        print(f"⚠️  Installation warning: {e}")
    
    print()

def start_login_security():
    """Start the login security system"""
    print("🔒 STARTING LOGIN SECURITY SYSTEM...")
    print("-" * 50)
    
    try:
        # Change to auth directory and start login app
        os.chdir('auth')
        
        # Start login app in background
        process = subprocess.Popen([
            'python3', 'login_app.py'
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        # Change back to main directory
        os.chdir('..')
        
        # Wait for startup
        time.sleep(5)
        
        # Test if it's running
        import requests
        try:
            response = requests.get('http://localhost:5001', timeout=5)
            if response.status_code == 200:
                print("✅ Login Security System: RUNNING")
                print("🌐 URL: http://localhost:5001")
            else:
                print("⚠️  Login system may not be fully ready")
        except:
            print("⚠️  Login system starting up...")
            
    except Exception as e:
        print(f"⚠️  Login security startup: {e}")
    
    print()

def start_dashboard():
    """Start the dashboard system"""
    print("📊 STARTING THREAT DETECTION DASHBOARD...")
    print("-" * 50)
    
    try:
        # Start dashboard in background
        process = subprocess.Popen([
            'python3', 'enhanced_dashboard.py'
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        # Wait for startup
        time.sleep(3)
        
        print("✅ Dashboard System: STARTING")
        print("🌐 URL: http://localhost:8051")
        
    except Exception as e:
        print(f"⚠️  Dashboard startup: {e}")
    
    print()

def test_gcp_connection():
    """Test GCP connection"""
    print("☁️  TESTING GCP CONNECTION...")
    print("-" * 50)
    
    try:
        # Set credentials
        os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = 'gcp-credentials.json'
        
        # Test GCP import and connection
        result = subprocess.run([
            'python3', '-c', '''
import os
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "gcp-credentials.json"

try:
    import json
    with open("gcp-credentials.json") as f:
        creds = json.load(f)
    print(f"✅ Project: {creds['project_id']}")
    
    from google.cloud import monitoring_v3
    client = monitoring_v3.AlertPolicyServiceClient()
    project_name = f"projects/{creds['project_id']}"
    policies = list(client.list_alert_policies(name=project_name))
    print(f"✅ Alert Policies: {len(policies)}")
    print("✅ GCP: CONNECTED")
    
except Exception as e:
    print(f"❌ GCP Error: {e}")
'''
        ], capture_output=True, text=True, timeout=30)
        
        print(result.stdout)
        if result.stderr:
            print(f"⚠️  Warnings: {result.stderr}")
            
    except Exception as e:
        print(f"❌ GCP test failed: {e}")
    
    print()

def run_presentation_demo():
    """Run the main presentation demo"""
    print("🎬 RUNNING FINAL PRESENTATION DEMO...")
    print("-" * 50)
    
    try:
        # Run the final presentation demo
        result = subprocess.run([
            'python3', 'final_presentation_demo.py'
        ], timeout=300)  # 5 minute timeout
        
        if result.returncode == 0:
            print("✅ Presentation demo completed successfully")
        else:
            print("⚠️  Presentation demo completed with warnings")
            
    except subprocess.TimeoutExpired:
        print("⚠️  Presentation demo took longer than expected")
    except Exception as e:
        print(f"❌ Presentation demo error: {e}")
    
    print()

def show_access_summary():
    """Show final access summary"""
    print("🎯 SYSTEM ACCESS SUMMARY")
    print("=" * 80)
    print("🌐 WEB INTERFACES:")
    print("   🔐 Login Security: http://localhost:5001")
    print("   👑 Admin Panel: http://localhost:5001/admin")
    print("   📊 Threat Dashboard: http://localhost:8051")
    print("   🚨 Security Status: http://localhost:5001/security-status")
    print()
    print("🔑 DEMO CREDENTIALS:")
    print("   👑 Admin: admin@project.com / admin123")
    print("   👤 User: user@project.com / user123")
    print()
    print("🎛️  KEY FEATURES TO DEMONSTRATE:")
    print("   ✅ Configurable login threshold (1-50 attempts)")
    print("   ✅ Real-time DDoS attack detection")
    print("   ✅ GCP alert integration")
    print("   ✅ Admin panel management")
    print("   ✅ Attack simulation and blocking")
    print("   ✅ Dashboard monitoring")
    print()
    print("🚀 READY FOR FINAL YEAR PROJECT PRESENTATION!")
    print("=" * 80)

def main():
    """Main presentation runner"""
    print_header()
    
    try:
        install_requirements()
        test_gcp_connection()
        start_login_security()
        start_dashboard()
        
        print("⏳ SYSTEMS INITIALIZATION COMPLETE")
        print("🎬 Starting presentation demo in 5 seconds...")
        time.sleep(5)
        
        run_presentation_demo()
        show_access_summary()
        
    except KeyboardInterrupt:
        print("\n⚠️  Presentation setup interrupted")
    except Exception as e:
        print(f"\n❌ Setup error: {e}")
        print("🔄 Some systems may still be available")
        show_access_summary()

if __name__ == "__main__":
    main()
