"""
Monitoring Model for MVC Architecture
Handles GCP cloud monitoring and metrics collection
"""

import time
import numpy as np
from typing import Dict, List, Any
from datetime import datetime
from .gcp_cloud_model import GCPCloudModel

class MonitoringModel:
    """Model for GCP cloud monitoring and metrics"""
    
    def __init__(self, project_id: str = "mimetic-asset-462914-d9"):
        self.gcp_cloud = GCPCloudModel(project_id)
        self.metrics_history = []
        self.anomaly_threshold = 80  # Default threshold
        print("🌩️ Monitoring Model initialized with GCP Cloud integration")
    
    def get_current_metrics(self) -> Dict[str, Any]:
        """Get current metrics from GCP cloud instances"""
        try:
            # Get cloud metrics instead of local system metrics
            cloud_metrics = self.gcp_cloud.get_cloud_metrics(hours=1)
            
            if cloud_metrics.get('success'):
                metrics = cloud_metrics['metrics']
                
                # Format for compatibility with existing code
                formatted_metrics = {
                    'timestamp': datetime.now().isoformat(),
                    'source': cloud_metrics.get('source', 'gcp_cloud'),
                    'cpu_percent': metrics.get('cpu_utilization_avg', 0),
                    'cpu_max': metrics.get('cpu_utilization_max', 0),
                    'network_bytes_total': metrics.get('network_bytes_total', 0),
                    'data_points': metrics.get('data_points', 0),
                    'instances_monitored': metrics.get('instances_monitored', 0),
                    'project_id': self.gcp_cloud.project_id
                }
                
                # Store in history
                self.metrics_history.append(formatted_metrics)
                
                # Keep only last 100 readings
                if len(self.metrics_history) > 100:
                    self.metrics_history = self.metrics_history[-100:]
                
                return formatted_metrics
            else:
                return {
                    'error': 'Failed to fetch GCP cloud metrics',
                    'timestamp': datetime.now().isoformat(),
                    'source': 'error'
                }
            
        except Exception as e:
            return {
                'error': str(e),
                'timestamp': datetime.now().isoformat(),
                'source': 'exception'
            }

import time
import psutil
import threading
from typing import Dict, List, Any, Callable
from datetime import datetime
import json

class MonitoringModel:
    """Model for real-time system monitoring"""
    
    def __init__(self):
        self.is_monitoring = False
        self.monitoring_thread = None
        self.metrics_history = []
        self.alert_callbacks = []
        self.alert_thresholds = {
            'cpu_percent': 80.0,
            'memory_percent': 85.0,
            'disk_percent': 90.0
        }
    
    def add_alert_callback(self, callback: Callable[[Dict], None]):
        """Add callback function for alerts"""
        self.alert_callbacks.append(callback)
    
    def set_alert_threshold(self, metric: str, threshold: float):
        """Set alert threshold for a metric"""
        self.alert_thresholds[metric] = threshold
    
    def get_current_metrics(self) -> Dict[str, Any]:
        """Get current system metrics"""
        try:
            # CPU metrics
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            
            # Memory metrics
            memory = psutil.virtual_memory()
            
            # Disk metrics
            disk = psutil.disk_usage('/')
            
            # Network metrics (if available)
            try:
                network = psutil.net_io_counters()
                network_stats = {
                    'bytes_sent': network.bytes_sent,
                    'bytes_recv': network.bytes_recv,
                    'packets_sent': network.packets_sent,
                    'packets_recv': network.packets_recv
                }
            except:
                network_stats = {}
            
            metrics = {
                'timestamp': datetime.now().isoformat(),
                'cpu': {
                    'percent': cpu_percent,
                    'count': cpu_count
                },
                'memory': {
                    'total': memory.total,
                    'available': memory.available,
                    'percent': memory.percent,
                    'used': memory.used
                },
                'disk': {
                    'total': disk.total,
                    'used': disk.used,
                    'free': disk.free,
                    'percent': (disk.used / disk.total) * 100
                },
                'network': network_stats
            }
            
            return metrics
            
        except Exception as e:
            return {
                'timestamp': datetime.now().isoformat(),
                'error': str(e),
                'cpu': {'percent': 0, 'count': 1},
                'memory': {'percent': 0},
                'disk': {'percent': 0}
            }
    
    def check_alerts(self, metrics: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check if any metrics exceed alert thresholds"""
        alerts = []
        
        # Check CPU alert
        cpu_percent = metrics.get('cpu', {}).get('percent', 0)
        if cpu_percent > self.alert_thresholds.get('cpu_percent', 80):
            alerts.append({
                'type': 'cpu_high',
                'metric': 'CPU Usage',
                'value': cpu_percent,
                'threshold': self.alert_thresholds['cpu_percent'],
                'severity': 'critical' if cpu_percent > 95 else 'warning',
                'timestamp': metrics['timestamp']
            })
        
        # Check Memory alert
        memory_percent = metrics.get('memory', {}).get('percent', 0)
        if memory_percent > self.alert_thresholds.get('memory_percent', 85):
            alerts.append({
                'type': 'memory_high',
                'metric': 'Memory Usage',
                'value': memory_percent,
                'threshold': self.alert_thresholds['memory_percent'],
                'severity': 'critical' if memory_percent > 95 else 'warning',
                'timestamp': metrics['timestamp']
            })
        
        # Check Disk alert
        disk_percent = metrics.get('disk', {}).get('percent', 0)
        if disk_percent > self.alert_thresholds.get('disk_percent', 90):
            alerts.append({
                'type': 'disk_high',
                'metric': 'Disk Usage',
                'value': disk_percent,
                'threshold': self.alert_thresholds['disk_percent'],
                'severity': 'critical' if disk_percent > 98 else 'warning',
                'timestamp': metrics['timestamp']
            })
        
        return alerts
    
    def _monitoring_loop(self, interval: float = 5.0):
        """Internal monitoring loop"""
        while self.is_monitoring:
            try:
                # Get current metrics
                metrics = self.get_current_metrics()
                
                # Add to history
                self.metrics_history.append(metrics)
                
                # Keep only last 1000 entries
                if len(self.metrics_history) > 1000:
                    self.metrics_history = self.metrics_history[-1000:]
                
                # Check for alerts
                alerts = self.check_alerts(metrics)
                
                # Trigger alert callbacks
                for alert in alerts:
                    for callback in self.alert_callbacks:
                        try:
                            callback(alert)
                        except Exception as e:
                            print(f"Alert callback error: {e}")
                
                # Wait for next iteration
                time.sleep(interval)
                
            except Exception as e:
                print(f"Monitoring loop error: {e}")
                time.sleep(interval)
    
    def start_monitoring(self, interval: float = 5.0) -> bool:
        """Start real-time monitoring"""
        if self.is_monitoring:
            return False  # Already monitoring
        
        self.is_monitoring = True
        self.monitoring_thread = threading.Thread(
            target=self._monitoring_loop,
            args=(interval,),
            daemon=True
        )
        self.monitoring_thread.start()
        return True
    
    def stop_monitoring(self) -> bool:
        """Stop real-time monitoring"""
        if not self.is_monitoring:
            return False  # Not monitoring
        
        self.is_monitoring = False
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=2)
        return True
    
    def get_metrics_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent metrics history"""
        return self.metrics_history[-limit:] if self.metrics_history else []
    
    def get_monitoring_summary(self) -> Dict[str, Any]:
        """Get monitoring status summary"""
        if not self.metrics_history:
            return {
                'status': 'no_data',
                'message': 'No monitoring data available'
            }
        
        recent_metrics = self.metrics_history[-10:] if len(self.metrics_history) >= 10 else self.metrics_history
        
        # Calculate averages
        avg_cpu = sum(m.get('cpu', {}).get('percent', 0) for m in recent_metrics) / len(recent_metrics)
        avg_memory = sum(m.get('memory', {}).get('percent', 0) for m in recent_metrics) / len(recent_metrics)
        avg_disk = sum(m.get('disk', {}).get('percent', 0) for m in recent_metrics) / len(recent_metrics)
        
        return {
            'status': 'active' if self.is_monitoring else 'stopped',
            'total_samples': len(self.metrics_history),
            'monitoring_active': self.is_monitoring,
            'averages': {
                'cpu_percent': round(avg_cpu, 2),
                'memory_percent': round(avg_memory, 2),
                'disk_percent': round(avg_disk, 2)
            },
            'thresholds': self.alert_thresholds,
            'last_update': self.metrics_history[-1]['timestamp'] if self.metrics_history else None
        }
