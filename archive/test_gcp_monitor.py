#!/usr/bin/env python3
"""
Simple test to debug the GCP incident monitor
"""

import json
from datetime import datetime

print("🚨 SIMPLE GCP MONITOR TEST")
print("=" * 40)

# Test the current status file
try:
    with open('gcp_incident_status.json', 'r') as f:
        current_status = json.load(f)
    
    print("📋 ANALYZING CURRENT STATUS:")
    print(f"   📊 Total incidents found: {len(current_status.get('incidents', []))}")
    print(f"   📊 Active policies: {len(current_status.get('alerts', []))}")
    
    # Show what's being counted as incidents
    for i, incident in enumerate(current_status.get('incidents', []), 1):
        print(f"   🔍 Incident {i}: {incident.get('name', 'Unknown')}")
        print(f"      Type: {incident.get('type', 'Unknown')}")
        print(f"      Status: {incident.get('status', 'Unknown')}")
        print(f"      Description: {incident.get('description', 'No description')}")
        print()
    
    # Show alert policies
    for i, alert in enumerate(current_status.get('alerts', []), 1):
        print(f"   ⚠️  Policy {i}: {alert.get('name', 'Unknown')}")
        print(f"      Enabled: {alert.get('enabled', False)}")
        print(f"      Status: {alert.get('status', 'Unknown')}")
        print()
    
    print("💡 EXPLANATION:")
    print("   The monitor was treating ENABLED alert policies as incidents.")
    print("   Incidents should only show when policies are TRIGGERED/FIRING.")
    print("   Alert policies should be tracked separately from actual incidents.")
    
except FileNotFoundError:
    print("❌ No gcp_incident_status.json file found")
except Exception as e:
    print(f"❌ Error reading status file: {e}")

print()
print("🔧 RECOMMENDED APPROACH:")
print("   1. Alert Policies = Rules that watch for problems (should always show as 'policies')")
print("   2. Incidents = When those rules are actually triggered (should only show when firing)")
print("   3. Current CPU/metrics = Real-time data to determine if policies should trigger")
