#!/usr/bin/env python3
"""
Simple Test Runner for Threat Detection Project
Tests individual components to verify they work
"""

import subprocess
import sys
import os

def test_gcp_connection():
    """Test GCP connection"""
    print("🌐 Testing GCP Connection...")
    
    try:
        # Test ADC
        result = subprocess.run(['gcloud', 'auth', 'application-default', 'print-access-token'], 
                              capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("✅ GCP Authentication: Working")
            return True
        else:
            print("❌ GCP Authentication: Failed")
            return False
    except Exception as e:
        print(f"❌ GCP Error: {e}")
        return False

def test_main_pipeline():
    """Test main threat detection pipeline"""
    print("\n📊 Testing Main Pipeline...")
    
    try:
        result = subprocess.run([sys.executable, 'main.py'], 
                              capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("✅ Main Pipeline: Working")
            return True
        else:
            print(f"❌ Main Pipeline Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Pipeline Error: {e}")
        return False

def test_enhanced_main():
    """Test enhanced main pipeline"""
    print("\n🚀 Testing Enhanced Pipeline...")
    
    try:
        result = subprocess.run([sys.executable, 'enhanced_main.py'], 
                              capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("✅ Enhanced Pipeline: Working")
            return True
        else:
            print(f"❌ Enhanced Pipeline Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Enhanced Pipeline Error: {e}")
        return False

def main():
    print("🧪 TESTING THREAT DETECTION PROJECT COMPONENTS")
    print("=" * 50)
    
    # Change to project directory
    os.chdir("/home/nikhi/Desktop/final year project/final")
    
    results = []
    
    # Test components
    results.append(("GCP Connection", test_gcp_connection()))
    results.append(("Main Pipeline", test_main_pipeline()))
    results.append(("Enhanced Pipeline", test_enhanced_main()))
    
    # Summary
    print("\n📋 TEST RESULTS SUMMARY")
    print("=" * 30)
    
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name:20} {status}")
    
    total_passed = sum(1 for _, passed in results if passed)
    total_tests = len(results)
    
    print(f"\n🎯 Overall: {total_passed}/{total_tests} tests passed")
    
    if total_passed == total_tests:
        print("🎉 All systems operational!")
    else:
        print("⚠️  Some issues found - check individual test results")

if __name__ == "__main__":
    main()
