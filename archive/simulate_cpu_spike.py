#!/usr/bin/env python3
"""
CPU Spike Simulator
Script to simulate high CPU usage to trigger GCP SMS/Email alerts
"""

import time
import multiprocessing
import os
import threading
from datetime import datetime

def cpu_intensive_task():
    """CPU intensive task to spike CPU usage"""
    print(f"🔥 CPU spike task started on process {os.getpid()}")
    
    # Run CPU intensive calculation for 10 minutes
    start_time = time.time()
    duration = 600  # 10 minutes
    
    while time.time() - start_time < duration:
        # Intensive mathematical operations
        for i in range(100000):
            result = i ** 2 * 3.14159 / 2.71828
        
        # Small break to avoid complete system lockup
        time.sleep(0.01)
    
    print(f"✅ CPU spike task completed on process {os.getpid()}")

def monitor_cpu_spike():
    """Monitor and display CPU spike information"""
    print("📊 CPU Spike Monitor")
    print("=" * 50)
    
    start_time = datetime.now()
    
    for i in range(60):  # Monitor for 10 minutes (600 seconds / 10 second intervals)
        current_time = datetime.now()
        elapsed = (current_time - start_time).total_seconds()
        
        print(f"⏱️  {current_time.strftime('%H:%M:%S')} - Elapsed: {elapsed:.0f}s")
        print(f"🔥 CPU Load: SIMULATED HIGH (Target: >150% for 5+ minutes)")
        print(f"📱 GCP Alert Status: {'🚨 SHOULD TRIGGER' if elapsed >= 300 else '⏳ Waiting...'}")
        print(f"📧 Expected Notifications:")
        print(f"   SMS: +916361659776")
        print(f"   Email: nikhil19151915@gmail.com")
        print(f"   Email: girishgowda5539@gmail.com")
        print("-" * 50)
        
        time.sleep(10)  # Check every 10 seconds
        
        if elapsed >= 600:  # Stop after 10 minutes
            break

def simulate_cpu_spike():
    """Simulate high CPU usage across multiple cores"""
    print("🚨 CPU SPIKE SIMULATOR FOR GCP ALERTS")
    print("=" * 60)
    print("⚠️  WARNING: This will spike CPU usage to trigger GCP alerts!")
    print("📱 Expected to trigger SMS and Email notifications")
    print("⏱️  Duration: 10 minutes (required: 5+ minutes for alert)")
    print("🎯 Target: CPU load > 1.5 (150%)")
    print("=" * 60)
    
    # Ask for confirmation
    confirm = input("\n🤔 Do you want to proceed? (yes/no): ").lower().strip()
    
    if confirm != 'yes':
        print("❌ CPU spike simulation cancelled")
        return
    
    print(f"\n🚀 Starting CPU spike simulation at {datetime.now().strftime('%H:%M:%S')}")
    print("🔥 Generating high CPU load...")
    
    # Get number of CPU cores
    num_cores = multiprocessing.cpu_count()
    print(f"💻 Using {num_cores} CPU cores")
    
    # Start monitoring in separate thread
    monitor_thread = threading.Thread(target=monitor_cpu_spike)
    monitor_thread.daemon = True
    monitor_thread.start()
    
    # Start CPU intensive processes
    processes = []
    for i in range(num_cores):
        process = multiprocessing.Process(target=cpu_intensive_task)
        processes.append(process)
        process.start()
        print(f"✅ Started CPU spike process {i+1}/{num_cores}")
    
    # Wait for all processes to complete
    for process in processes:
        process.join()
    
    print(f"\n🎉 CPU spike simulation completed at {datetime.now().strftime('%H:%M:%S')}")
    print("📱 GCP alerts should have been triggered!")
    print("📧 Check your SMS and email for notifications")

if __name__ == "__main__":
    simulate_cpu_spike()
