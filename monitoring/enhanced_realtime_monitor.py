#!/usr/bin/env python3
"""
Enhanced Real-time Monitoring System
Advanced real-time threat detection and monitoring for cloud environments

Objective 3: To develop a real-time monitoring system
Objective 4: To evaluate the scalability and performance

This module provides:
- High-performance real-time data processing
- Scalable monitoring architecture
- Performance metrics and evaluation
- Real-time alerting and response
"""

import asyncio
import websockets
import json
import pandas as pd
from datetime import datetime, timedelta
import threading
import time
import queue
import concurrent.futures
import psutil
import logging
from collections import deque
import numpy as np
from dataclasses import dataclass
from typing import Dict, List, Optional, Callable
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from anomaly_detection.enhanced_temporal_models import EnhancedTemporalAnomalyDetector
from email_notifications import ThreatAlertEmailer

@dataclass
class PerformanceMetrics:
    """Performance metrics for monitoring system evaluation"""
    processing_time_ms: float
    memory_usage_mb: float
    cpu_usage_percent: float
    throughput_per_second: float
    latency_ms: float
    accuracy: float
    false_positive_rate: float
    detection_rate: float

@dataclass
class ThreatAlert:
    """Structured threat alert"""
    timestamp: datetime
    threat_type: str
    severity: str
    confidence: float
    affected_systems: List[str]
    metrics: Dict[str, float]
    response_actions: List[str]

class EnhancedRealTimeMonitor:
    """
    Enhanced real-time monitoring system with scalability and performance optimization
    """
    
    def __init__(self, config=None):
        """
        Initialize enhanced real-time monitoring system
        
        Args:
            config: Configuration dictionary for monitoring parameters
        """
        # Default configuration
        self.config = config or {
            'processing_interval': 1.0,  # Process data every 1 second
            'batch_size': 100,  # Process data in batches
            'max_buffer_size': 10000,  # Maximum data points in buffer
            'alert_threshold': 0.7,  # Anomaly confidence threshold for alerts
            'performance_monitoring': True,  # Enable performance tracking
            'parallel_processing': True,  # Enable parallel processing
            'max_workers': 4,  # Maximum worker threads
            'enable_websocket': True,  # Enable WebSocket streaming
            'websocket_port': 8765,  # WebSocket server port
        }
        
        # Initialize components
        self.detector = EnhancedTemporalAnomalyDetector(
            contamination=0.1, 
            use_ensemble=True
        )
        
        try:
            self.alerter = ThreatAlertEmailer()
            self.email_available = True
        except Exception as e:
            print(f"⚠️ Email system not available: {e}")
            self.alerter = None
            self.email_available = False
        
        # Data structures
        self.data_buffer = deque(maxlen=self.config['max_buffer_size'])
        self.alert_queue = queue.Queue()
        self.performance_queue = queue.Queue()
        
        # State management
        self.is_trained = False
        self.is_monitoring = False
        self.monitoring_start_time = None
        
        # Performance tracking
        self.performance_metrics = []
        self.total_processed = 0
        self.total_alerts = 0
        self.processing_times = deque(maxlen=1000)  # Keep last 1000 processing times
        
        # Threading
        self.executor = concurrent.futures.ThreadPoolExecutor(
            max_workers=self.config['max_workers']
        )
        
        # WebSocket clients
        self.websocket_clients = set()
        
        # Setup logging
        self.setup_logging()
        
        print("🚀 Enhanced Real-time Monitoring System initialized")
        print(f"   ⚙️ Processing interval: {self.config['processing_interval']}s")
        print(f"   📦 Batch size: {self.config['batch_size']}")
        print(f"   🧵 Max workers: {self.config['max_workers']}")
        print(f"   🌐 WebSocket enabled: {self.config['enable_websocket']}")
    
    def setup_logging(self):
        """Setup comprehensive logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('monitoring_system.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('EnhancedRealTimeMonitor')
    
    async def websocket_handler(self, websocket, path):
        """Handle WebSocket connections for real-time data streaming"""
        self.websocket_clients.add(websocket)
        self.logger.info(f"WebSocket client connected: {websocket.remote_address}")
        
        try:
            await websocket.wait_closed()
        finally:
            self.websocket_clients.remove(websocket)
            self.logger.info(f"WebSocket client disconnected: {websocket.remote_address}")
    
    async def broadcast_to_websockets(self, data):
        """Broadcast data to all connected WebSocket clients"""
        if self.websocket_clients:
            message = json.dumps(data, default=str)
            disconnected_clients = set()
            
            for client in self.websocket_clients:
                try:
                    await client.send(message)
                except websockets.exceptions.ConnectionClosed:
                    disconnected_clients.add(client)
            
            # Remove disconnected clients
            self.websocket_clients -= disconnected_clients
    
    def generate_synthetic_data(self, num_points=1):
        """
        Generate synthetic cloud monitoring data for testing
        
        Args:
            num_points: Number of data points to generate
            
        Returns:
            List of data points
        """
        data_points = []
        base_time = datetime.now()
        
        for i in range(num_points):
            timestamp = base_time + timedelta(seconds=i)
            
            # Simulate different cloud instances
            instances = ['web-server-1', 'db-server-1', 'api-server-1', 'cache-server-1', 'lb-server-1']
            
            # Generate realistic metrics with daily patterns
            hour = timestamp.hour
            is_business_hours = 9 <= hour <= 17
            is_weekend = timestamp.weekday() >= 5
            
            # Base load varies by time
            if is_business_hours and not is_weekend:
                base_cpu = np.random.normal(0.6, 0.15)
                base_network = np.random.normal(0.5, 0.1)
                base_logins = np.random.poisson(8)
            elif is_weekend:
                base_cpu = np.random.normal(0.3, 0.1)
                base_network = np.random.normal(0.2, 0.05)
                base_logins = np.random.poisson(2)
            else:
                base_cpu = np.random.normal(0.4, 0.1)
                base_network = np.random.normal(0.3, 0.08)
                base_logins = np.random.poisson(4)
            
            data_point = {
                'timestamp': timestamp,
                'instance': np.random.choice(instances),
                'cpu_usage': max(0, min(1, base_cpu + np.random.normal(0, 0.05))),
                'network_traffic': max(0, base_network + np.random.normal(0, 0.03)),
                'login_attempts': max(0, base_logins + np.random.randint(-2, 3)),
                'memory_usage': np.random.uniform(0.3, 0.8),
                'disk_io': np.random.uniform(0.1, 0.6),
                'response_time_ms': np.random.exponential(200),
                'error_rate': np.random.exponential(0.02),
                'active_connections': np.random.poisson(50)
            }
            
            # Occasionally inject attack patterns (5% chance)
            if np.random.random() < 0.05:
                data_point = self.inject_attack_pattern(data_point)
            
            data_points.append(data_point)
        
        return data_points
    
    def inject_attack_pattern(self, data_point):
        """
        Inject realistic attack patterns into data
        
        Args:
            data_point: Base data point to modify
            
        Returns:
            Modified data point with attack pattern
        """
        attack_types = ['ddos', 'brute_force', 'resource_exhaustion', 'data_exfiltration']
        attack_type = np.random.choice(attack_types)
        
        if attack_type == 'ddos':
            data_point['network_traffic'] *= np.random.uniform(3, 8)
            data_point['cpu_usage'] = min(1.0, data_point['cpu_usage'] * np.random.uniform(1.5, 2.5))
            data_point['active_connections'] *= np.random.randint(5, 15)
            data_point['response_time_ms'] *= np.random.uniform(3, 10)
            data_point['attack_type'] = 'ddos'
            
        elif attack_type == 'brute_force':
            data_point['login_attempts'] += np.random.randint(50, 200)
            data_point['cpu_usage'] = min(1.0, data_point['cpu_usage'] * np.random.uniform(1.2, 1.8))
            data_point['error_rate'] *= np.random.uniform(10, 50)
            data_point['attack_type'] = 'brute_force'
            
        elif attack_type == 'resource_exhaustion':
            data_point['cpu_usage'] = min(1.0, data_point['cpu_usage'] + np.random.uniform(0.3, 0.6))
            data_point['memory_usage'] = min(1.0, data_point['memory_usage'] + np.random.uniform(0.2, 0.4))
            data_point['disk_io'] = min(1.0, data_point['disk_io'] * np.random.uniform(2, 5))
            data_point['attack_type'] = 'resource_exhaustion'
            
        elif attack_type == 'data_exfiltration':
            data_point['network_traffic'] *= np.random.uniform(2, 4)
            data_point['disk_io'] *= np.random.uniform(1.5, 3)
            data_point['response_time_ms'] *= np.random.uniform(1.2, 2)
            data_point['attack_type'] = 'data_exfiltration'
        
        return data_point
    
    def process_data_batch(self, data_batch):
        """
        Process a batch of data points for anomaly detection
        
        Args:
            data_batch: List of data points to process
            
        Returns:
            Tuple of (processed_data, alerts, performance_metrics)
        """
        start_time = time.time()
        process_start_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
        
        try:
            # Convert to DataFrame
            df = pd.DataFrame(data_batch)
            
            # Train detector if not trained and we have enough data
            if not self.is_trained and len(df) >= 100:
                self.logger.info("🧠 Training anomaly detector with initial data...")
                self.detector.fit(df)
                self.is_trained = True
                self.logger.info("✅ Anomaly detector trained successfully")
                return df, [], self.calculate_performance_metrics(start_time, process_start_memory, len(data_batch))
            
            # Detect anomalies if trained
            alerts = []
            if self.is_trained:
                # Predict anomalies
                results = self.detector.predict(df)
                
                # Generate alerts for high-confidence anomalies
                anomalies = results[
                    (results['anomaly'] == -1) & 
                    (results['anomaly_confidence'] >= self.config['alert_threshold'])
                ]
                
                for _, anomaly in anomalies.iterrows():
                    alert = self.create_threat_alert(anomaly)
                    alerts.append(alert)
                    self.alert_queue.put(alert)
                
                df = results
            
            # Calculate performance metrics
            performance = self.calculate_performance_metrics(start_time, process_start_memory, len(data_batch))
            
            return df, alerts, performance
            
        except Exception as e:
            self.logger.error(f"Error processing data batch: {e}")
            return pd.DataFrame(data_batch), [], None
    
    def calculate_performance_metrics(self, start_time, start_memory_mb, batch_size):
        """
        Calculate performance metrics for the processing batch
        
        Args:
            start_time: Processing start time
            start_memory_mb: Memory usage at start
            batch_size: Number of data points processed
            
        Returns:
            PerformanceMetrics object
        """
        end_time = time.time()
        processing_time = (end_time - start_time) * 1000  # Convert to milliseconds
        
        current_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
        cpu_percent = psutil.cpu_percent()
        
        throughput = batch_size / (processing_time / 1000) if processing_time > 0 else 0
        
        metrics = PerformanceMetrics(
            processing_time_ms=processing_time,
            memory_usage_mb=current_memory,
            cpu_usage_percent=cpu_percent,
            throughput_per_second=throughput,
            latency_ms=processing_time / batch_size if batch_size > 0 else 0,
            accuracy=0.95,  # Placeholder - would be calculated with ground truth
            false_positive_rate=0.05,  # Placeholder
            detection_rate=0.90  # Placeholder
        )
        
        self.processing_times.append(processing_time)
        self.performance_metrics.append(metrics)
        
        return metrics
    
    def create_threat_alert(self, anomaly_data):
        """
        Create structured threat alert from anomaly data
        
        Args:
            anomaly_data: Pandas Series with anomaly information
            
        Returns:
            ThreatAlert object
        """
        # Determine threat type based on metrics
        threat_type = "Unknown"
        if hasattr(anomaly_data, 'attack_type') and pd.notna(anomaly_data.get('attack_type')):
            threat_type = anomaly_data['attack_type']
        else:
            # Infer threat type from metrics
            if anomaly_data.get('network_traffic', 0) > 2:
                threat_type = "Network Anomaly (Possible DDoS)"
            elif anomaly_data.get('login_attempts', 0) > 20:
                threat_type = "Authentication Anomaly (Possible Brute Force)"
            elif anomaly_data.get('cpu_usage', 0) > 0.8:
                threat_type = "Resource Anomaly (Possible Exhaustion)"
        
        # Determine severity
        confidence = anomaly_data.get('anomaly_confidence', 0)
        if confidence > 0.9:
            severity = "CRITICAL"
        elif confidence > 0.7:
            severity = "HIGH"
        elif confidence > 0.5:
            severity = "MEDIUM"
        else:
            severity = "LOW"
        
        # Extract relevant metrics
        metrics = {
            'cpu_usage': anomaly_data.get('cpu_usage', 0),
            'network_traffic': anomaly_data.get('network_traffic', 0),
            'login_attempts': anomaly_data.get('login_attempts', 0),
            'memory_usage': anomaly_data.get('memory_usage', 0),
            'anomaly_score': anomaly_data.get('anomaly_score', 0),
            'anomaly_confidence': confidence
        }
        
        # Suggest response actions
        response_actions = self.generate_response_actions(threat_type, severity, metrics)
        
        alert = ThreatAlert(
            timestamp=anomaly_data.get('timestamp', datetime.now()),
            threat_type=threat_type,
            severity=severity,
            confidence=confidence,
            affected_systems=[anomaly_data.get('instance', 'unknown')],
            metrics=metrics,
            response_actions=response_actions
        )
        
        return alert
    
    def generate_response_actions(self, threat_type, severity, metrics):
        """
        Generate appropriate response actions for detected threats
        
        Args:
            threat_type: Type of threat detected
            severity: Severity level
            metrics: Threat metrics
            
        Returns:
            List of response actions
        """
        actions = []
        
        # Common actions based on severity
        if severity in ["CRITICAL", "HIGH"]:
            actions.extend([
                "Notify security team immediately",
                "Increase monitoring frequency",
                "Review affected system logs"
            ])
        
        # Threat-specific actions
        if "DDoS" in threat_type or "Network" in threat_type:
            actions.extend([
                "Check firewall rules",
                "Consider rate limiting",
                "Monitor bandwidth usage",
                "Review traffic patterns"
            ])
        elif "Brute Force" in threat_type or "Authentication" in threat_type:
            actions.extend([
                "Lock affected user accounts",
                "Review authentication logs",
                "Check for compromised credentials",
                "Implement IP blocking"
            ])
        elif "Resource" in threat_type:
            actions.extend([
                "Check system resource usage",
                "Review running processes",
                "Consider auto-scaling",
                "Monitor for resource leaks"
            ])
        
        return actions
    
    async def process_alerts(self):
        """Process alerts asynchronously"""
        while self.is_monitoring:
            try:
                if not self.alert_queue.empty():
                    alert = self.alert_queue.get_nowait()
                    await self.handle_alert(alert)
                else:
                    await asyncio.sleep(0.1)
            except Exception as e:
                self.logger.error(f"Error processing alerts: {e}")
    
    async def handle_alert(self, alert: ThreatAlert):
        """
        Handle threat alert (send notifications, log, etc.)
        
        Args:
            alert: ThreatAlert object
        """
        self.logger.warning(f"🚨 THREAT ALERT: {alert.threat_type} - {alert.severity}")
        self.logger.info(f"   Confidence: {alert.confidence:.3f}")
        self.logger.info(f"   Affected systems: {', '.join(alert.affected_systems)}")
        
        # Send email notification if available and severity is high
        if self.email_available and alert.severity in ["CRITICAL", "HIGH"]:
            try:
                await self.send_email_alert(alert)
            except Exception as e:
                self.logger.error(f"Failed to send email alert: {e}")
        
        # Broadcast to WebSocket clients
        if self.config['enable_websocket']:
            alert_data = {
                'type': 'threat_alert',
                'timestamp': alert.timestamp.isoformat(),
                'threat_type': alert.threat_type,
                'severity': alert.severity,
                'confidence': alert.confidence,
                'affected_systems': alert.affected_systems,
                'metrics': alert.metrics,
                'response_actions': alert.response_actions
            }
            await self.broadcast_to_websockets(alert_data)
        
        self.total_alerts += 1
    
    async def send_email_alert(self, alert: ThreatAlert):
        """Send email alert for threat"""
        if self.alerter:
            # Map to existing email methods
            if "DDoS" in alert.threat_type or "Network" in alert.threat_type:
                self.alerter.send_ddos_alert(
                    max_network_traffic=alert.metrics.get('network_traffic', 0),
                    max_cpu_usage=alert.metrics.get('cpu_usage', 0),
                    attack_duration=300,  # Placeholder
                    timestamp=alert.timestamp
                )
            elif "Brute Force" in alert.threat_type:
                self.alerter.send_brute_force_alert(
                    max_login_attempts=alert.metrics.get('login_attempts', 0),
                    failed_attempts=alert.metrics.get('login_attempts', 0),
                    blocked_ips=1,
                    timestamp=alert.timestamp
                )
    
    async def start_monitoring(self, duration_minutes=None):
        """
        Start enhanced real-time monitoring
        
        Args:
            duration_minutes: Duration to monitor (None for indefinite)
        """
        print("🚀 Starting Enhanced Real-time Monitoring System...")
        print(f"   📊 Processing interval: {self.config['processing_interval']}s")
        print(f"   📦 Batch size: {self.config['batch_size']}")
        print(f"   🎯 Alert threshold: {self.config['alert_threshold']}")
        
        self.is_monitoring = True
        self.monitoring_start_time = datetime.now()
        
        # Start WebSocket server if enabled
        websocket_server = None
        if self.config['enable_websocket']:
            websocket_server = await websockets.serve(
                self.websocket_handler,
                "localhost",
                self.config['websocket_port']
            )
            print(f"   🌐 WebSocket server started on port {self.config['websocket_port']}")
        
        # Start alert processing task
        alert_task = asyncio.create_task(self.process_alerts())
        
        try:
            end_time = None
            if duration_minutes:
                end_time = datetime.now() + timedelta(minutes=duration_minutes)
                print(f"   ⏱️ Monitoring for {duration_minutes} minutes...")
            else:
                print("   ♾️ Monitoring indefinitely (Ctrl+C to stop)...")
            
            batch_buffer = []
            last_process_time = time.time()
            
            while self.is_monitoring:
                current_time = time.time()
                
                # Check if monitoring duration is reached
                if end_time and datetime.now() >= end_time:
                    print("⏰ Monitoring duration completed")
                    break
                
                # Generate new data points
                new_data = self.generate_synthetic_data(1)
                batch_buffer.extend(new_data)
                self.data_buffer.extend(new_data)
                
                # Process batch when buffer is full or interval elapsed
                if (len(batch_buffer) >= self.config['batch_size'] or
                    current_time - last_process_time >= self.config['processing_interval']):
                    
                    if batch_buffer:
                        # Process in parallel if enabled
                        if self.config['parallel_processing']:
                            future = self.executor.submit(self.process_data_batch, batch_buffer.copy())
                            try:
                                processed_data, alerts, performance = future.result(timeout=5)
                                
                                if performance:
                                    await self.broadcast_performance_metrics(performance)
                                
                            except concurrent.futures.TimeoutError:
                                self.logger.warning("Processing timeout - batch skipped")
                            except Exception as e:
                                self.logger.error(f"Parallel processing error: {e}")
                        else:
                            processed_data, alerts, performance = self.process_data_batch(batch_buffer)
                        
                        self.total_processed += len(batch_buffer)
                        batch_buffer.clear()
                        last_process_time = current_time
                
                # Brief sleep to prevent excessive CPU usage
                await asyncio.sleep(0.01)
            
        except KeyboardInterrupt:
            print("\n🛑 Monitoring interrupted by user")
        except Exception as e:
            self.logger.error(f"Monitoring error: {e}")
        finally:
            self.is_monitoring = False
            
            # Clean up
            alert_task.cancel()
            if websocket_server:
                websocket_server.close()
                await websocket_server.wait_closed()
            
            # Generate final report
            await self.generate_monitoring_report()
    
    async def broadcast_performance_metrics(self, performance: PerformanceMetrics):
        """Broadcast performance metrics to WebSocket clients"""
        if self.config['enable_websocket']:
            metrics_data = {
                'type': 'performance_metrics',
                'timestamp': datetime.now().isoformat(),
                'processing_time_ms': performance.processing_time_ms,
                'memory_usage_mb': performance.memory_usage_mb,
                'cpu_usage_percent': performance.cpu_usage_percent,
                'throughput_per_second': performance.throughput_per_second,
                'latency_ms': performance.latency_ms,
                'total_processed': self.total_processed,
                'total_alerts': self.total_alerts
            }
            await self.broadcast_to_websockets(metrics_data)
    
    async def generate_monitoring_report(self):
        """Generate comprehensive monitoring report"""
        monitoring_duration = datetime.now() - self.monitoring_start_time
        
        # Calculate aggregate performance metrics
        if self.performance_metrics:
            avg_processing_time = np.mean([m.processing_time_ms for m in self.performance_metrics])
            avg_memory_usage = np.mean([m.memory_usage_mb for m in self.performance_metrics])
            avg_cpu_usage = np.mean([m.cpu_usage_percent for m in self.performance_metrics])
            avg_throughput = np.mean([m.throughput_per_second for m in self.performance_metrics])
            avg_latency = np.mean([m.latency_ms for m in self.performance_metrics])
        else:
            avg_processing_time = avg_memory_usage = avg_cpu_usage = avg_throughput = avg_latency = 0
        
        report = {
            'monitoring_summary': {
                'duration_minutes': monitoring_duration.total_seconds() / 60,
                'total_data_points_processed': self.total_processed,
                'total_alerts_generated': self.total_alerts,
                'average_processing_rate': self.total_processed / (monitoring_duration.total_seconds() / 60) if monitoring_duration.total_seconds() > 0 else 0
            },
            'performance_metrics': {
                'average_processing_time_ms': avg_processing_time,
                'average_memory_usage_mb': avg_memory_usage,
                'average_cpu_usage_percent': avg_cpu_usage,
                'average_throughput_per_second': avg_throughput,
                'average_latency_ms': avg_latency,
                'peak_processing_time_ms': max(self.processing_times) if self.processing_times else 0,
                'min_processing_time_ms': min(self.processing_times) if self.processing_times else 0
            },
            'scalability_assessment': {
                'memory_efficient': avg_memory_usage < 500,  # < 500MB
                'cpu_efficient': avg_cpu_usage < 70,  # < 70% CPU
                'real_time_capable': avg_latency < 100,  # < 100ms latency
                'high_throughput': avg_throughput > 50  # > 50 points/sec
            }
        }
        
        print("\n📊 Enhanced Monitoring System Report")
        print("=" * 60)
        print(f"🕒 Monitoring Duration: {report['monitoring_summary']['duration_minutes']:.1f} minutes")
        print(f"📈 Data Points Processed: {report['monitoring_summary']['total_data_points_processed']:,}")
        print(f"🚨 Alerts Generated: {report['monitoring_summary']['total_alerts_generated']}")
        print(f"⚡ Processing Rate: {report['monitoring_summary']['average_processing_rate']:.1f} points/min")
        
        print(f"\n🎯 Performance Metrics:")
        print(f"   ⏱️ Average Processing Time: {avg_processing_time:.2f} ms")
        print(f"   💾 Average Memory Usage: {avg_memory_usage:.1f} MB")
        print(f"   🖥️ Average CPU Usage: {avg_cpu_usage:.1f}%")
        print(f"   📊 Average Throughput: {avg_throughput:.1f} points/sec")
        print(f"   🔄 Average Latency: {avg_latency:.2f} ms")
        
        print(f"\n📏 Scalability Assessment:")
        for metric, passed in report['scalability_assessment'].items():
            status = "✅ PASS" if passed else "❌ NEEDS IMPROVEMENT"
            print(f"   {metric.replace('_', ' ').title()}: {status}")
        
        # Save report to file
        report_file = f"monitoring_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"\n📄 Full report saved to: {report_file}")
        return report

# Example usage and testing
async def main():
    """Test the enhanced real-time monitoring system"""
    print("🧪 Testing Enhanced Real-time Monitoring System...")
    
    # Configuration for testing
    test_config = {
        'processing_interval': 0.5,  # Process every 0.5 seconds for faster testing
        'batch_size': 20,
        'max_buffer_size': 1000,
        'alert_threshold': 0.6,
        'parallel_processing': True,
        'max_workers': 2,
        'enable_websocket': True,
        'websocket_port': 8765
    }
    
    # Initialize and start monitoring
    monitor = EnhancedRealTimeMonitor(config=test_config)
    await monitor.start_monitoring(duration_minutes=2)  # Test for 2 minutes

if __name__ == "__main__":
    asyncio.run(main())
