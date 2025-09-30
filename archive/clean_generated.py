#!/usr/bin/env python3
"""
Clean Up Generated Files
Move temporary/test files I created to archive
"""

import os
import shutil
from pathlib import Path

def move_generated_files_to_archive():
    print("🧹 CLEANING UP GENERATED FILES")
    print("=" * 40)
    
    project_root = "/home/nikhi/Desktop/final year project/final"
    archive_dir = os.path.join(project_root, "archive")
    
    # Files I created that might cause errors or are not needed
    files_to_archive = [
        'check_realtime_cloud.py',  # Diagnostic script I created
        'cleanup_project.py',       # One-time cleanup script I created  
        'run_complete_project.py',  # Old version that might have errors
        'anomaly_report.png'        # Generated image file
    ]
    
    moved_count = 0
    
    for file in files_to_archive:
        source_path = os.path.join(project_root, file)
        if os.path.exists(source_path):
            dest_path = os.path.join(archive_dir, file)
            
            try:
                shutil.move(source_path, dest_path)
                print(f"📁 {file} → archive/")
                moved_count += 1
            except Exception as e:
                print(f"❌ Error moving {file}: {e}")
        else:
            print(f"⚠️ {file} not found")
    
    print(f"\n✅ Moved {moved_count} generated files to archive")
    
    # Show clean main directory
    print(f"\n📁 CLEAN PROJECT DIRECTORY:")
    remaining_files = []
    for item in os.listdir(project_root):
        if item != 'archive' and not item.startswith('.') and item != '__pycache__':
            remaining_files.append(item)
    
    for file in sorted(remaining_files):
        if os.path.isdir(os.path.join(project_root, file)):
            print(f"  📂 {file}/")
        else:
            print(f"  📄 {file}")

if __name__ == "__main__":
    move_generated_files_to_archive()
