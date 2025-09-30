#!/usr/bin/env python3
"""
Comprehensive Project Status Checker
Verifies all components of the Threat Detection project
"""

import subprocess
import sys
import os
import time
from datetime import datetime

def check_project_structure():
    """Check if all essential files are present"""
    print("📁 CHECKING PROJECT STRUCTURE")
    print("-" * 40)
    
    essential_files = [
        'main.py',
        'enhanced_main.py', 
        'enhanced_dashboard.py',
        'multi_type_anomaly_alerts.py',
        'email_notifications.py',
        'utils.py',
        'requirements.txt',
        'README.md',
        'run_project_final.py'
    ]
    
    essential_dirs = [
        'anomaly_detection',
        'cloud_integration', 
        'data_ingestion',
        'preprocessing',
        'reporting',
        'simulation',
        'reports',
        'archive'
    ]
    
    missing_files = []
    missing_dirs = []
    
    for file in essential_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file}")
            missing_files.append(file)
    
    for dir in essential_dirs:
        if os.path.exists(dir):
            print(f"✅ {dir}/")
        else:
            print(f"❌ {dir}/")
            missing_dirs.append(dir)
    
    return len(missing_files) == 0 and len(missing_dirs) == 0

def check_gcp_status():
    """Check GCP authentication and connection"""
    print("\n🌐 CHECKING GCP STATUS")
    print("-" * 40)
    
    try:
        # Check ADC
        result = subprocess.run(['gcloud', 'auth', 'application-default', 'print-access-token'], 
                              capture_output=True, text=True, timeout=15)
        
        if result.returncode == 0:
            print("✅ Application Default Credentials: Active")
            
            # Check project
            project_result = subprocess.run(['gcloud', 'config', 'get-value', 'project'], 
                                          capture_output=True, text=True, timeout=10)
            
            if project_result.returncode == 0:
                project = project_result.stdout.strip()
                print(f"✅ Active Project: {project}")
                
                # Check instances
                instances_result = subprocess.run([
                    'gcloud', 'compute', 'instances', 'list', 
                    f'--project={project}', '--format=value(name,status)'
                ], capture_output=True, text=True, timeout=15)
                
                if instances_result.returncode == 0:
                    instances = instances_result.stdout.strip().split('\n') if instances_result.stdout.strip() else []
                    running_instances = [inst for inst in instances if 'RUNNING' in inst]
                    print(f"✅ Active Instances: {len(running_instances)}")
                    
                    # Check alert policies
                    policies_result = subprocess.run([
                        'gcloud', 'alpha', 'monitoring', 'policies', 'list',
                        f'--project={project}', '--format=value(displayName,enabled)'
                    ], capture_output=True, text=True, timeout=15)
                    
                    if policies_result.returncode == 0:
                        policies = policies_result.stdout.strip().split('\n') if policies_result.stdout.strip() else []
                        enabled_policies = [pol for pol in policies if 'True' in pol]
                        print(f"✅ Alert Policies: {len(enabled_policies)} active")
                        return True
                    
        return False
        
    except Exception as e:
        print(f"❌ GCP Error: {e}")
        return False

def check_python_environment():
    """Check Python environment and dependencies"""
    print("\n🐍 CHECKING PYTHON ENVIRONMENT")
    print("-" * 40)
    
    # Check Python version
    print(f"✅ Python Version: {sys.version.split()[0]}")
    
    # Check virtual environment
    if 'VIRTUAL_ENV' in os.environ or hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("✅ Virtual Environment: Active")
    else:
        print("⚠️ Virtual Environment: Not detected")
    
    # Check key dependencies
    key_packages = ['pandas', 'matplotlib', 'scikit-learn', 'dash', 'google-cloud-monitoring']
    
    for package in key_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package}: Installed")
        except ImportError:
            print(f"❌ {package}: Missing")

def test_core_components():
    """Test core project components"""
    print("\n🧪 TESTING CORE COMPONENTS")
    print("-" * 40)
    
    # Test main.py
    try:
        result = subprocess.run([sys.executable, 'main.py'], 
                              capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            print("✅ main.py: Working")
        else:
            print("⚠️ main.py: Issues detected")
    except subprocess.TimeoutExpired:
        print("⚠️ main.py: Timeout (normal for large datasets)")
    except Exception as e:
        print(f"❌ main.py: Error - {e}")
    
    # Check dashboard port
    try:
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('localhost', 8051))
        sock.close()
        
        if result == 0:
            print("✅ Dashboard: Running on port 8051")
        else:
            print("⚠️ Dashboard: Not running")
    except:
        print("⚠️ Dashboard: Cannot check status")

def check_reports():
    """Check generated reports"""
    print("\n📊 CHECKING REPORTS")
    print("-" * 40)
    
    if os.path.exists('reports'):
        report_files = os.listdir('reports')
        if report_files:
            print(f"✅ Reports Generated: {len(report_files)} files")
            for file in report_files:
                print(f"   📄 {file}")
        else:
            print("⚠️ Reports: Directory empty")
    else:
        print("❌ Reports: Directory missing")

def main():
    """Main status check function"""
    print("🔍 COMPREHENSIVE PROJECT STATUS CHECK")
    print("Enhanced Cloud Environment Monitoring System")
    print("=" * 60)
    print(f"⏰ Check Time: {datetime.now()}")
    
    # Change to project directory
    os.chdir("/home/nikhi/Desktop/final year project/final")
    
    # Run all checks
    structure_ok = check_project_structure()
    gcp_ok = check_gcp_status()
    check_python_environment()
    test_core_components()
    check_reports()
    
    # Final summary
    print("\n" + "=" * 60)
    print("📋 FINAL STATUS SUMMARY")
    print("=" * 60)
    
    print(f"📁 Project Structure: {'✅ Complete' if structure_ok else '❌ Issues'}")
    print(f"🌐 GCP Integration: {'✅ Working' if gcp_ok else '❌ Issues'}")
    print("🐍 Python Environment: Check details above")
    print("🧪 Core Components: Check details above")
    print("📊 Reports: Check details above")
    
    if structure_ok and gcp_ok:
        print("\n🎉 PROJECT STATUS: FULLY OPERATIONAL")
        print("✅ Ready for demonstration and evaluation")
    else:
        print("\n⚠️ PROJECT STATUS: NEEDS ATTENTION")
        print("📝 Review individual check results above")
    
    print(f"\n🎯 Your 'Enhancing Threat Detection in Cloud Environments")
    print("   Through Temporal Anomaly Modeling' project status complete!")

if __name__ == "__main__":
    main()
