#!/usr/bin/env python3
"""
Test the popup integration in final presentation
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_final_presentation_popup():
    try:
        # Add parent directory to path for import
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
        from final_presentation_complete import EnhancedFinalPresentationDemo
        
        print("🎬 Testing Final Presentation with Popup Integration")
        print("=" * 60)
        
        # Initialize demo
        demo = EnhancedFinalPresentationDemo()
        print("✅ Demo initialized successfully")
        
        # Test just the popup demonstration
        print("\n🚨 Testing Popup Demonstration Method:")
        demo.demonstrate_popup_alert_system()
        
        print("\n✅ Popup integration test completed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_final_presentation_popup()
