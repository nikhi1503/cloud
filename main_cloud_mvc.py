#!/usr/bin/env python3
"""
Enhanced Cloud-Focused Threat Detection System
Main entry point for MVC architecture with GCP integration

This system fetches data from actual GCP cloud instances, not local system monitoring.
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Import MVC components
from mvc.controllers.demo_controller import DemoController

def main():
    """Main entry point for cloud-focused threat detection demo"""
    
    print("🌩️" + "="*80)
    print("🌩️  ENHANCED THREAT DETECTION IN CLOUD ENVIRONMENTS")
    print("🌩️  Through Temporal Anomaly Modeling")
    print("🌩️")
    print("🌩️  Data Source: GCP Cloud Instances (not local system)")
    print("🌩️  Project ID: mimetic-asset-462914-d9")
    print("🌩️  Architecture: MVC Pattern")
    print("🌩️" + "="*80)
    
    try:
        # Initialize controller
        controller = DemoController()
        
        # Run complete demonstration
        print("\n🚀 Starting cloud-focused threat detection demonstration...")
        result = controller.run_complete_demo()
        
        if result.get('success'):
            print("\n✅ Cloud threat detection demonstration completed successfully!")
            print(f"📊 Objectives completed: {len([r for r in result.get('objectives_results', {}).values() if r.get('success')])}")
            
            # Display cloud-specific summary
            cloud_overview = result.get('objectives_results', {}).get('cloud_overview', {})
            if cloud_overview.get('success'):
                print(f"☁️  GCP Project: {cloud_overview.get('project_id')}")
                print(f"🖥️  VM Instances: {cloud_overview.get('instances')} ({cloud_overview.get('running_instances')} running)")
                print(f"🚨 Active Incidents: {cloud_overview.get('active_incidents', 0)}")
            
        else:
            print(f"\n❌ Demonstration failed: {result.get('error', 'Unknown error')}")
            return 1
            
    except KeyboardInterrupt:
        print("\n\n⚠️  Demonstration interrupted by user")
        return 0
    except Exception as e:
        print(f"\n❌ Critical error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
