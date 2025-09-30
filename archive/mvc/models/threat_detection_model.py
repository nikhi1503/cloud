"""
Threat Detection Model
Handles threat detection logic and anomaly processing
"""

import numpy as np
import pandas as pd
import time
from typing import Dict, List, Any, Tuple
from datetime import datetime

class ThreatDetectionModel:
    """Model for threat detection and anomaly analysis"""
    
    def __init__(self, contamination: float = 0.1):
        self.contamination = contamination
        self.detector = None
        self.is_trained = False
        self.last_training_time = None
        self.detection_results = []
    
    def initialize_detector(self) -> bool:
        """Initialize the anomaly detection model"""
        try:
            from sklearn.ensemble import IsolationForest
            from sklearn.preprocessing import StandardScaler
            
            self.detector = IsolationForest(
                contamination=self.contamination,
                random_state=42,
                n_estimators=100
            )
            self.scaler = StandardScaler()
            return True
        except ImportError:
            print("⚠️ sklearn not available, using simplified detection")
            return False
    
    def generate_training_data(self, num_samples: int = 1000) -> np.ndarray:
        """Generate synthetic training data"""
        np.random.seed(42)
        
        # Normal network traffic patterns
        normal_data = np.random.normal(0, 1, (int(num_samples * 0.9), 5))
        
        # Anomalous patterns (outliers)
        anomaly_data = np.random.normal(3, 2, (int(num_samples * 0.1), 5))
        
        # Combine data
        data = np.vstack([normal_data, anomaly_data])
        np.random.shuffle(data)
        
        return data
    
    def train_model(self, data: np.ndarray = None) -> Dict[str, Any]:
        """Train the threat detection model"""
        if data is None:
            data = self.generate_training_data()
        
        if self.detector is None:
            if not self.initialize_detector():
                return {'success': False, 'error': 'Failed to initialize detector'}
        
        try:
            # Scale the data
            scaled_data = self.scaler.fit_transform(data)
            
            # Train the model
            start_time = time.time()
            self.detector.fit(scaled_data)
            training_time = time.time() - start_time
            
            self.is_trained = True
            self.last_training_time = datetime.now()
            
            return {
                'success': True,
                'training_time': training_time,
                'samples_trained': len(data),
                'contamination': self.contamination
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def detect_anomalies(self, data: np.ndarray) -> Dict[str, Any]:
        """Detect anomalies in the given data"""
        if not self.is_trained:
            train_result = self.train_model()
            if not train_result['success']:
                return {'success': False, 'error': 'Model training failed'}
        
        try:
            # Scale the input data
            scaled_data = self.scaler.transform(data)
            
            # Predict anomalies
            predictions = self.detector.predict(scaled_data)
            anomaly_scores = self.detector.decision_function(scaled_data)
            
            # Convert predictions (-1 for anomaly, 1 for normal)
            anomalies = predictions == -1
            
            result = {
                'success': True,
                'total_samples': len(data),
                'anomalies_detected': np.sum(anomalies),
                'anomaly_percentage': (np.sum(anomalies) / len(data)) * 100,
                'anomaly_indices': np.where(anomalies)[0].tolist(),
                'anomaly_scores': anomaly_scores.tolist(),
                'detection_timestamp': datetime.now().isoformat()
            }
            
            self.detection_results.append(result)
            return result
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_detection_summary(self) -> Dict[str, Any]:
        """Get summary of all detection results"""
        if not self.detection_results:
            return {'total_detections': 0, 'summary': 'No detections performed yet'}
        
        total_samples = sum(r['total_samples'] for r in self.detection_results)
        total_anomalies = sum(r['anomalies_detected'] for r in self.detection_results)
        
        return {
            'total_detections': len(self.detection_results),
            'total_samples_processed': total_samples,
            'total_anomalies_found': total_anomalies,
            'overall_anomaly_rate': (total_anomalies / total_samples * 100) if total_samples > 0 else 0,
            'model_trained': self.is_trained,
            'last_training': self.last_training_time.isoformat() if self.last_training_time else None
        }
