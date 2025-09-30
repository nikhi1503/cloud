#!/usr/bin/env python3
"""
Project Cleanup Script - Move testing files to testing_files directory
"""

import os
import shutil
from pathlib import Path

def cleanup_project():
    """Move all testing and temporary files to testing_files directory"""
    
    # Current directory
    current_dir = Path(".")
    testing_dir = current_dir / "testing_files"
    
    # Create testing directory if it doesn't exist
    testing_dir.mkdir(exist_ok=True)
    
    print("🧹 CLEANING UP PROJECT DIRECTORY")
    print("=" * 50)
    
    # Files to move to testing directory
    testing_files = [
        # Testing scripts we created
        "test_gcp_metric.py",
        "simple_gcp_pusher.py", 
        "continuous_gcp_pusher.py",
        "immediate_test.py",
        "gcp_metric_pusher.py",
        "realtime_gcp_stress_test.py",
        
        # Log files
        "gcp_test_output.log",
        "gcp_test_output2.log", 
        "gcp_push_log.txt",
        "gcp_metric_status.txt",
        
        # Temporary JSON files (keep originals, move duplicates)
        "gcp_custom_metrics.json",
    ]
    
    moved_count = 0
    
    for filename in testing_files:
        file_path = current_dir / filename
        if file_path.exists():
            try:
                # Move to testing directory
                shutil.move(str(file_path), str(testing_dir / filename))
                print(f"✅ Moved: {filename}")
                moved_count += 1
            except Exception as e:
                print(f"❌ Error moving {filename}: {e}")
        else:
            print(f"🔍 Not found: {filename}")
    
    print(f"\n📊 CLEANUP SUMMARY:")
    print(f"   📁 Testing files moved: {moved_count}")
    print(f"   📂 Testing directory: ./testing_files/")
    
    # Show what's in testing directory
    if testing_dir.exists():
        test_files = list(testing_dir.glob("*"))
        if test_files:
            print(f"\n📋 Files in testing_files/:")
            for file in sorted(test_files):
                if file.is_file():
                    size = file.stat().st_size
                    print(f"   📄 {file.name} ({size} bytes)")
        else:
            print(f"   📁 Testing directory is empty")
    
    # Show main directory is now clean
    print(f"\n✨ MAIN PROJECT DIRECTORY:")
    main_files = [f for f in current_dir.glob("*.py") if f.is_file()]
    core_files = [
        "final_presentation_complete.py",
        "enhanced_dashboard.py", 
        "email_notifications.py",
        "admin_ip_manager.py",
        "gcp_incident_monitor.py",
        "gcp_time_formatter.py"
    ]
    
    print(f"   🎯 Core project files:")
    for filename in core_files:
        if (current_dir / filename).exists():
            print(f"   ✅ {filename}")
    
    print(f"\n🎉 Project directory cleanup completed!")
    print(f"💡 All testing files are now in ./testing_files/ directory")

if __name__ == "__main__":
    cleanup_project()
