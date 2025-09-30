"""
Console View
Handles all console output and formatting
"""

import time
from typing import Dict, List, Any
from datetime import datetime

class ConsoleView:
    """View for console-based output and formatting"""
    
    def __init__(self):
        self.colors = {
            'reset': '\033[0m',
            'bold': '\033[1m',
            'red': '\033[91m',
            'green': '\033[92m',  
            'yellow': '\033[93m',
            'blue': '\033[94m',
            'purple': '\033[95m',
            'cyan': '\033[96m',
            'white': '\033[97m'
        }
    
    def _colorize(self, text: str, color: str) -> str:
        """Apply color to text"""
        return f"{self.colors.get(color, '')}{text}{self.colors['reset']}"
    
    def print_header(self, title: str, subtitle: str = None):
        """Print formatted header"""
        print("\n" + "=" * 80)
        print(f"🚀 {self._colorize(title, 'bold')}")
        if subtitle:
            print(f"📋 {subtitle}")
        print("=" * 80)
    
    def print_section(self, title: str, content: str = None):
        """Print section header"""
        print(f"\n{self._colorize(title, 'cyan')}")
        print("-" * 60)
        if content:
            print(content)
    
    def print_objectives(self, objectives: List[str]):
        """Print project objectives"""
        print(f"\n🎯 {self._colorize('PROJECT OBJECTIVES ADDRESSED:', 'bold')}")
        for i, objective in enumerate(objectives, 1):
            print(f"   {i}. ✅ {objective}")
    
    def print_initialization_status(self, component: str, details: Dict[str, Any] = None):
        """Print component initialization status"""
        print(f"\n🔧 Initializing {component}...")
        if details:
            for key, value in details.items():
                print(f"   {key}: {value}")
        print(f"   ✅ {component} initialized")
    
    def print_service_status(self, services: List[Dict[str, str]]):
        """Print service status"""
        print(f"\n🔧 Starting All Project Services...")
        print("-" * 50)
        
        for service in services:
            name = service.get('name', 'Unknown Service')
            url = service.get('url', 'N/A')
            status = service.get('status', 'Unknown')
            
            if status == 'running':
                print(f"   ✅ {name}: {url}")
            else:
                print(f"   ❌ {name}: {status}")
    
    def print_step(self, step_number: int, title: str, description: str = None):
        """Print demo step"""
        print(f"\n🎯 STEP {step_number}: {self._colorize(title.upper(), 'bold')}")
        print("=" * 70)
        if description:
            print(description)
    
    def print_progress(self, current: int, total: int, message: str = "Processing"):
        """Print progress indicator"""
        percentage = (current / total) * 100
        bar_length = 40
        filled_length = int(bar_length * current // total)
        bar = '█' * filled_length + '-' * (bar_length - filled_length)
        print(f"\r{message}: |{bar}| {percentage:.1f}% ({current}/{total})", end='', flush=True)
    
    def print_cpu_stress_status(self, time_elapsed: int, cpu_current: float, max_cpu: float, remaining: int):
        """Print CPU stress test status"""
        print(f"⏱️ Time: {time_elapsed:05d}s | CPU: {cpu_current:5.1f}% | Max: {max_cpu:5.1f}% | Remaining: {remaining:05d}s")
    
    def print_alert(self, alert_type: str, message: str, severity: str = "info"):
        """Print alert message"""
        icons = {
            'info': 'ℹ️',
            'warning': '⚠️', 
            'error': '❌',
            'success': '✅',
            'critical': '🚨'
        }
        
        colors = {
            'info': 'blue',
            'warning': 'yellow',
            'error': 'red', 
            'success': 'green',
            'critical': 'red'
        }
        
        icon = icons.get(severity, '📢')
        color = colors.get(severity, 'white')
        
        print(f"{icon} {self._colorize(message, color)}")
    
    def print_metrics_table(self, metrics: Dict[str, Any]):
        """Print metrics in a formatted table (cloud-focused)"""
        if not metrics or metrics.get('error'):
            self.print_alert("error", f"Metrics error: {metrics.get('error', 'Unknown')}")
            return
        
        # Determine if this is cloud or local metrics
        source = metrics.get('source', 'unknown')
        is_cloud = source in ['gcp_cloud', 'simulated_cloud']
        
        if is_cloud:
            print(f"\n{self._colorize('☁️  CLOUD METRICS (' + source.upper() + ')', 'blue')}")
        else:
            print(f"\n{self._colorize('📊 SYSTEM METRICS', 'blue')}")
        
        print("=" * 60)
        
        if is_cloud:
            # Cloud-specific metrics display
            metric_items = [
                ("Timestamp", metrics.get('timestamp', 'Unknown')),
                ("Data Source", source.replace('_', ' ').title()),
                ("Project ID", metrics.get('project_id', 'Unknown')),
                ("CPU Average", f"{metrics.get('cpu_percent', 0):.1f}%"),
                ("CPU Maximum", f"{metrics.get('cpu_max', 0):.1f}%"),
                ("Network Traffic", f"{metrics.get('network_bytes_total', 0):,} bytes"),
                ("Data Points", str(metrics.get('data_points', 0))),
                ("Instances Monitored", str(metrics.get('instances_monitored', 0)))
            ]
        else:
            # Local system metrics display  
            metric_items = [
                ("Timestamp", metrics.get('timestamp', 'Unknown')),
                ("CPU Usage", f"{metrics.get('cpu_percent', 0):.1f}%"),
                ("Memory Usage", f"{metrics.get('memory_percent', 0):.1f}%"),
                ("Disk Usage", f"{metrics.get('disk_percent', 0):.1f}%"),
                ("Network Sent", f"{metrics.get('network_bytes_sent', 0):,} bytes"),
                ("Network Received", f"{metrics.get('network_bytes_recv', 0):,} bytes"),
                ("Active Processes", str(metrics.get('processes', 0)))
            ]
        
        for key, value in metric_items:
            print(f"{key:20}: {value}")
        
        print("=" * 60)
    
    def print_detection_results(self, results: Dict[str, Any]):
        """Print threat detection results"""
        print(f"\n🔍 {self._colorize('THREAT DETECTION RESULTS', 'bold')}")
        print("-" * 50)
        
        if results.get('success'):
            total = results.get('total_samples', 0)
            anomalies = results.get('anomalies_detected', 0)
            percentage = results.get('anomaly_percentage', 0)
            
            print(f"   📊 Total Samples: {total:,}")
            print(f"   🚨 Anomalies Found: {anomalies}")
            print(f"   📈 Anomaly Rate: {percentage:.2f}%")
            
            if anomalies > 0:
                self.print_alert("warning", f"Detected {anomalies} potential threats!")
            else:
                self.print_alert("success", "No threats detected - system is secure")
        else:
            error = results.get('error', 'Unknown error')
            self.print_alert("error", f"Detection failed: {error}")
    
    def print_summary(self, summary: Dict[str, Any]):
        """Print final summary"""
        print(f"\n🎉 {self._colorize('DEMO SUMMARY', 'bold')}")
        print("=" * 50)
        
        for key, value in summary.items():
            if isinstance(value, dict):
                print(f"📋 {key.replace('_', ' ').title()}:")
                for sub_key, sub_value in value.items():
                    print(f"   • {sub_key.replace('_', ' ').title()}: {sub_value}")
            else:
                print(f"✅ {key.replace('_', ' ').title()}: {value}")
    
    def print_cleanup_status(self, message: str):
        """Print cleanup status"""
        print(f"\n🧹 {message}")
        print("-" * 50)
    
    def wait_with_countdown(self, seconds: int, message: str = "Waiting"):
        """Wait with countdown display"""
        for i in range(seconds, 0, -1):
            print(f"\r{message}... {i}s", end='', flush=True)
            time.sleep(1)
        print(f"\r{message}... Done!   ")
    
    def clear_line(self):
        """Clear current console line"""
        print('\r' + ' ' * 80 + '\r', end='', flush=True)
