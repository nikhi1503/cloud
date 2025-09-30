#!/usr/bin/env python3
"""
Script to move unwanted files to the archive directory
Identifies and moves test files, demo files, and backup files
"""

import os
import shutil
from datetime import datetime

def create_archive_if_not_exists():
    """Create archive directory if it doesn't exist"""
    archive_dir = "archive"
    if not os.path.exists(archive_dir):
        os.makedirs(archive_dir)
    return archive_dir

def is_unwanted_file(filename):
    """Check if file is considered unwanted"""
    unwanted_patterns = [
        'test_', 'demo_', '_demo', 
        'backup', 'unused', 'temp',
        'fix_', 'cleanup_', '_old',
        'instant_', 'create_real_',
        'cpu_stress_', 'run_demo_',
        'sample_', '_example', '_template',
        'mock_', '_simulation', '_simulator'
    ]
    
    # Files that are definitely for testing/demo
    specific_files = {
        'test_final_demo.py',
        'test_gcp_realtime.py',
        'fix_gcp_email.py',
        'cleanup_alert_policies.py',
        'cpu_stress_demo.py',
        'create_real_incident.py',
        'instant_incident.py',
        'run_demo_interactive.py',
        'final_presentation_demo.py',  # Keep only final_presentation_complete.py
        'current_anomaly.json',        # This is temporary data
        'current_anomaly_data.csv',    # This is temporary data
        'ENHANCED_LOGIN_SECURITY_SUMMARY.md',  # This is a temporary summary
        'RUNNABLE_FILES_GUIDE.txt',    # This is documentation that can be merged into README
        'security_incidents.json',      # This is temporary incident data
    }
    
    if filename in specific_files:
        return True
        
    return any(pattern in filename.lower() for pattern in unwanted_patterns)

def move_unwanted_files():
    """Move unwanted files to archive directory"""
    archive_dir = create_archive_if_not_exists()
    root_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Track moved files
    moved_files = []
    
    # First, list all files to be moved
    for dirpath, dirnames, filenames in os.walk(root_dir):
        # Skip the archive directory itself and virtual environment
        if '.venv' in dirpath or 'archive' in dirpath or '.git' in dirpath:
            continue
            
        for filename in filenames:
            if is_unwanted_file(filename):
                src_path = os.path.join(dirpath, filename)
                # Make the path relative to root_dir
                rel_path = os.path.relpath(src_path, root_dir)
                dst_path = os.path.join(archive_dir, rel_path)
                
                # Create necessary subdirectories
                os.makedirs(os.path.dirname(dst_path), exist_ok=True)
                
                try:
                    shutil.move(src_path, dst_path)
                    moved_files.append(rel_path)
                    print(f"✅ Moved: {rel_path}")
                except Exception as e:
                    print(f"❌ Failed to move {rel_path}: {str(e)}")

    # Create a report of moved files
    if moved_files:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_name = f"ARCHIVE_REPORT_{timestamp}.md"
        report_path = os.path.join(archive_dir, report_name)
        
        with open(report_path, 'w') as f:
            f.write("# Archive Report\n\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write("## Files Moved to Archive\n\n")
            for file in sorted(moved_files):
                f.write(f"- {file}\n")
                
        print(f"\n📝 Archive report created: {report_name}")
    
    return len(moved_files)

if __name__ == "__main__":
    print("🗂️  Moving Unwanted Files to Archive")
    print("=" * 50)
    
    num_moved = move_unwanted_files()
    
    print("\n✨ Operation Complete")
    print(f"📦 Total files moved: {num_moved}")
    print("=" * 50)
