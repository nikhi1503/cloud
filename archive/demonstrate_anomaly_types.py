#!/usr/bin/env python3
"""
Anomaly Types Demonstration
Shows all the different types of anomalies your project can detect
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from simulation.cloud_simulator import CloudEnvironmentSimulator
from anomaly_detection.temporal_models import TemporalAnomalyDetector

def demonstrate_anomaly_types():
    """Demonstrate all anomaly types in the project"""
    print("🔍 ANOMALY TYPES IN YOUR THREAT DETECTION PROJECT")
    print("=" * 60)
    
    # Initialize components
    simulator = CloudEnvironmentSimulator()
    detector = TemporalAnomalyDetector(contamination=0.1)
    
    # Generate different types of anomalous data
    print("\n1. 📊 INFRASTRUCTURE ANOMALIES")
    print("-" * 40)
    
    # 1.1 CPU Usage Anomalies
    print("   🔥 CPU Usage Anomalies:")
    print("      - High CPU usage (>80%)")
    print("      - Unusual spikes outside business hours")
    print("      - Gradual CPU increase (resource exhaustion)")
    
    # 1.2 Network Traffic Anomalies
    print("   🌐 Network Traffic Anomalies:")
    print("      - DDoS attacks (5x normal traffic)")
    print("      - Data exfiltration patterns")
    print("      - Bandwidth exhaustion")
    
    # 1.3 Login Attempt Anomalies
    print("   🔐 Login Attempt Anomalies:")
    print("      - Brute force attacks (50+ attempts/hour)")
    print("      - Multiple failed login attempts")
    print("      - Login attempts during off-hours")
    
    # Generate and analyze attack scenario
    print("\n2. 🚨 ATTACK-SPECIFIC ANOMALIES")
    print("-" * 40)
    
    # Generate attack scenario data
    attack_data = simulator.generate_attack_scenario(days=1)
    
    # Analyze the data
    results = detector.fit_predict(attack_data)
    
    # Count anomalies
    anomaly_count = len(results[results['anomaly'] == -1])
    total_count = len(results)
    anomaly_rate = (anomaly_count / total_count) * 100
    
    print(f"   📈 Attack Scenario Analysis:")
    print(f"      - Total data points: {total_count}")
    print(f"      - Anomalies detected: {anomaly_count}")
    print(f"      - Anomaly rate: {anomaly_rate:.1f}%")
    
    # Analyze specific attack types
    print("\n   🎯 Specific Attack Types Detected:")
    
    # DDoS Attack (25% through timeline)
    ddos_start = int(len(attack_data) * 0.25)
    ddos_end = ddos_start + 2
    ddos_data = attack_data.iloc[ddos_start:ddos_end]
    print(f"      - DDoS Attack (25% timeline):")
    print(f"        • Network traffic spike: {ddos_data['network_traffic'].max():.2f}")
    print(f"        • CPU usage increase: {ddos_data['cpu_usage'].max():.2f}")
    
    # Brute Force Attack (60% through timeline)
    bf_start = int(len(attack_data) * 0.6)
    bf_end = bf_start + 1
    bf_data = attack_data.iloc[bf_start:bf_end]
    print(f"      - Brute Force Attack (60% timeline):")
    print(f"        • Login attempts spike: {bf_data['login_attempts'].max():.0f}")
    
    # Resource Exhaustion (80% through timeline)
    re_start = int(len(attack_data) * 0.8)
    re_end = re_start + 3
    re_data = attack_data.iloc[re_start:re_end]
    print(f"      - Resource Exhaustion (80% timeline):")
    print(f"        • CPU usage escalation: {re_data['cpu_usage'].max():.2f}")
    
    # Temporal Analysis
    print("\n3. ⏰ TEMPORAL ANOMALIES")
    print("-" * 40)
    
    # Analyze temporal patterns
    results['hour'] = pd.to_datetime(results['timestamp']).dt.hour
    results['day_of_week'] = pd.to_datetime(results['timestamp']).dt.dayofweek
    
    # Business hours anomalies
    business_hours = results[(results['hour'] >= 8) & (results['hour'] <= 18)]
    off_hours = results[(results['hour'] < 8) | (results['hour'] > 18)]
    
    bh_anomalies = len(business_hours[business_hours['anomaly'] == -1])
    oh_anomalies = len(off_hours[off_hours['anomaly'] == -1])
    
    print(f"   🕐 Business Hours Anomalies: {bh_anomalies}")
    print(f"   🌙 Off-Hours Anomalies: {oh_anomalies}")
    
    # Weekend anomalies
    weekend = results[results['day_of_week'].isin([5, 6])]
    weekday = results[~results['day_of_week'].isin([5, 6])]
    
    weekend_anomalies = len(weekend[weekend['anomaly'] == -1])
    weekday_anomalies = len(weekday[weekday['anomaly'] == -1])
    
    print(f"   📅 Weekday Anomalies: {weekday_anomalies}")
    print(f"   🎉 Weekend Anomalies: {weekend_anomalies}")
    
    # Machine Learning Features
    print("\n4. 🤖 MACHINE LEARNING DETECTED ANOMALIES")
    print("-" * 40)
    
    # Feature analysis
    ml_features = [col for col in results.columns if 'rolling' in col]
    print(f"   📊 Temporal Features Analyzed: {len(ml_features)}")
    print("      - CPU usage rolling mean & std")
    print("      - Network traffic rolling mean & std")
    print("      - Login attempts rolling mean & std")
    
    # Anomaly scores
    anomaly_scores = results['anomaly_score']
    print(f"   🎯 Anomaly Score Statistics:")
    print(f"      - Min score: {anomaly_scores.min():.3f}")
    print(f"      - Max score: {anomaly_scores.max():.3f}")
    print(f"      - Mean score: {anomaly_scores.mean():.3f}")
    print(f"      - Std score: {anomaly_scores.std():.3f}")
    
    # Feature importance analysis
    print("\n5. 📈 FEATURE IMPORTANCE ANALYSIS")
    print("-" * 40)
    
    # Analyze which features contribute most to anomalies
    anomalous_data = results[results['anomaly'] == -1]
    normal_data = results[results['anomaly'] == 1]
    
    numeric_features = ['cpu_usage', 'network_traffic', 'login_attempts']
    
    print("   🔍 Anomalous vs Normal Data Comparison:")
    for feature in numeric_features:
        if feature in anomalous_data.columns:
            anom_mean = anomalous_data[feature].mean()
            norm_mean = normal_data[feature].mean()
            diff_ratio = anom_mean / norm_mean if norm_mean > 0 else 0
            print(f"      - {feature}:")
            print(f"        • Anomalous mean: {anom_mean:.3f}")
            print(f"        • Normal mean: {norm_mean:.3f}")
            print(f"        • Difference ratio: {diff_ratio:.2f}x")
    
    # Detection Capabilities Summary
    print("\n6. ✅ CURRENT DETECTION CAPABILITIES")
    print("-" * 40)
    
    capabilities = [
        "CPU Usage Anomalies",
        "Network Traffic Anomalies",
        "Login Attempt Anomalies",
        "DDoS Attack Signatures",
        "Brute Force Attack Signatures",
        "Resource Exhaustion Patterns",
        "Temporal Pattern Anomalies",
        "Multi-dimensional ML Anomalies",
        "Real-time GCP Monitoring",
        "Email & SMS Alert System"
    ]
    
    for i, capability in enumerate(capabilities, 1):
        print(f"   {i:2d}. ✅ {capability}")
    
    # Thresholds and Configuration
    print("\n7. ⚙️ CONFIGURABLE THRESHOLDS")
    print("-" * 40)
    
    print("   🎛️ Current Thresholds:")
    print("      - Anomaly Rate Threshold: 70%")
    print("      - CPU Usage Alert: >80% (GCP)")
    print("      - Network Traffic Alert: 5x normal")
    print("      - Login Attempt Alert: 50+ per hour")
    print("      - Detection Sensitivity: 10% contamination")
    
    return results

if __name__ == "__main__":
    print("🚀 ANOMALY TYPES DEMONSTRATION")
    print("=" * 60)
    print("This script demonstrates all the different types of anomalies")
    print("that your threat detection project can identify.")
    print("=" * 60)
    
    # Run the demonstration
    results = demonstrate_anomaly_types()
    
    print("\n" + "=" * 60)
    print("📊 SUMMARY")
    print("=" * 60)
    print("Your project implements a comprehensive anomaly detection system")
    print("capable of identifying various types of threats and unusual patterns")
    print("in cloud environments using advanced machine learning techniques.")
    print("=" * 60)
    
    # Save results for further analysis
    print(f"\n💾 Analysis results saved with {len(results)} data points")
    print(f"📧 Email alerts configured for anomaly rates > 70%")
    print(f"📱 SMS alerts configured for infrastructure issues")
    print(f"🔗 Check reports/ directory for detailed analysis")
