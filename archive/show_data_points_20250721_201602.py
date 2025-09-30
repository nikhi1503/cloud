#!/usr/bin/env python3
"""
Data Point Files Display Script
Final Year Project: Enhancing Threat Detection in Cloud Environments Through Temporal Anomaly Modeling

This script displays all data point files in the threat detection system,
following the modular architecture for data ingestion, preprocessing, and analysis.
"""

import pandas as pd
import json
import os
from datetime import datetime

def display_data_point_files():
    """Display all data point files in the threat detection project"""
    
    print("📊 DATA POINT FILES IN THREAT DETECTION PROJECT")
    print("=" * 70)
    print("Project: Enhancing Threat Detection in Cloud Environments")
    print("Through Temporal Anomaly Modeling")
    print("=" * 70)
    
    # 1. Main CSV Data Files
    print("\n📈 CSV DATA FILES (Temporal Anomaly Data)")
    print("-" * 50)
    
    if os.path.exists('current_anomaly_data.csv'):
        print("📄 current_anomaly_data.csv")
        df = pd.read_csv('current_anomaly_data.csv')
        print(f"   📊 Shape: {df.shape[0]} rows × {df.shape[1]} columns")
        print(f"   📅 Time Range: {df['timestamp'].min()} → {df['timestamp'].max()}")
        print(f"   🏷️  Features: {list(df.columns)}")
        
        # Anomaly analysis
        if 'is_anomaly' in df.columns:
            anomalies = df['is_anomaly'].sum()
            anomaly_rate = (anomalies / len(df)) * 100
            print(f"   🚨 Anomalies: {anomalies}/{len(df)} ({anomaly_rate:.1f}%)")
        
        print(f"   📋 Sample Data:")
        print("   " + "-" * 60)
        sample_data = df.head(3)
        for _, row in sample_data.iterrows():
            timestamp = row['timestamp']
            cpu = row['cpu_usage']
            network = row['network_traffic']
            logins = row['failed_login_attempts']
            is_anomaly = row['is_anomaly']
            status = "🚨 ANOMALY" if is_anomaly else "✅ NORMAL"
            print(f"   {timestamp[:19]} | CPU:{cpu:.3f} | Net:{network:.3f} | Logins:{logins} | {status}")
        
        # Show anomalous data points
        anomaly_data = df[df['is_anomaly'] == True]
        if len(anomaly_data) > 0:
            print(f"\n   🔥 ANOMALOUS DATA POINTS:")
            for _, row in anomaly_data.iterrows():
                timestamp = row['timestamp']
                cpu = row['cpu_usage']
                network = row['network_traffic']
                logins = row['failed_login_attempts']
                score = row['anomaly_score']
                print(f"   🚨 {timestamp[:19]} | CPU:{cpu:.3f} | Net:{network:.3f} | Logins:{logins:3.0f} | Score:{score}")
        
        print()
    else:
        print("❌ current_anomaly_data.csv not found")
    
    # 2. JSON Configuration Files
    print("\n🔧 JSON DATA FILES (Real-time Status)")
    print("-" * 50)
    
    # Current anomaly status
    if os.path.exists('current_anomaly.json'):
        print("📄 current_anomaly.json")
        with open('current_anomaly.json', 'r') as f:
            anomaly_data = json.load(f)
        
        print(f"   🕒 Timestamp: {anomaly_data.get('timestamp', 'Unknown')}")
        print(f"   📊 Current Metrics:")
        
        metrics = anomaly_data.get('current_metrics', {})
        for key, value in metrics.items():
            if key == 'cpu_usage':
                print(f"      🖥️  CPU Usage: {value:.3f}")
            elif key == 'network_traffic':
                print(f"      🌐 Network Traffic: {value:.3f}x")
            elif key == 'failed_login_attempts':
                print(f"      🔐 Failed Logins: {value}")
            elif key == 'anomaly_score':
                print(f"      🎯 Anomaly Score: {value}")
        
        status = "🚨 ANOMALY DETECTED" if anomaly_data.get('anomaly_detected', False) else "✅ NORMAL"
        print(f"   🎯 Status: {status}")
        print(f"   📈 Total Anomalies: {anomaly_data.get('total_anomalies', 0)}")
        print(f"   📊 Anomaly Rate: {anomaly_data.get('anomaly_rate', 0)*100:.1f}%")
        print()
    
    # GCP incident status
    if os.path.exists('gcp_incident_status.json'):
        print("📄 gcp_incident_status.json")
        with open('gcp_incident_status.json', 'r') as f:
            gcp_data = json.load(f)
        
        print(f"   🕒 Last Updated: {gcp_data.get('timestamp', 'Unknown')}")
        
        incidents = gcp_data.get('incidents', [])
        print(f"   🚨 Active Incidents: {len(incidents)}")
        
        for i, incident in enumerate(incidents, 1):
            name = incident.get('name', 'Unknown')
            status = incident.get('status', 'Unknown')
            severity = incident.get('severity', 'Unknown')
            print(f"      {i}. {name}")
            print(f"         Status: {status} | Severity: {severity}")
        
        alerts = gcp_data.get('alerts', [])
        print(f"   ⚠️  Alert Policies: {len(alerts)}")
        
        summary = gcp_data.get('summary', {})
        if summary:
            print(f"   📊 System Status: {summary.get('status', 'Unknown')}")
            print(f"   📱 Notification Channels: {summary.get('notification_channels', 0)}")
        print()
    
    # 3. Module Data Files
    print("\n🧩 MODULE DATA FILES")
    print("-" * 50)
    
    modules = ['data_ingestion', 'anomaly_detection', 'cloud_integration', 'preprocessing', 'simulation']
    
    for module in modules:
        if os.path.exists(module):
            print(f"📁 {module}/")
            try:
                files = os.listdir(module)
                data_files = [f for f in files if f.endswith(('.py', '.csv', '.json')) and not f.startswith('__')]
                
                for file in data_files:
                    file_path = os.path.join(module, file)
                    file_size = os.path.getsize(file_path)
                    
                    if file.endswith('.py'):
                        print(f"   🐍 {file} ({file_size:,} bytes)")
                    elif file.endswith('.csv'):
                        print(f"   📊 {file} ({file_size:,} bytes)")
                    elif file.endswith('.json'):
                        print(f"   🔧 {file} ({file_size:,} bytes)")
                
                if not data_files:
                    print(f"   📂 No data files found")
                    
            except PermissionError:
                print(f"   ❌ Access denied")
            
            print()
    
    # 4. Archive Summary
    print("\n📦 ARCHIVED DATA")
    print("-" * 50)
    
    if os.path.exists('archive'):
        archive_files = os.listdir('archive')
        csv_files = [f for f in archive_files if f.endswith('.csv')]
        json_files = [f for f in archive_files if f.endswith('.json')]
        
        print(f"📊 CSV Files: {len(csv_files)}")
        print(f"🔧 JSON Files: {len(json_files)}")
        print(f"📄 Total Archived: {len(archive_files)} files")
        
        if csv_files:
            print(f"   Recent CSV: {csv_files[-1] if csv_files else 'None'}")
        if json_files:
            print(f"   Recent JSON: {json_files[-1] if json_files else 'None'}")
    else:
        print("📂 No archive directory found")
    
    print("\n" + "=" * 70)
    print("📊 DATA POINT FILE SUMMARY COMPLETE")
    print("🎯 Ready for Temporal Anomaly Modeling Analysis")
    print("=" * 70)

def show_data_statistics():
    """Show detailed statistics of the main data file"""
    
    print("\n📈 DETAILED DATA ANALYSIS")
    print("=" * 50)
    
    if os.path.exists('current_anomaly_data.csv'):
        df = pd.read_csv('current_anomaly_data.csv')
        
        print(f"📊 Dataset Overview:")
        print(f"   Total Records: {len(df):,}")
        print(f"   Time Span: {df['timestamp'].min()} to {df['timestamp'].max()}")
        print(f"   Features: {len(df.columns)} columns")
        
        print(f"\n📈 Feature Statistics:")
        numeric_cols = ['cpu_usage', 'network_traffic', 'failed_login_attempts', 'memory_usage', 'disk_io']
        
        for col in numeric_cols:
            if col in df.columns:
                mean_val = df[col].mean()
                std_val = df[col].std()
                min_val = df[col].min()
                max_val = df[col].max()
                print(f"   {col.replace('_', ' ').title()}:")
                print(f"      Mean: {mean_val:.3f} | Std: {std_val:.3f}")
                print(f"      Range: {min_val:.3f} → {max_val:.3f}")
        
        # Anomaly analysis
        if 'is_anomaly' in df.columns:
            normal_data = df[df['is_anomaly'] == False]
            anomaly_data = df[df['is_anomaly'] == True]
            
            print(f"\n🚨 Anomaly Analysis:")
            print(f"   Normal Records: {len(normal_data):,}")
            print(f"   Anomalous Records: {len(anomaly_data):,}")
            print(f"   Anomaly Rate: {len(anomaly_data)/len(df)*100:.2f}%")
            
            if len(anomaly_data) > 0:
                print(f"\n🔥 Anomaly Characteristics:")
                for col in ['cpu_usage', 'network_traffic', 'failed_login_attempts']:
                    if col in anomaly_data.columns:
                        avg_normal = normal_data[col].mean()
                        avg_anomaly = anomaly_data[col].mean()
                        multiplier = avg_anomaly / avg_normal if avg_normal > 0 else 0
                        print(f"   {col.replace('_', ' ').title()}:")
                        print(f"      Normal: {avg_normal:.3f} | Anomaly: {avg_anomaly:.3f} ({multiplier:.1f}x)")

if __name__ == "__main__":
    display_data_point_files()
    show_data_statistics()
