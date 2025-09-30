#!/usr/bin/env python3
"""
Quick quota check script
"""

import subprocess

def check_quota():
    print("🔍 CHECKING COMPUTE QUOTAS")
    print("=" * 40)
    
    try:
        # Check quota in different regions
        regions = ['us-central1', 'us-east1', 'us-west1', 'europe-west1']
        
        for region in regions:
            print(f"\n📍 Region: {region}")
            cmd = [
                'gcloud', 'compute', 'project-info', 'describe',
                '--project=mimetic-asset-462914-d9',
                f'--format=value(quotas[metric.name=CPUS][region={region}].limit,quotas[metric.name=CPUS][region={region}].usage)'
            ]
            
            try:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
                if result.returncode == 0:
                    print(f"CPU Quota Info: {result.stdout.strip()}")
                else:
                    print("Could not retrieve quota info")
            except:
                print("Timeout checking quota")
                
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_quota()
