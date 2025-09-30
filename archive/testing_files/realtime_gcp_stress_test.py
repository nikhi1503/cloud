#!/usr/bin/env python3
"""
Real-time GCP CPU Stress Monitor
Generates CPU load and simultaneously pushes metrics to GCP Cloud Monitoring
"""

import time
import threading
import multiprocessing
import psutil
from gcp_metric_pusher import GCPMetricPusher

class RealTimeGCPStressTester:
    def __init__(self):
        self.running = False
        self.stress_threads = []
        self.metric_pusher = GCPMetricPusher()
        self.max_cpu_reached = 0
        
    def cpu_stress_worker(self, intensity=1.0):
        """CPU stress worker thread"""
        while self.running:
            # Busy loop to consume CPU
            for _ in range(int(1000000 * intensity)):
                if not self.running:
                    break
                pass
            # Small break to allow monitoring
            time.sleep(0.001)
    
    def start_cpu_stress(self, target_cpu=95, num_threads=None):
        """Start CPU stress test with specified target"""
        if num_threads is None:
            num_threads = multiprocessing.cpu_count() * 3
            
        print(f"🔥 Starting CPU stress test...")
        print(f"🎯 Target CPU: {target_cpu}%")
        print(f"🧵 Threads: {num_threads}")
        
        self.running = True
        
        # Start stress threads
        for i in range(num_threads):
            thread = threading.Thread(
                target=self.cpu_stress_worker,
                args=(1.0,),
                daemon=True
            )
            thread.start()
            self.stress_threads.append(thread)
            print(f"   Thread {i+1}: Started")
        
        print("✅ CPU stress threads started")
    
    def stop_cpu_stress(self):
        """Stop CPU stress test"""
        print("\n🛑 Stopping CPU stress test...")
        self.running = False
        
        # Wait for threads to finish
        for thread in self.stress_threads:
            thread.join(timeout=1)
        
        self.stress_threads.clear()
        print("✅ CPU stress test stopped")
    
    def monitor_and_push_metrics(self, duration=180, push_interval=15):
        """Monitor CPU and push metrics to GCP in real-time"""
        print(f"\n📊 Starting real-time GCP monitoring...")
        print(f"⏱️ Duration: {duration} seconds")
        print(f"📤 Push interval: {push_interval} seconds")
        print("-" * 50)
        
        start_time = time.time()
        last_push = 0
        
        while time.time() - start_time < duration and self.running:
            current_time = time.time() - start_time
            
            # Get current CPU
            cpu_current = psutil.cpu_percent(interval=0.5)
            self.max_cpu_reached = max(self.max_cpu_reached, cpu_current)
            
            # Display progress
            remaining = duration - current_time
            print(f"⏱️ Time: {current_time:05.0f}s | CPU: {cpu_current:5.1f}% | Max: {self.max_cpu_reached:5.1f}% | Remaining: {remaining:05.0f}s")
            
            # Push to GCP at intervals
            if current_time - last_push >= push_interval:
                print(f"📤 Pushing metrics to GCP Cloud Monitoring...")
                
                # Push CPU metric
                self.metric_pusher.send_custom_metric("realtime_cpu_stress", cpu_current)
                
                # Push additional system metrics
                try:
                    memory = psutil.virtual_memory()
                    self.metric_pusher.send_custom_metric("realtime_memory", memory.percent)
                    
                    # Create alert-worthy metric if CPU is high
                    if cpu_current > 80:
                        self.metric_pusher.send_custom_metric("high_cpu_alert", cpu_current)
                        print(f"🚨 HIGH CPU ALERT sent to GCP: {cpu_current:.1f}%")
                    
                except Exception as e:
                    print(f"⚠️ Error pushing additional metrics: {e}")
                
                last_push = current_time
                print(f"✅ Metrics pushed to GCP")
            
            time.sleep(2)  # Update every 2 seconds
        
        print(f"\n🏁 Monitoring completed!")
        print(f"🎯 Maximum CPU reached: {self.max_cpu_reached:.1f}%")
    
    def run_stress_test_with_gcp_monitoring(self, target_cpu=95, duration=180):
        """Run complete stress test with GCP monitoring"""
        print("🎬 REAL-TIME GCP CPU STRESS TEST")
        print("=" * 50)
        print(f"🎯 Target: {target_cpu}% CPU for {duration} seconds")
        print(f"🌐 GCP Project: {self.metric_pusher.project_id}")
        print("=" * 50)
        
        try:
            # Start CPU stress
            self.start_cpu_stress(target_cpu)
            
            # Wait for warmup
            print("\n🔥 Warming up CPU load...")
            time.sleep(5)
            
            # Start monitoring and pushing to GCP
            self.monitor_and_push_metrics(duration)
            
        except KeyboardInterrupt:
            print("\n🛑 Test interrupted by user")
        except Exception as e:
            print(f"\n❌ Test failed: {e}")
        finally:
            # Always stop stress test
            self.stop_cpu_stress()
            
            # Final metric push
            try:
                final_cpu = psutil.cpu_percent(interval=1)
                self.metric_pusher.send_custom_metric("stress_test_complete", final_cpu)
                print(f"📊 Final metric pushed: {final_cpu:.1f}%")
            except:
                pass

def main():
    """Main function"""
    tester = RealTimeGCPStressTester()
    
    if not tester.metric_pusher.client:
        print("❌ Could not connect to GCP. Check credentials.")
        return
    
    # Run 3-minute stress test with real-time GCP monitoring
    tester.run_stress_test_with_gcp_monitoring(
        target_cpu=95,
        duration=180  # 3 minutes
    )

if __name__ == "__main__":
    main()
