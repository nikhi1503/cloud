#!/usr/bin/env python3
"""
Enhanced Threat Detection System - MVC Architecture
Main entry point for the refactored demonstration system

This file replaces the monolithic final_presentation_complete.py with a clean MVC structure:
- Models: Handle data and business logic
- Views: Handle presentation and user interface  
- Controllers: Coordinate between models and views
"""

import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mvc.controllers.demo_controller import DemoController

def main():
    """Main entry point for the Enhanced Threat Detection System"""
    
    print("🎬 STARTING ENHANCED THREAT DETECTION SYSTEM DEMO")
    print("📐 Architecture: Model-View-Controller (MVC)")
    print("=" * 80)
    
    try:
        # Create and run the demo controller
        demo_controller = DemoController()
        result = demo_controller.run_complete_demo()
        
        if result['success']:
            print("\n🎉 Demo completed successfully!")
            return 0
        else:
            print(f"\n❌ Demo failed: {result.get('error', 'Unknown error')}")
            return 1
            
    except KeyboardInterrupt:
        print("\n🛑 Demo interrupted by user")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
