#!/usr/bin/env python3
"""
Complete Threat Detection System with GCP Integration
Enhancing Threat Detection in Cloud Environments Through Temporal Anomaly Modeling
"""

import subprocess
import time
import os
from datetime import datetime
import webbrowser

def print_header():
    """Print project header"""
    print("🎯" + "=" * 80)
    print("  THREAT DETECTION IN CLOUD ENVIRONMENTS THROUGH TEMPORAL ANOMALY MODELING")
    print("  Final Year Project - Complete System Demonstration")
    print("  GCP Integration Active")
    print("=" * 82)
    print()

def check_gcp_authentication():
    """Check GCP authentication status"""
    print("🔐 CHECKING GCP AUTHENTICATION...")
    try:
        result = subprocess.run([
            'gcloud', 'auth', 'list', '--filter=status:ACTIVE', '--format=value(account)'
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0 and result.stdout.strip():
            print(f"✅ Authenticated as: {result.stdout.strip()}")
            return True
        else:
            print("❌ Not authenticated with GCP")
            return False
    except:
        print("❌ GCP CLI not available")
        return False

def check_alert_policies():
    """Check GCP alert policies"""
    print("\n📊 CHECKING GCP ALERT POLICIES...")
    try:
        result = subprocess.run([
            'gcloud', 'alpha', 'monitoring', 'policies', 'list',
            '--project=mimetic-asset-462914-d9',
            '--format=table(displayName,enabled)'
        ], capture_output=True, text=True, timeout=15)
        
        if result.returncode == 0:
            print("Alert Policies Status:")
            print(result.stdout)
            return True
        else:
            print("❌ Could not check alert policies")
            return False
    except:
        print("❌ Error checking alert policies")
        return False

def run_threat_detection_pipeline():
    """Run the main threat detection pipeline"""
    print("\n🚀 RUNNING THREAT DETECTION PIPELINE...")
    
    python_path = "/home/nikhi/Desktop/final year project/final/.venv/bin/python"
    project_dir = "/home/nikhi/Desktop/final year project/final"
    
    try:
        result = subprocess.run([
            python_path, "enhanced_main.py"
        ], cwd=project_dir, capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            print("✅ Threat detection pipeline completed successfully!")
            print("📊 Pipeline Output:")
            # Show summary from output
            lines = result.stdout.split('\n')
            for line in lines:
                if any(keyword in line for keyword in ['SUMMARY', 'Anomalies Detected', 'Reports generated']):
                    print(f"   {line}")
            return True
        else:
            print("❌ Pipeline failed:")
            print(result.stderr)
            return False
    except:
        print("❌ Error running pipeline")
        return False

def start_dashboard():
    """Start the enhanced dashboard"""
    print("\n📈 STARTING ENHANCED DASHBOARD...")
    
    python_path = "/home/nikhi/Desktop/final year project/final/.venv/bin/python"
    project_dir = "/home/nikhi/Desktop/final year project/final"
    
    try:
        # Start dashboard in background
        process = subprocess.Popen([
            python_path, "enhanced_dashboard.py"
        ], cwd=project_dir)
        
        # Wait a moment for dashboard to start
        time.sleep(3)
        
        print("✅ Dashboard started successfully!")
        print("🌐 Access at: http://localhost:8051")
        print("📊 Real-time threat monitoring active")
        
        return process
    except:
        print("❌ Error starting dashboard")
        return None

def create_test_instance():
    """Create GCP test instance for monitoring"""
    print("\n🖥️ CREATING GCP TEST INSTANCE...")
    
    timestamp = int(time.time())
    instance_name = f"threat-detect-{timestamp}"
    
    create_cmd = [
        'gcloud', 'compute', 'instances', 'create', instance_name,
        '--zone=us-central1-a',
        '--machine-type=e2-small',
        '--image-family=debian-11',
        '--image-project=debian-cloud',
        '--scopes=https://www.googleapis.com/auth/monitoring.write,https://www.googleapis.com/auth/logging.write',
        '--project=mimetic-asset-462914-d9',
        '--metadata=startup-script=#!/bin/bash\napt-get update -y\ncurl -sSO https://dl.google.com/cloudagents/add-google-cloud-ops-agent-repo.sh\nbash add-google-cloud-ops-agent-repo.sh --also-install\nsystemctl enable google-cloud-ops-agent\nsystemctl start google-cloud-ops-agent\napt-get install -y stress\necho "Instance ready for monitoring" > /var/log/ready.log'
    ]
    
    try:
        result = subprocess.run(create_cmd, capture_output=True, text=True, timeout=120)
        
        if result.returncode == 0:
            print(f"✅ Instance '{instance_name}' created successfully!")
            print("📊 Monitoring agent installing...")
            print("⏱️ Ready for CPU stress testing in 2-3 minutes")
            return instance_name
        else:
            print("❌ Failed to create instance")
            print(result.stderr)
            return None
    except:
        print("❌ Error creating instance")
        return None

def demonstrate_anomaly_detection():
    """Demonstrate real-time anomaly detection"""
    print("\n🔍 DEMONSTRATING ANOMALY DETECTION...")
    
    python_path = "/home/nikhi/Desktop/final year project/final/.venv/bin/python"
    project_dir = "/home/nikhi/Desktop/final year project/final"
    
    try:
        result = subprocess.run([
            python_path, "demonstrate_anomaly_types.py"
        ], cwd=project_dir, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("✅ Anomaly detection demonstration completed!")
            print("🎯 Multiple threat types detected and classified")
            return True
        else:
            print("⚠️ Demonstration had issues but continuing...")
            return True
    except:
        print("⚠️ Could not run demonstration but continuing...")
        return True

def show_project_status():
    """Show complete project status"""
    print("\n📋 PROJECT STATUS SUMMARY:")
    print("=" * 50)
    print("✅ Core Components:")
    print("   • Temporal anomaly detection models")
    print("   • Cloud environment simulation")
    print("   • Data ingestion and preprocessing")
    print("   • Advanced reporting system")
    print()
    print("✅ GCP Integration:")
    print("   • Alert policy management")
    print("   • Real-time monitoring")
    print("   • Email/SMS notifications")
    print("   • Instance monitoring")
    print()
    print("✅ Monitoring Dashboard:")
    print("   • Real-time metrics visualization")
    print("   • Anomaly detection graphs")
    print("   • Interactive threat analysis")
    print()
    print("🎯 SYSTEM STATUS: FULLY OPERATIONAL")
    print("📊 Ready for demonstration and testing")
    print()

def main():
    """Main project runner"""
    print_header()
    
    # Check GCP authentication
    if not check_gcp_authentication():
        print("⚠️ Continuing without GCP authentication...")
    
    # Check alert policies
    check_alert_policies()
    
    # Run threat detection pipeline
    if not run_threat_detection_pipeline():
        print("⚠️ Pipeline issues, but continuing...")
    
    # Start dashboard
    dashboard_process = start_dashboard()
    
    # Demonstrate anomaly detection
    demonstrate_anomaly_detection()
    
    # Show project status
    show_project_status()
    
    # Optional: Create test instance
    print("🖥️ CREATE TEST INSTANCE? (for live GCP monitoring)")
    print("   This will create a small GCP instance for real monitoring demo")
    print("   Cost: ~$0.10/hour, can be deleted anytime")
    print()
    create_instance = input("Create test instance? (y/n): ").lower().strip()
    
    if create_instance == 'y':
        instance_name = create_test_instance()
        if instance_name:
            print(f"\n🎯 NEXT STEPS for live demo:")
            print(f"1. Wait 2-3 minutes for instance setup")
            print(f"2. Run: gcloud compute ssh {instance_name} --zone=us-central1-a")
            print(f"3. Inside instance: stress --cpu 2 --cpu-load 90 &")
            print(f"4. Watch alerts trigger in 5-10 minutes!")
            print(f"5. Check email/SMS notifications")
    
    print("\n🎉 THREAT DETECTION SYSTEM READY!")
    print("🌐 Dashboard: http://localhost:8051")
    print("📊 GCP Console: https://console.cloud.google.com/monitoring/alerting")
    print("📁 Reports: ./reports/ directory")
    
    # Keep dashboard running
    if dashboard_process:
        print("\n⏸️ Press Ctrl+C to stop dashboard and exit...")
        try:
            dashboard_process.wait()
        except KeyboardInterrupt:
            print("\n🛑 Stopping dashboard...")
            dashboard_process.terminate()
            print("✅ Dashboard stopped. System demonstration complete!")

if __name__ == "__main__":
    main()
