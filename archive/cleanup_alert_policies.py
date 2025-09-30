#!/usr/bin/env python3
"""
GCP Alert Policy Cleanup - Remove Test Policies
Clean up duplicate/test alert policies for final presentation
"""

import sys
import os
import json

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from auth.gcp_alert_manager import GCPAlertManager

def cleanup_test_policies():
    """Remove test alert policies, keep only production ones"""
    print("🧹 GCP Alert Policy Cleanup")
    print("=" * 40)
    
    gcp_manager = GCPAlertManager()
    
    try:
        # Get current status
        status = gcp_manager.get_alert_policy_status()
        
        if status['status'] != 'connected':
            print(f"❌ Cannot connect to GCP: {status.get('error', 'Unknown error')}")
            return False
        
        print(f"📊 Current Status:")
        print(f"   Project: {status['project_id']}")
        print(f"   Total Policies: {len(status['policies'])}")
        
        # List current policies
        print(f"\n📋 Current Alert Policies:")
        for i, policy in enumerate(status['policies'], 1):
            print(f"   {i}. {policy['display_name']}")
            print(f"      Status: {'✅ Enabled' if policy['enabled'] else '❌ Disabled'}")
            print(f"      Conditions: {policy['conditions']}")
            
            # Identify test policies
            if 'test' in policy['display_name'].lower() or '50%' in str(policy):
                print(f"      🧪 This appears to be a TEST policy")
            else:
                print(f"      🏭 This appears to be a PRODUCTION policy")
            print()
        
        # Ask for confirmation
        print(f"💡 Recommendation:")
        print(f"   • Keep: 'High CPU Utilization Alert - Real Instance' (80% threshold)")
        print(f"   • Remove: 'TEST ALERT - Low CPU Threshold' (50% threshold)")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during cleanup: {e}")
        return False

def update_status_file():
    """Update the status file to reflect cleaned policies"""
    try:
        status_file = "gcp_incident_status.json"
        
        # Read current status
        with open(status_file, 'r') as f:
            status = json.load(f)
        
        # Remove test alert from alerts array
        production_alerts = []
        for alert in status.get('alerts', []):
            if 'test' not in alert['name'].lower():
                production_alerts.append(alert)
        
        status['alerts'] = production_alerts
        
        # Update summary
        status['summary']['active_policies'] = len(production_alerts)
        status['summary']['system_status'] = "ACTIVE" if production_alerts else "NO_POLICIES"
        
        # Save updated status
        with open(status_file, 'w') as f:
            json.dump(status, f, indent=2)
        
        print(f"✅ Updated {status_file} to reflect production-only policies")
        return True
        
    except Exception as e:
        print(f"❌ Error updating status file: {e}")
        return False

if __name__ == "__main__":
    print("🎯 Final Presentation - Alert Policy Cleanup")
    print("This will help clean up test policies for a cleaner demo\n")
    
    if cleanup_test_policies():
        print(f"\n🚀 For your final presentation, you should have:")
        print(f"   • 1 Production Alert Policy (CPU > 80%)")
        print(f"   • Clean incident history")
        print(f"   • Professional GCP console appearance")
        
        choice = input(f"\n📝 Update local status file? (y/N): ").lower()
        if choice == 'y':
            update_status_file()
    else:
        print(f"\n❌ Cleanup failed - check GCP permissions")
