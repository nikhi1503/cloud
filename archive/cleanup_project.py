#!/usr/bin/env python3
"""
Project File Cleanup - Move Unnecessary Files to Archive
Identifies and moves non-essential files to archive folder
"""

import os
import shutil
from pathlib import Path

def analyze_and_archive_files():
    print("🗂️ ANALYZING PROJECT FILES FOR CLEANUP")
    print("=" * 50)
    
    project_root = "/home/nikhi/Desktop/final year project/final"
    archive_dir = os.path.join(project_root, "archive")
    
    # Ensure archive directory exists
    os.makedirs(archive_dir, exist_ok=True)
    
    # CORE ESSENTIAL FILES (keep in main directory)
    essential_files = {
        # Main project files
        'main.py',
        'enhanced_main.py', 
        'run_complete_project_fixed.py',
        'requirements.txt',
        'README.md',
        'utils.py',
        
        # Core modules
        'anomaly_detection/',
        'cloud_integration/',
        'data_ingestion/',
        'preprocessing/',
        'reporting/',
        'simulation/',
        
        # Configuration
        '.env',
        '.env.template',
        '.gitignore',
        '.github/',
        '__pycache__/',
        '.venv/',
        
        # Essential dashboards and alerts
        'enhanced_dashboard.py',
        'multi_type_anomaly_alerts.py',
        'email_notifications.py',
        
        # Essential data
        'normal_traffic_data.csv',
        'attack_scenario_data.csv',
        'reports/',
        
        # Project documentation
        'PROJECT_OVERVIEW.md',
        'CORE_FILES.txt'
    }
    
    # FILES TO ARCHIVE (move to archive folder)
    files_to_archive = [
        # Temporary/test files
        'add_notifications.py',
        'add_notifications_to_policy.py',
        'check_realtime_cloud.py',
        'create_alert_instance.py',
        'create_alert_policy.py', 
        'create_gcp_anomaly.py',
        'create_gcp_instance.py',
        'create_monitoring_instance.py',
        'create_simple_instance.py',
        'create_test_alert.py',
        'fix_instance_alerts.py',
        
        # Duplicate/old versions
        'dashboard.py',  # replaced by enhanced_dashboard.py
        'run_complete_project.py',  # replaced by run_complete_project_fixed.py
        'run.sh',
        'setup.sh',
        
        # Test and demonstration scripts
        'demonstrate_alerts.py',
        'demonstrate_anomaly_types.py',
        'generate_real_anomaly.py',
        'real_gcp_metrics.py',
        'simulate_cpu_spike.py',
        'test_notifications.py',
        'trigger_anomaly_alerts.py',
        'trigger_gcp_incident.py',
        'trigger_panel_alert.py',
        'trigger_sms_alert.py',
        
        # Configuration files (can be regenerated)
        'alert_policy_config.json',
        'anomaly_simulation.json',
        'cpu_utilization_policy.json',
        'test_alert_policy.json',
        'updated_alert_policy.json',
        'updated_cpu_policy.json',
        
        # GCP specific utilities
        'gcp_alert_policy_creator.py',
        'anomaly_simulator.py',
        
        # Analysis documents (keep archived for reference)
        'ANOMALY_TYPES_ANALYSIS.md',
        'MULTI_TYPE_ANOMALY_ALERTS.md'
    ]
    
    print("📋 ESSENTIAL FILES (keeping in main directory):")
    for file in sorted(essential_files):
        if os.path.exists(os.path.join(project_root, file)):
            print(f"  ✅ {file}")
    
    print(f"\n📦 ARCHIVING NON-ESSENTIAL FILES:")
    archived_count = 0
    
    for file in files_to_archive:
        source_path = os.path.join(project_root, file)
        if os.path.exists(source_path):
            dest_path = os.path.join(archive_dir, file)
            
            try:
                # Create subdirectories in archive if needed
                os.makedirs(os.path.dirname(dest_path), exist_ok=True)
                
                # Move file to archive
                shutil.move(source_path, dest_path)
                print(f"  📁 {file} → archive/")
                archived_count += 1
                
            except Exception as e:
                print(f"  ❌ Error archiving {file}: {e}")
        else:
            print(f"  ⚠️ {file} not found")
    
    print(f"\n✅ CLEANUP COMPLETE!")
    print(f"📊 Files archived: {archived_count}")
    print(f"📂 Archive location: {archive_dir}")
    
    # Show final project structure
    print(f"\n📁 FINAL CLEAN PROJECT STRUCTURE:")
    
    remaining_files = []
    for item in os.listdir(project_root):
        if item != 'archive' and not item.startswith('.'):
            remaining_files.append(item)
    
    for file in sorted(remaining_files):
        if os.path.isdir(os.path.join(project_root, file)):
            print(f"  📂 {file}/")
        else:
            print(f"  📄 {file}")
    
    print(f"\n🎯 Your project is now clean and organized!")
    print(f"💡 All non-essential files are safely stored in archive/ folder")

if __name__ == "__main__":
    analyze_and_archive_files()
