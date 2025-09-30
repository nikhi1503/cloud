"""
System Configuration Model
Handles all system configuration and initialization
"""

import json
import os
from datetime import datetime
from typing import Dict, Any

class SystemConfigModel:
    """Model for system configuration and settings"""
    
    def __init__(self):
        self.project_id = "mimetic-asset-462914-d9"
        self.demo_config = self._load_demo_config()
        self.system_settings = self._load_system_settings()
    
    def _load_demo_config(self) -> Dict[str, Any]:
        """Load demo configuration"""
        return {
            'project_name': 'Enhancing Threat Detection in Cloud Environments Through Temporal Anomaly Modeling',
            'demo_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'objectives': [
                'Improve threat detection accuracy in cloud environments',
                'Design and implement temporal anomaly detection model', 
                'Develop real-time monitoring system',
                'Evaluate scalability and performance'
            ],
            'services': {
                'login_app_port': 5002,
                'dashboard_port': 8051,
                'monitoring_enabled': True
            }
        }
    
    def _load_system_settings(self) -> Dict[str, Any]:
        """Load system settings"""
        return {
            'cpu_stress': {
                'target_cpu': 98,
                'duration_minutes': 3,
                'alert_threshold': 80
            },
            'security': {
                'max_attempts': 5,
                'time_window_minutes': 5,
                'business_hours': {'start': 9, 'end': 17},
                'default_location': 'Bangalore, India',
                'timezone': 'Asia/Kolkata'
            },
            'monitoring': {
                'processing_interval': 2.0,
                'batch_size': 50,
                'max_workers': 4,
                'websocket_enabled': True
            }
        }
    
    def get_project_info(self) -> Dict[str, Any]:
        """Get project information"""
        return {
            'id': self.project_id,
            'name': self.demo_config['project_name'],
            'date': self.demo_config['demo_date'],
            'objectives': self.demo_config['objectives']
        }
    
    def get_service_config(self, service_name: str) -> Dict[str, Any]:
        """Get configuration for specific service"""
        return self.demo_config.get('services', {}).get(service_name, {})
    
    def get_system_setting(self, category: str) -> Dict[str, Any]:
        """Get system settings by category"""
        return self.system_settings.get(category, {})
