#!/usr/bin/env python3
"""
Create a test alert policy with lower threshold for easier testing
"""

import subprocess
import json

def create_test_alert_policy():
    print("🔧 CREATING LOW THRESHOLD TEST ALERT")
    print("=" * 50)
    
    # Create test policy with 50% threshold
    test_policy = {
        "alertStrategy": {
            "autoClose": "1800s",  # 30 minutes (minimum required)
            "notificationPrompts": ["OPENED", "CLOSED"]
        },
        "combiner": "OR",
        "conditions": [
            {
                "conditionThreshold": {
                    "aggregations": [
                        {
                            "alignmentPeriod": "60s",  # 1 minute
                            "crossSeriesReducer": "REDUCE_MAX",
                            "perSeriesAligner": "ALIGN_MEAN"
                        }
                    ],
                    "comparison": "COMPARISON_GT",
                    "duration": "120s",  # 2 minutes
                    "filter": "resource.type=\"gce_instance\" AND metric.type=\"compute.googleapis.com/instance/cpu/utilization\"",
                    "thresholdValue": 0.5  # 50% threshold
                },
                "displayName": "CPU utilization > 50% (TEST)"
            }
        ],
        "displayName": "TEST ALERT - Low CPU Threshold",
        "documentation": {
            "content": "TEST ALERT: Triggers when CPU exceeds 50% for 2 minutes. For testing notification system.",
            "mimeType": "text/markdown",
            "subject": "🧪 TEST ALERT - CPU Utilization"
        },
        "enabled": True,
        "notificationChannels": [
            "projects/mimetic-asset-462914-d9/notificationChannels/10768905255284747355",  # nikhil email
            "projects/mimetic-asset-462914-d9/notificationChannels/9511589892592208800",   # girish email
            "projects/mimetic-asset-462914-d9/notificationChannels/1205699884604512621",   # SMS +916361659776
            "projects/mimetic-asset-462914-d9/notificationChannels/17168021790619378054"   # SMS +917483593474
        ],
        "severity": "WARNING",
        "userLabels": {
            "purpose": "testing-notifications",
            "type": "test-alert"
        }
    }
    
    # Save test policy
    with open('test_alert_policy.json', 'w') as f:
        json.dump(test_policy, f, indent=2)
    
    print("✅ Test policy configuration saved")
    
    # Create the test alert policy
    cmd = [
        'gcloud', 'alpha', 'monitoring', 'policies', 'create',
        '--policy-from-file=test_alert_policy.json'
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ TEST ALERT POLICY CREATED!")
            print("📊 Policy Details:")
            print("   • Name: TEST ALERT - Low CPU Threshold")
            print("   • Threshold: 50% CPU (easier to trigger)")
            print("   • Duration: 2 minutes (faster response)")
            print("   • Notifications: Email + SMS enabled")
            print()
            print("🎯 This test alert will trigger much easier!")
            print("   → Any instance with >50% CPU for 2 minutes")
            print("   → Should generate notifications quickly")
            print()
            print("📧 Check your email and SMS for test alerts!")
        else:
            print(f"❌ Error creating test policy: {result.stderr}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    create_test_alert_policy()
