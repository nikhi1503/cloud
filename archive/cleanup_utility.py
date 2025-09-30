#!/usr/bin/env python3
"""
Archive Cleanup Script
Automatically moves test files to archive folder to keep main directory clean
"""

import os
import shutil
import glob
from datetime import datetime

def cleanup_test_files():
    """Move test files to archive folder"""
    
    # Ensure archive directories exist
    archive_dir = "archive"
    test_files_dir = os.path.join(archive_dir, "test_files")
    
    os.makedirs(test_files_dir, exist_ok=True)
    
    # Patterns for test files to archive
    test_patterns = [
        "test_*.py",
        "live_*.py", 
        "demo_*.py",
        "*_test.py",
        "*_demo.py"
    ]
    
    moved_files = []
    
    for pattern in test_patterns:
        for file_path in glob.glob(pattern):
            if os.path.isfile(file_path):
                destination = os.path.join(test_files_dir, os.path.basename(file_path))
                shutil.move(file_path, destination)
                moved_files.append(file_path)
                print(f"📦 Moved: {file_path} → archive/test_files/")
    
    if moved_files:
        print(f"\n✅ Cleanup completed! Moved {len(moved_files)} test files to archive.")
        
        # Update archive log
        log_file = os.path.join(archive_dir, "cleanup_log.txt")
        with open(log_file, "a") as f:
            f.write(f"\n--- Cleanup on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ---\n")
            for file in moved_files:
                f.write(f"Archived: {file}\n")
    else:
        print("✅ No test files found to archive. Directory is already clean!")

if __name__ == "__main__":
    print("🧹 ARCHIVE CLEANUP UTILITY")
    print("=" * 40)
    cleanup_test_files()
