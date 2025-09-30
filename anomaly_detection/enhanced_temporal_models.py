#!/usr/bin/env python3
"""
Enhanced Temporal Anomaly Detection Models
Advanced ML models for improved threat detection accuracy in cloud environments

Objective 1: To improve threat detection accuracy in cloud environments
Objective 2: To design and implement a temporal anomaly detection model

This module provides:
- Multiple ML algorithms for ensemble detection
- Advanced temporal feature engineering
- Statistical anomaly detection
- Model performance evaluation and optimization
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.svm import OneClassSVM
from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.decomposition import PCA
from sklearn.cluster import DBSCAN
from sklearn.metrics import classification_report, confusion_matrix
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class EnhancedTemporalAnomalyDetector:
    """
    Advanced temporal anomaly detection system with multiple ML algorithms
    and sophisticated temporal feature engineering for improved accuracy
    """
    
    def __init__(self, contamination=0.1, random_state=42, use_ensemble=True):
        """
        Initialize enhanced temporal anomaly detector
        
        Args:
            contamination: Expected proportion of outliers (0.1 = 10%)
            random_state: Random seed for reproducibility
            use_ensemble: Whether to use ensemble of multiple algorithms
        """
        self.contamination = contamination
        self.random_state = random_state
        self.use_ensemble = use_ensemble
        
        # Initialize multiple detection algorithms
        self.isolation_forest = IsolationForest(
            contamination=contamination,
            random_state=random_state,
            n_estimators=200,  # Increased for better accuracy
            max_samples='auto'
        )
        
        self.one_class_svm = OneClassSVM(
            gamma='scale',
            nu=contamination
        )
        
        self.dbscan = DBSCAN(
            eps=0.3,
            min_samples=5
        )
        
        # Scalers for different algorithms
        self.scaler_if = RobustScaler()  # Robust to outliers
        self.scaler_svm = StandardScaler()
        self.scaler_dbscan = StandardScaler()
        
        # PCA for dimensionality reduction
        self.pca = PCA(n_components=0.95)  # Retain 95% variance
        
        # Model state
        self.is_fitted = False
        self.feature_importance = {}
        self.temporal_patterns = {}
        
        print("🤖 Enhanced Temporal Anomaly Detector initialized")
        print(f"   🎯 Target contamination: {contamination*100:.1f}%")
        print(f"   🔧 Ensemble mode: {'Enabled' if use_ensemble else 'Disabled'}")
    
    def create_advanced_temporal_features(self, data):
        """
        Create sophisticated temporal features for improved detection accuracy
        
        Args:
            data: DataFrame with timestamp and metrics
            
        Returns:
            DataFrame with enhanced temporal features
        """
        print("🔧 Creating advanced temporal features...")
        
        data = data.copy()
        data['timestamp'] = pd.to_datetime(data['timestamp'])
        
        # Basic temporal features
        data['hour'] = data['timestamp'].dt.hour
        data['day_of_week'] = data['timestamp'].dt.dayofweek
        data['month'] = data['timestamp'].dt.month
        data['day_of_month'] = data['timestamp'].dt.day
        data['is_weekend'] = data['day_of_week'].isin([5, 6]).astype(int)
        data['is_business_hours'] = ((data['hour'] >= 9) & (data['hour'] <= 17)).astype(int)
        data['is_night'] = ((data['hour'] >= 23) | (data['hour'] <= 5)).astype(int)
        
        # Seasonal patterns
        data['hour_sin'] = np.sin(2 * np.pi * data['hour'] / 24)
        data['hour_cos'] = np.cos(2 * np.pi * data['hour'] / 24)
        data['day_sin'] = np.sin(2 * np.pi * data['day_of_week'] / 7)
        data['day_cos'] = np.cos(2 * np.pi * data['day_of_week'] / 7)
        
        # Identify numeric columns for rolling features
        numeric_cols = data.select_dtypes(include=[np.number]).columns
        base_metrics = ['cpu_usage', 'network_traffic', 'login_attempts', 'memory_usage', 'disk_io']
        available_metrics = [col for col in base_metrics if col in numeric_cols]
        
        # Advanced rolling window features
        window_sizes = [5, 10, 20, 50]  # Multiple time windows
        
        for col in available_metrics:
            if col in data.columns:
                for window in window_sizes:
                    # Rolling statistics
                    data[f'{col}_rolling_mean_{window}'] = data[col].rolling(window=window, min_periods=1).mean()
                    data[f'{col}_rolling_std_{window}'] = data[col].rolling(window=window, min_periods=1).std()
                    data[f'{col}_rolling_max_{window}'] = data[col].rolling(window=window, min_periods=1).max()
                    data[f'{col}_rolling_min_{window}'] = data[col].rolling(window=window, min_periods=1).min()
                    
                    # Rolling percentiles
                    data[f'{col}_rolling_q75_{window}'] = data[col].rolling(window=window, min_periods=1).quantile(0.75)
                    data[f'{col}_rolling_q25_{window}'] = data[col].rolling(window=window, min_periods=1).quantile(0.25)
                    
                # Change detection features
                data[f'{col}_diff'] = data[col].diff()
                data[f'{col}_pct_change'] = data[col].pct_change()
                data[f'{col}_zscore'] = stats.zscore(data[col].fillna(data[col].mean()))
                
                # Lag features
                for lag in [1, 2, 3, 5]:
                    data[f'{col}_lag_{lag}'] = data[col].shift(lag)
        
        # Interaction features
        if 'cpu_usage' in data.columns and 'network_traffic' in data.columns:
            data['cpu_network_interaction'] = data['cpu_usage'] * data['network_traffic']
            data['cpu_network_ratio'] = data['cpu_usage'] / (data['network_traffic'] + 1e-8)
        
        if 'login_attempts' in data.columns and 'is_business_hours' in data.columns:
            data['login_business_hours_interaction'] = data['login_attempts'] * data['is_business_hours']
        
        # Statistical features
        for col in available_metrics:
            if col in data.columns:
                # Running statistics
                data[f'{col}_cumsum'] = data[col].cumsum()
                data[f'{col}_cummean'] = data[col].expanding().mean()
                data[f'{col}_cumstd'] = data[col].expanding().std()
        
        # Fill NaN values
        data = data.fillna(method='bfill').fillna(method='ffill').fillna(0)
        
        print(f"   ✅ Created {len(data.columns)} features from temporal analysis")
        return data
    
    def detect_statistical_anomalies(self, data, features):
        """
        Statistical anomaly detection using multiple statistical methods
        
        Args:
            data: Original data DataFrame
            features: Feature matrix for detection
            
        Returns:
            Dictionary with statistical anomaly scores
        """
        anomaly_scores = {}
        
        # Z-score based detection
        z_scores = np.abs(stats.zscore(features, axis=0, nan_policy='omit'))
        anomaly_scores['zscore'] = np.mean(z_scores, axis=1)
        
        # IQR based detection
        Q1 = np.percentile(features, 25, axis=0)
        Q3 = np.percentile(features, 75, axis=0)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        iqr_anomalies = np.any((features < lower_bound) | (features > upper_bound), axis=1)
        anomaly_scores['iqr'] = iqr_anomalies.astype(float)
        
        # Modified Z-score (using median)
        median = np.median(features, axis=0)
        mad = np.median(np.abs(features - median), axis=0)
        modified_z_scores = 0.6745 * (features - median) / (mad + 1e-8)
        anomaly_scores['modified_zscore'] = np.mean(np.abs(modified_z_scores), axis=1)
        
        return anomaly_scores
    
    def fit(self, data):
        """
        Fit the enhanced anomaly detection models
        
        Args:
            data: Training data DataFrame
            
        Returns:
            self
        """
        print("🧠 Training enhanced temporal anomaly detection models...")
        print(f"   📊 Training data shape: {data.shape}")
        
        # Create advanced temporal features
        enhanced_data = self.create_advanced_temporal_features(data)
        
        # Select features for training (exclude non-numeric and target columns)
        exclude_cols = ['timestamp', 'anomaly', 'anomaly_score', 'attack_type', 'instance']
        feature_cols = [col for col in enhanced_data.columns 
                       if col not in exclude_cols and enhanced_data[col].dtype in [np.float64, np.int64]]
        
        self.feature_columns = feature_cols
        features = enhanced_data[feature_cols].values
        
        print(f"   🎯 Selected {len(feature_cols)} features for training")
        
        # Handle missing values
        features = np.nan_to_num(features, nan=0.0, posinf=1e6, neginf=-1e6)
        
        # Apply PCA for dimensionality reduction
        features_pca = self.pca.fit_transform(features)
        print(f"   📉 PCA reduced dimensions: {features.shape[1]} → {features_pca.shape[1]}")
        
        # Train Isolation Forest
        features_if = self.scaler_if.fit_transform(features_pca)
        self.isolation_forest.fit(features_if)
        print("   ✅ Isolation Forest trained")
        
        # Train One-Class SVM
        features_svm = self.scaler_svm.fit_transform(features_pca)
        self.one_class_svm.fit(features_svm)
        print("   ✅ One-Class SVM trained")
        
        # Train DBSCAN (unsupervised clustering)
        features_dbscan = self.scaler_dbscan.fit_transform(features_pca)
        self.dbscan.fit(features_dbscan)
        print("   ✅ DBSCAN clustering trained")
        
        # Store training statistics for analysis
        self.training_stats = {
            'n_samples': len(data),
            'n_features': len(feature_cols),
            'n_pca_components': features_pca.shape[1],
            'feature_variance_explained': self.pca.explained_variance_ratio_.sum()
        }
        
        self.is_fitted = True
        print(f"   🎉 Training completed successfully!")
        print(f"   📈 PCA variance explained: {self.training_stats['feature_variance_explained']:.3f}")
        
        return self
    
    def predict(self, data):
        """
        Predict anomalies using ensemble of trained models
        
        Args:
            data: Data to predict on
            
        Returns:
            DataFrame with anomaly predictions and scores
        """
        if not self.is_fitted:
            raise ValueError("Models must be fitted before prediction")
        
        print("🔍 Detecting anomalies with enhanced models...")
        
        # Create temporal features
        enhanced_data = self.create_advanced_temporal_features(data)
        
        # Prepare features
        features = enhanced_data[self.feature_columns].values
        features = np.nan_to_num(features, nan=0.0, posinf=1e6, neginf=-1e6)
        features_pca = self.pca.transform(features)
        
        # Get predictions from each model
        anomaly_scores = {}
        
        # Isolation Forest
        features_if = self.scaler_if.transform(features_pca)
        if_predictions = self.isolation_forest.predict(features_if)
        if_scores = self.isolation_forest.decision_function(features_if)
        anomaly_scores['isolation_forest'] = if_scores
        
        # One-Class SVM
        features_svm = self.scaler_svm.transform(features_pca)
        svm_predictions = self.one_class_svm.predict(features_svm)
        svm_scores = self.one_class_svm.decision_function(features_svm)
        anomaly_scores['one_class_svm'] = svm_scores
        
        # DBSCAN clustering (outliers have label -1)
        features_dbscan = self.scaler_dbscan.transform(features_pca)
        dbscan_labels = self.dbscan.fit_predict(features_dbscan)
        dbscan_predictions = (dbscan_labels == -1).astype(int) * 2 - 1  # Convert to -1/1 format
        anomaly_scores['dbscan'] = dbscan_predictions.astype(float)
        
        # Statistical anomaly detection
        stat_scores = self.detect_statistical_anomalies(enhanced_data, features_pca)
        anomaly_scores.update(stat_scores)
        
        # Ensemble scoring
        if self.use_ensemble:
            # Weighted ensemble of all methods
            weights = {
                'isolation_forest': 0.3,
                'one_class_svm': 0.25,
                'dbscan': 0.2,
                'zscore': 0.15,
                'modified_zscore': 0.1
            }
            
            # Normalize scores to [0, 1] range
            normalized_scores = {}
            for method, scores in anomaly_scores.items():
                if method in weights:
                    scores_norm = (scores - scores.min()) / (scores.max() - scores.min() + 1e-8)
                    normalized_scores[method] = scores_norm
            
            # Calculate ensemble score
            ensemble_score = np.zeros(len(features_pca))
            for method, weight in weights.items():
                if method in normalized_scores:
                    ensemble_score += weight * normalized_scores[method]
            
            # Determine anomalies based on ensemble score threshold
            threshold = np.percentile(ensemble_score, (1 - self.contamination) * 100)
            ensemble_predictions = (ensemble_score > threshold).astype(int) * 2 - 1
            
            enhanced_data['anomaly'] = ensemble_predictions
            enhanced_data['anomaly_score'] = ensemble_score
            enhanced_data['anomaly_confidence'] = (ensemble_score - threshold) / (ensemble_score.max() - threshold + 1e-8)
            
        else:
            # Use only Isolation Forest
            enhanced_data['anomaly'] = if_predictions
            enhanced_data['anomaly_score'] = if_scores
            enhanced_data['anomaly_confidence'] = (if_scores - if_scores.min()) / (if_scores.max() - if_scores.min() + 1e-8)
        
        # Add individual model scores for analysis
        for method, scores in anomaly_scores.items():
            enhanced_data[f'{method}_score'] = scores
        
        # Temporal anomaly analysis
        enhanced_data = self._analyze_temporal_patterns(enhanced_data)
        
        anomalies_detected = (enhanced_data['anomaly'] == -1).sum()
        print(f"   🚨 Detected {anomalies_detected} anomalies ({anomalies_detected/len(enhanced_data)*100:.2f}%)")
        
        return enhanced_data
    
    def _analyze_temporal_patterns(self, data):
        """
        Analyze temporal patterns in detected anomalies
        
        Args:
            data: DataFrame with anomaly predictions
            
        Returns:
            DataFrame with temporal pattern analysis
        """
        anomalies = data[data['anomaly'] == -1].copy()
        
        if len(anomalies) > 0:
            # Temporal pattern analysis
            data['is_off_hours_anomaly'] = ((data['anomaly'] == -1) & (data['is_business_hours'] == 0)).astype(int)
            data['is_weekend_anomaly'] = ((data['anomaly'] == -1) & (data['is_weekend'] == 1)).astype(int)
            data['is_night_anomaly'] = ((data['anomaly'] == -1) & (data['is_night'] == 1)).astype(int)
            
            # Store temporal patterns for reporting
            self.temporal_patterns = {
                'total_anomalies': len(anomalies),
                'off_hours_anomalies': data['is_off_hours_anomaly'].sum(),
                'weekend_anomalies': data['is_weekend_anomaly'].sum(),
                'night_anomalies': data['is_night_anomaly'].sum(),
                'business_hours_anomalies': len(anomalies) - data['is_off_hours_anomaly'].sum()
            }
        
        return data
    
    def fit_predict(self, data):
        """
        Fit models and predict anomalies in one step
        
        Args:
            data: Training and prediction data
            
        Returns:
            DataFrame with anomaly predictions
        """
        return self.fit(data).predict(data)
    
    def evaluate_performance(self, y_true, y_pred):
        """
        Evaluate model performance with ground truth
        
        Args:
            y_true: True anomaly labels
            y_pred: Predicted anomaly labels
            
        Returns:
            Dictionary with performance metrics
        """
        # Convert to binary (anomaly=1, normal=0)
        y_true_binary = (y_true == -1).astype(int)
        y_pred_binary = (y_pred == -1).astype(int)
        
        from sklearn.metrics import precision_score, recall_score, f1_score, accuracy_score
        
        metrics = {
            'accuracy': accuracy_score(y_true_binary, y_pred_binary),
            'precision': precision_score(y_true_binary, y_pred_binary, zero_division=0),
            'recall': recall_score(y_true_binary, y_pred_binary, zero_division=0),
            'f1_score': f1_score(y_true_binary, y_pred_binary, zero_division=0),
            'false_positive_rate': np.sum((y_pred_binary == 1) & (y_true_binary == 0)) / np.sum(y_true_binary == 0),
            'detection_rate': np.sum((y_pred_binary == 1) & (y_true_binary == 1)) / np.sum(y_true_binary == 1)
        }
        
        return metrics
    
    def get_feature_importance(self):
        """
        Get feature importance analysis
        
        Returns:
            Dictionary with feature importance information
        """
        if not self.is_fitted:
            return {}
        
        # Get PCA component importance
        pca_components = self.pca.components_
        feature_importance = np.abs(pca_components).mean(axis=0)
        
        importance_dict = dict(zip(self.feature_columns, feature_importance))
        
        # Sort by importance
        sorted_importance = dict(sorted(importance_dict.items(), key=lambda x: x[1], reverse=True))
        
        return {
            'feature_importance': sorted_importance,
            'top_features': list(sorted_importance.keys())[:10],
            'pca_explained_variance_ratio': self.pca.explained_variance_ratio_,
            'temporal_patterns': self.temporal_patterns
        }
    
    def generate_detection_report(self, data_with_predictions):
        """
        Generate comprehensive detection report
        
        Args:
            data_with_predictions: DataFrame with anomaly predictions
            
        Returns:
            Dictionary with detailed analysis
        """
        anomalies = data_with_predictions[data_with_predictions['anomaly'] == -1]
        
        report = {
            'detection_summary': {
                'total_data_points': len(data_with_predictions),
                'anomalies_detected': len(anomalies),
                'anomaly_rate': len(anomalies) / len(data_with_predictions) * 100,
                'avg_anomaly_score': anomalies['anomaly_score'].mean() if len(anomalies) > 0 else 0,
                'max_anomaly_score': anomalies['anomaly_score'].max() if len(anomalies) > 0 else 0
            },
            'temporal_analysis': self.temporal_patterns,
            'feature_importance': self.get_feature_importance(),
            'model_performance': self.training_stats
        }
        
        return report

# Example usage and testing
if __name__ == "__main__":
    # Test the enhanced detector
    print("🧪 Testing Enhanced Temporal Anomaly Detector...")
    
    # Generate sample data
    np.random.seed(42)
    n_samples = 1000
    timestamps = pd.date_range('2024-01-01', periods=n_samples, freq='H')
    
    sample_data = pd.DataFrame({
        'timestamp': timestamps,
        'cpu_usage': np.random.normal(0.4, 0.15, n_samples),
        'network_traffic': np.random.normal(0.3, 0.1, n_samples),
        'login_attempts': np.random.poisson(3, n_samples),
        'memory_usage': np.random.normal(0.5, 0.2, n_samples),
        'disk_io': np.random.normal(0.3, 0.1, n_samples)
    })
    
    # Inject some anomalies
    anomaly_indices = np.random.choice(n_samples, size=50, replace=False)
    sample_data.loc[anomaly_indices, 'cpu_usage'] *= 2.5
    sample_data.loc[anomaly_indices, 'network_traffic'] *= 3.0
    
    # Test the detector
    detector = EnhancedTemporalAnomalyDetector(contamination=0.05, use_ensemble=True)
    results = detector.fit_predict(sample_data)
    
    # Generate report
    report = detector.generate_detection_report(results)
    
    print("\n📊 Detection Results:")
    print(f"   Total anomalies detected: {report['detection_summary']['anomalies_detected']}")
    print(f"   Anomaly rate: {report['detection_summary']['anomaly_rate']:.2f}%")
    print(f"   Average anomaly score: {report['detection_summary']['avg_anomaly_score']:.4f}")
    
    print("\n🕒 Temporal Patterns:")
    for pattern, count in report['temporal_analysis'].items():
        print(f"   {pattern}: {count}")
    
    print("\n🎯 Top Important Features:")
    for i, feature in enumerate(report['feature_importance']['top_features'][:5]):
        importance = report['feature_importance']['feature_importance'][feature]
        print(f"   {i+1}. {feature}: {importance:.4f}")
    
    print("\n✅ Enhanced Temporal Anomaly Detector test completed!")
