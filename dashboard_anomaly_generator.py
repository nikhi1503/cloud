#!/usr/bin/env python3
"""
Simple Anomaly Generator for Dashboard Visualization
Creates data that the dashboard can immediately display
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json

def create_dashboard_anomaly():
    """Create anomaly data that dashboard can display"""
    print("📊 CREATING DASHBOARD ANOMALY DATA")
    print("=" * 50)
    
    # Generate current time-based data with 100+ points
    now = datetime.now()
    timestamps = pd.date_range(start=now - timedelta(hours=8), end=now, freq='4min')  # 8 hours, every 4 minutes = 120 points
    
    # Create normal baseline data
    n_points = len(timestamps)
    normal_cpu = np.random.normal(0.25, 0.08, n_points)
    normal_network = np.random.normal(0.15, 0.04, n_points)
    normal_logins = np.random.poisson(3, n_points)
    
    # Inject multiple anomaly periods to get 25+ anomalies
    # Period 1: Recent incident (last 30 minutes)
    recent_start = n_points - 8  # Last 8 data points (32 minutes)
    normal_cpu[recent_start:] = np.random.normal(0.92, 0.03, 8)  # High CPU
    normal_network[recent_start:] = np.random.normal(4.8, 0.2, 8)  # High network
    normal_logins[recent_start:] = np.random.poisson(85, 8)  # High login attempts
    
    # Period 2: Attack simulation (3-4 hours ago)
    attack_start = int(n_points * 0.4)  # Around 40% through the timeline
    attack_end = attack_start + 6
    normal_cpu[attack_start:attack_end] = np.random.normal(0.88, 0.04, 6)
    normal_network[attack_start:attack_end] = np.random.normal(6.2, 0.3, 6)
    normal_logins[attack_start:attack_end] = np.random.poisson(120, 6)
    
    # Period 3: System overload (5-6 hours ago) 
    overload_start = int(n_points * 0.2)  # Around 20% through the timeline
    overload_end = overload_start + 5
    normal_cpu[overload_start:overload_end] = np.random.normal(0.95, 0.02, 5)
    normal_network[overload_start:overload_end] = np.random.normal(5.5, 0.15, 5)
    normal_logins[overload_start:overload_end] = np.random.poisson(95, 5)
    
    # Period 4: Scattered anomalies throughout (to reach 25+ total)
    # Add random spikes every 10-15 points
    for i in range(5, n_points-10, 12):  # Every 12 points, add 2-3 anomalous points
        spike_length = np.random.randint(1, 4)  # 1-3 points
        if i + spike_length < n_points:
            normal_cpu[i:i+spike_length] = np.random.normal(0.85, 0.05, spike_length)
            normal_network[i:i+spike_length] = np.random.normal(3.5, 0.2, spike_length)
            normal_logins[i:i+spike_length] = np.random.poisson(75, spike_length)
    
    # Create DataFrame with enhanced data generation
    memory_usage = np.random.normal(0.4, 0.1, n_points)
    disk_io = np.random.normal(0.3, 0.08, n_points)
    
    # Add memory spikes during attack periods
    memory_usage[recent_start:] = np.random.normal(0.85, 0.05, len(range(recent_start, n_points)))
    memory_usage[attack_start:attack_end] = np.random.normal(0.88, 0.03, attack_end - attack_start)
    memory_usage[overload_start:overload_end] = np.random.normal(0.92, 0.02, overload_end - overload_start)
    
    # Add disk I/O spikes during incidents
    disk_io[recent_start:] = np.random.normal(0.75, 0.1, len(range(recent_start, n_points)))
    disk_io[attack_start:attack_end] = np.random.normal(0.8, 0.05, attack_end - attack_start)
    
    data = pd.DataFrame({
        'timestamp': timestamps,
        'cpu_usage': np.clip(normal_cpu, 0, 1),
        'network_traffic': np.clip(normal_network, 0, 10),
        'failed_login_attempts': np.clip(normal_logins, 0, 200),
        'memory_usage': np.clip(memory_usage, 0, 1),
        'disk_io': np.clip(disk_io, 0, 1)
    })
    
    # Calculate anomaly scores with adjusted thresholds to detect 25+ anomalies
    anomaly_scores = np.zeros(n_points)
    
    # CPU anomalies (lowered threshold to catch more anomalies)
    cpu_anomalies = data['cpu_usage'] > 0.7  # Lowered from 0.8
    anomaly_scores[cpu_anomalies] += 0.6
    
    # Network anomalies (lowered threshold)
    network_anomalies = data['network_traffic'] > 1.5  # Lowered from 2.0
    anomaly_scores[network_anomalies] += 0.4
    
    # Login anomalies (lowered threshold)
    login_anomalies = data['failed_login_attempts'] > 30  # Lowered from 50
    anomaly_scores[login_anomalies] += 0.3
    
    # Memory anomalies (new detection)
    memory_anomalies = data['memory_usage'] > 0.8
    anomaly_scores[memory_anomalies] += 0.3
    
    # Disk I/O anomalies (new detection)
    disk_anomalies = data['disk_io'] > 0.6
    anomaly_scores[disk_anomalies] += 0.2
    
    # Normalize scores
    anomaly_scores = np.clip(anomaly_scores, 0, 1)
    
    data['anomaly_score'] = anomaly_scores
    data['is_anomaly'] = anomaly_scores > 0.4  # Lowered threshold to catch more anomalies
    
    # Save data
    data.to_csv('current_anomaly_data.csv', index=False)
    
    # Create JSON for real-time updates
    latest_data = {
        'timestamp': now.isoformat(),
        'current_metrics': {
            'cpu_usage': float(data['cpu_usage'].iloc[-1]),
            'network_traffic': float(data['network_traffic'].iloc[-1]),
            'failed_login_attempts': int(data['failed_login_attempts'].iloc[-1]),
            'anomaly_score': float(data['anomaly_score'].iloc[-1])
        },
        'anomaly_detected': bool(data['is_anomaly'].iloc[-1]),
        'total_anomalies': int(data['is_anomaly'].sum()),
        'anomaly_rate': float(data['is_anomaly'].mean())
    }
    
    with open('current_anomaly.json', 'w') as f:
        json.dump(latest_data, f, indent=2)
    
    print(f"✅ Created {data['is_anomaly'].sum()} anomalies in {len(data)} data points ({len(data)} total points)")
    print(f"📈 Anomaly rate: {data['is_anomaly'].mean():.1%}")
    print(f"⏱️  Time span: {(timestamps[-1] - timestamps[0]).total_seconds()/3600:.1f} hours")
    print(f"💾 Saved to: current_anomaly_data.csv and current_anomaly.json")
    
    # Show recent anomalies
    recent_anomalies = data[data['is_anomaly']].tail(5)  # Show more recent anomalies
    if not recent_anomalies.empty:
        print("\n🚨 RECENT ANOMALIES:")
        for _, row in recent_anomalies.iterrows():
            print(f"   🕐 {row['timestamp'].strftime('%H:%M')}: "
                  f"CPU={row['cpu_usage']:.1%}, "
                  f"Net={row['network_traffic']:.1f}x, "
                  f"Logins={row['failed_login_attempts']}, "
                  f"Mem={row['memory_usage']:.1%}")
    
    # Show anomaly distribution
    print(f"\n📊 ANOMALY DISTRIBUTION:")
    print(f"   🔥 CPU anomalies: {(data['cpu_usage'] > 0.7).sum()}")
    print(f"   🌐 Network anomalies: {(data['network_traffic'] > 1.5).sum()}")
    print(f"   🔐 Login anomalies: {(data['failed_login_attempts'] > 30).sum()}")
    print(f"   💾 Memory anomalies: {(data['memory_usage'] > 0.8).sum()}")
    print(f"   💿 Disk anomalies: {(data['disk_io'] > 0.6).sum()}")
    
    return data

def main():
    print("🎯 DASHBOARD ANOMALY GENERATOR")
    print("=" * 40)
    print("Creating anomalies for dashboard visualization...")
    print()
    
    # Create dashboard anomalies
    anomaly_data = create_dashboard_anomaly()
    
    print()
    print("🎉 DASHBOARD ANOMALIES CREATED!")
    print("=" * 40)
    print("📊 View in dashboard: http://localhost:8051")
    print("📁 Data files created:")
    print("   • current_anomaly_data.csv (historical data)")
    print("   • current_anomaly.json (latest metrics)")
    print()
    print("🔄 Your dashboard will now show:")
    print("   • 100+ data points over 8 hours")
    print("   • 25+ anomalies across multiple periods")
    print("   • High CPU usage incidents (85-95%)")
    print("   • Elevated network traffic (3-6x normal)")
    print("   • Suspicious login attempts (30-120+)")
    print("   • Memory and disk I/O anomalies")
    print("   • Multi-period attack simulation")
    print("   • Real-time anomaly detection")
    print()
    print("🎓 Perfect for comprehensive final year project demonstration!")

if __name__ == "__main__":
    main()
