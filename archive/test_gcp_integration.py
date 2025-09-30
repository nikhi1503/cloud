#!/usr/bin/env python3
"""
Test GCP Integration for Threat Detection System
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_gcp_integration():
    """Test GCP integration capabilities"""
    print("🧪 TESTING GCP INTEGRATION")
    print("=" * 50)
    
    # Check environment variables
    project_id = os.getenv('GCP_PROJECT_ID')
    credentials_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
    
    print(f"GCP Project ID: {project_id}")
    print(f"Credentials Path: {credentials_path}")
    
    if not project_id:
        print("❌ GCP_PROJECT_ID not set in .env file")
        return False
    
    if not credentials_path:
        print("❌ GOOGLE_APPLICATION_CREDENTIALS not set in .env file")
        return False
    
    # Check if credentials file exists
    if not os.path.exists(credentials_path):
        print(f"❌ Credentials file not found: {credentials_path}")
        return False
    
    # Test GCP imports
    try:
        from google.cloud import logging as gcp_logging
        from google.cloud import monitoring_v3
        print("✅ GCP libraries imported successfully")
        
        # Test authentication
        try:
            client = gcp_logging.Client(project=project_id)
            print("✅ GCP authentication successful")
            return True
        except Exception as e:
            print(f"❌ GCP authentication failed: {e}")
            return False
            
    except ImportError as e:
        print(f"❌ GCP libraries not available: {e}")
        return False

def test_anomaly_system():
    """Test the anomaly detection system"""
    print("\n🎯 TESTING ANOMALY DETECTION SYSTEM")
    print("=" * 50)
    
    try:
        from multi_type_anomaly_alerts import AnomalyTypeAlertSystem
        
        # Initialize system
        system = AnomalyTypeAlertSystem()
        print("✅ Anomaly system initialized successfully")
        
        # Test DDoS alert generation
        print("\n🔥 Testing DDoS Alert Generation...")
        system.generate_and_send_ddos_alert()
        
        return True
        
    except Exception as e:
        print(f"❌ Anomaly system test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 THREAT DETECTION SYSTEM - GCP INTEGRATION TEST")
    print("=" * 60)
    
    gcp_success = test_gcp_integration()
    anomaly_success = test_anomaly_system()
    
    print("\n📊 TEST RESULTS:")
    print("=" * 30)
    print(f"GCP Integration: {'✅ PASS' if gcp_success else '❌ FAIL'}")
    print(f"Anomaly System: {'✅ PASS' if anomaly_success else '❌ FAIL'}")
    
    if gcp_success and anomaly_success:
        print("\n🎉 All tests passed! System ready for deployment.")
    else:
        print("\n⚠️ Some tests failed. Check configuration and try again.")
