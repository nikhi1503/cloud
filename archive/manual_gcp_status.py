#!/usr/bin/env python3
"""
Manual GCP Status Checker - Based on Project Configuration
"""

import json
import os
from datetime import datetime

def check_configured_alerts():
    """Check what alert policies are configured based on project files"""
    print("📋 CONFIGURED ALERT POLICIES")
    print("=" * 50)
    
    alert_files = [
        'alert_policy_config.json',
        'cpu_utilization_policy.json',
        'updated_cpu_policy.json'
    ]
    
    found_policies = 0
    for file in alert_files:
        if os.path.exists(file):
            try:
                with open(file, 'r') as f:
                    policy = json.load(f)
                    found_policies += 1
                    print(f"✅ {found_policies}. {policy.get('displayName', 'Unnamed Policy')}")
                    print(f"   File: {file}")
                    print(f"   Enabled: {policy.get('enabled', 'Unknown')}")
                    if 'conditions' in policy:
                        for i, condition in enumerate(policy['conditions'], 1):
                            print(f"   Condition {i}: {condition.get('displayName', 'Unnamed')}")
                    print()
            except Exception as e:
                print(f"⚠️ Error reading {file}: {e}")
    
    if found_policies == 0:
        print("ℹ️ No alert policy configuration files found")
    
    return found_policies

def check_notification_config():
    """Check notification configuration"""
    print("📧 NOTIFICATION CONFIGURATION")
    print("=" * 50)
    
    # Check .env file for notification settings
    if os.path.exists('.env'):
        try:
            with open('.env', 'r') as f:
                env_content = f.read()
                
            if 'GMAIL_ADDRESS' in env_content:
                print("✅ Email notifications configured")
            if 'PHONE_NUMBER' in env_content:
                print("✅ SMS notifications configured")
            if 'GCP_PROJECT_ID' in env_content:
                print("✅ GCP project configured")
                
        except Exception as e:
            print(f"⚠️ Error reading .env: {e}")
    else:
        print("ℹ️ No .env file found")

def check_instance_creation_scripts():
    """Check what instance creation scripts are available"""
    print("🖥️ INSTANCE CREATION SCRIPTS")
    print("=" * 50)
    
    instance_scripts = [
        'create_gcp_instance.py',
        'create_gcp_anomaly.py', 
        'instant_panel_demo.py',
        'live_gcp_incident_demo.py'
    ]
    
    for script in instance_scripts:
        if os.path.exists(script):
            print(f"✅ {script}")
        else:
            print(f"❌ {script} (missing)")

def check_project_structure():
    """Check overall project status"""
    print("🏗️ PROJECT STATUS SUMMARY")
    print("=" * 50)
    print(f"📅 Check Time: {datetime.now()}")
    print(f"📁 Working Directory: {os.getcwd()}")
    print()
    
    # Count Python files
    py_files = [f for f in os.listdir('.') if f.endswith('.py')]
    print(f"🐍 Python Scripts: {len(py_files)}")
    
    # Count JSON config files
    json_files = [f for f in os.listdir('.') if f.endswith('.json')]
    print(f"⚙️ Configuration Files: {len(json_files)}")
    
    # Check key directories
    key_dirs = ['anomaly_detection', 'cloud_integration', 'data_ingestion', 'preprocessing', 'reporting']
    for dir_name in key_dirs:
        status = "✅" if os.path.exists(dir_name) else "❌"
        print(f"{status} {dir_name}/")

def main():
    print("🔍 GCP PROJECT STATUS CHECKER")
    print("=" * 60)
    print("📧 Email: nikhil19151915@gmail.com")
    print("📱 SMS: +916361659776") 
    print("🏗️ Project: mimetic-asset-462914-d9")
    print()
    
    check_project_structure()
    print()
    
    alert_count = check_configured_alerts()
    print()
    
    check_notification_config()
    print()
    
    check_instance_creation_scripts()
    print()
    
    print("=" * 60)
    print("📋 MANUAL VERIFICATION NEEDED:")
    print("1. Go to: https://console.cloud.google.com/compute/instances")
    print("2. Go to: https://console.cloud.google.com/monitoring/alerting")
    print("3. Go to: https://console.cloud.google.com/monitoring/dashboards")
    print()
    print(f"✅ Found {alert_count} configured alert policies")
    print("🔧 Run create scripts to deploy to GCP")

if __name__ == "__main__":
    main()
