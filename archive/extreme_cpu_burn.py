#!/usr/bin/env python3
"""
Extreme CPU Burn Script - Push CPU to Maximum
For GCP Alert Testing
"""
import multiprocessing
import threading
import time
import math
import random
import sys

def extreme_cpu_burn():
    """Burn CPU with maximum intensity operations"""
    while True:
        # Mathematical intensive operations
        for _ in range(100000):
            _ = math.factorial(500) 
            _ = math.sqrt(999999999999)
            _ = sum(i**4 for i in range(100))
        
        # String operations
        for _ in range(10000):
            _ = str(time.time()).replace('.', '') * 1000
            _ = hash(str(random.random() * time.time()))
        
        # List comprehensions
        for _ in range(1000):
            _ = [x**5 for x in range(200)]
            _ = [math.sin(x) for x in range(100)]

def main():
    print("🔥 EXTREME CPU BURN STARTING...")
    print(f"🖥️ CPU Cores: {multiprocessing.cpu_count()}")
    
    # Start extreme CPU burn processes (2x CPU cores)
    processes = []
    num_processes = multiprocessing.cpu_count() * 2
    
    print(f"🚀 Starting {num_processes} EXTREME CPU burn processes...")
    
    for i in range(num_processes):
        p = multiprocessing.Process(target=extreme_cpu_burn)
        p.start()
        processes.append(p)
        print(f"   Process {i+1}: Started (PID: {p.pid})")
    
    # Also start threads for additional load
    threads = []
    num_threads = multiprocessing.cpu_count() * 3
    print(f"🚀 Starting {num_threads} EXTREME CPU burn threads...")
    
    for i in range(num_threads):
        t = threading.Thread(target=extreme_cpu_burn, daemon=True)
        t.start()
        threads.append(t)
        print(f"   Thread {i+1}: Started")
    
    print(f"\n🔥 EXTREME CPU BURN ACTIVE!")
    print(f"🎯 Total processes: {num_processes}")
    print(f"🎯 Total threads: {num_threads}")
    print(f"🎯 Target: 100% CPU usage")
    print(f"\n⏹️ Press Ctrl+C to stop...")
    
    try:
        # Run for 5 minutes or until interrupted
        for i in range(300):  # 5 minutes
            time.sleep(1)
            if i % 30 == 0:  # Every 30 seconds
                print(f"⏱️ Time: {i//60:02d}:{i%60:02d} | BURNING CPU...")
    except KeyboardInterrupt:
        print(f"\n🛑 Stopping EXTREME CPU burn...")
        for p in processes:
            p.terminate()
        print(f"✅ All processes terminated")

if __name__ == "__main__":
    main()
