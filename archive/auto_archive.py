#!/usr/bin/env python3
"""
Auto Archive Script
Moves unwanted/old files to the archive folder
"""

import os
import shutil
from pathlib import Path
from datetime import datetime

def move_to_archive():
    """Move unwanted files to archive folder"""
    
    # Files to move to archive (based on being test files, old versions, or temporary)
    files_to_archive = [
        # Test files
        'test_dashboard_connection.py',
        'test_email_notifications.py', 
        'test_final_demo.py',
        'test_final_email_notifications.py',
        'test_gcp_alerts.py',
        'test_gcp_realtime.py',
        'test_login_email.py',
        
        # Old demo versions
        'simple_presentation_demo.py',
        'run_demo_interactive.py',
        'demo_integrated_system.py',
        'complete_system_test.py',
        
        # Cleanup and diagnostic files
        'cleanup_alert_policies.py',
        'diagnose_email.py',
        'fix_gcp_email.py',
        'move_to_archive.py',
        
        # Email test files
        'quick_email_test.py',
        'simple_email_test.py',
        'local_email_notifier.py',
        
        # Utility files
        'unblock_utility.py',
        'cpu_stress_demo.py',
        'instant_incident.py',
        'create_real_incident.py',
        
        # Backup files
        'gcp_notifications_backup.json',
        
        # Old data files
        'current_anomaly_data.csv'
    ]
    
    base_dir = Path('/home/nikhi/Desktop/final year project/for upgrade/final')
    archive_dir = base_dir / 'archive'
    
    # Create archive directory if it doesn't exist
    archive_dir.mkdir(exist_ok=True)
    
    moved_files = []
    
    for file_name in files_to_archive:
        file_path = base_dir / file_name
        
        if file_path.exists():
            try:
                # Create destination path
                dest_path = archive_dir / file_name
                
                # If file already exists in archive, add timestamp
                if dest_path.exists():
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    name_parts = file_name.rsplit('.', 1)
                    if len(name_parts) == 2:
                        new_name = f"{name_parts[0]}_{timestamp}.{name_parts[1]}"
                    else:
                        new_name = f"{file_name}_{timestamp}"
                    dest_path = archive_dir / new_name
                
                # Move the file
                shutil.move(str(file_path), str(dest_path))
                moved_files.append(file_name)
                print(f"✅ Moved: {file_name} → archive/")
                
            except Exception as e:
                print(f"❌ Failed to move {file_name}: {e}")
        else:
            print(f"⚠️ File not found: {file_name}")
    
    print(f"\n📦 Archive complete! Moved {len(moved_files)} files to archive/")
    
    # Show remaining main files
    print("\n📋 Remaining core files:")
    core_files = [
        'README.md',
        'requirements.txt', 
        'gcp_incident_monitor.py',
        'enhanced_dashboard.py',
        'final_presentation_demo.py',
        'email_notifications.py',
        'admin_ip_manager.py',
        'gcp_time_formatter.py',
        'run_complete_presentation.py',
        'final_presentation_complete.py'
    ]
    
    for file_name in core_files:
        file_path = base_dir / file_name
        if file_path.exists():
            print(f"   ✅ {file_name}")
        else:
            print(f"   ❌ {file_name} (missing)")

if __name__ == "__main__":
    print("🗂️ AUTO ARCHIVE SCRIPT")
    print("=" * 40)
    move_to_archive()
