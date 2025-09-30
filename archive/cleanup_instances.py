#!/usr/bin/env python3
"""
Quick cleanup script to delete demo instances
"""

import subprocess
import time

def cleanup_instances():
    print("🧹 CLEANING UP DEMO INSTANCES")
    print("=" * 40)
    
    # Try to delete common demo instance patterns
    patterns = [
        "panel-alert-*",
        "demo-*", 
        "test-*",
        "anomaly-*"
    ]
    
    for pattern in patterns:
        try:
            cmd = [
                'gcloud', 'compute', 'instances', 'delete', pattern,
                '--zone=us-central1-a',
                '--project=mimetic-asset-462914-d9',
                '--quiet'
            ]
            print(f"🗑️ Trying to delete: {pattern}")
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                print(f"✅ Deleted: {pattern}")
            else:
                print(f"ℹ️ No instances found: {pattern}")
        except Exception as e:
            print(f"⚠️ Error with {pattern}: {e}")
    
    print("\n🔄 Trying alternative zones...")
    zones = ['us-central1-b', 'us-central1-c', 'us-east1-a', 'us-east1-b']
    
    for zone in zones:
        for pattern in patterns:
            try:
                cmd = [
                    'gcloud', 'compute', 'instances', 'delete', pattern,
                    f'--zone={zone}',
                    '--project=mimetic-asset-462914-d9',
                    '--quiet'
                ]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            except:
                pass

if __name__ == "__main__":
    cleanup_instances()
    print("\n✅ Cleanup complete!")
    print("Now try running the demo again.")
