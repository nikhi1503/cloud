#!/usr/bin/env python3
"""
Performance Evaluation and Scalability Assessment Framework
Comprehensive evaluation system for threat detection performance and scalability

Objective 4: To evaluate the scalability and performance

This module provides:
- Performance benchmarking and evaluation
- Scalability testing under various loads
- Comparative analysis of different algorithms
- Detailed performance reporting and visualization
"""

import time
import psutil
import threading
import multiprocessing
import concurrent.futures
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import json
import os
import sys
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict
import tracemalloc
import cProfile
import pstats
from memory_profiler import profile
import warnings
warnings.filterwarnings('ignore')

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from anomaly_detection.enhanced_temporal_models import EnhancedTemporalAnomalyDetector
from anomaly_detection.model import detect_anomalies
from monitoring.enhanced_realtime_monitor import EnhancedRealTimeMonitor

@dataclass
class BenchmarkResult:
    """Structured benchmark result"""
    algorithm_name: str
    dataset_size: int
    processing_time_seconds: float
    memory_usage_mb: float
    cpu_usage_percent: float
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    false_positive_rate: float
    detection_rate: float
    throughput_points_per_second: float
    latency_ms: float

@dataclass
class ScalabilityResult:
    """Scalability test result"""
    concurrent_users: int
    data_points_per_second: int
    response_time_ms: float
    cpu_utilization: float
    memory_utilization_mb: float
    success_rate: float
    error_rate: float
    max_latency_ms: float
    min_latency_ms: float
    avg_latency_ms: float

class PerformanceEvaluator:
    """
    Comprehensive performance evaluation and scalability testing framework
    """
    
    def __init__(self, output_dir="evaluation_results"):
        """
        Initialize performance evaluator
        
        Args:
            output_dir: Directory to save evaluation results
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # Initialize components for testing
        self.enhanced_detector = EnhancedTemporalAnomalyDetector(use_ensemble=True)
        self.basic_detector = None  # Will use simple anomaly detection function
        
        # Results storage
        self.benchmark_results = []
        self.scalability_results = []
        
        print("📊 Performance Evaluation Framework initialized")
        print(f"   📁 Results directory: {output_dir}")
    
    def generate_test_dataset(self, size: int, anomaly_rate: float = 0.1) -> pd.DataFrame:
        """
        Generate synthetic test dataset with known anomalies
        
        Args:
            size: Number of data points to generate
            anomaly_rate: Proportion of anomalies to inject
            
        Returns:
            DataFrame with synthetic data and ground truth labels
        """
        print(f"🔧 Generating test dataset: {size:,} points, {anomaly_rate*100:.1f}% anomalies")
        
        # Generate timestamps
        start_time = datetime.now() - timedelta(hours=size//60)  # Assume 1 point per minute
        timestamps = [start_time + timedelta(minutes=i) for i in range(size)]
        
        # Generate base metrics with realistic patterns
        data = []
        for i, timestamp in enumerate(timestamps):
            hour = timestamp.hour
            day_of_week = timestamp.weekday()
            
            # Business hours pattern
            if 9 <= hour <= 17 and day_of_week < 5:
                base_cpu = np.random.normal(0.6, 0.15)
                base_network = np.random.normal(0.5, 0.1)
                base_logins = np.random.poisson(8)
            else:
                base_cpu = np.random.normal(0.3, 0.1)
                base_network = np.random.normal(0.2, 0.05)
                base_logins = np.random.poisson(2)
            
            data_point = {
                'timestamp': timestamp,
                'cpu_usage': max(0, min(1, base_cpu)),
                'network_traffic': max(0, base_network),
                'login_attempts': max(0, base_logins),
                'memory_usage': np.random.uniform(0.3, 0.8),
                'disk_io': np.random.uniform(0.1, 0.6),
                'response_time_ms': np.random.exponential(200),
                'error_rate': np.random.exponential(0.02),
                'is_anomaly': False  # Ground truth
            }
            data.append(data_point)
        
        df = pd.DataFrame(data)
        
        # Inject anomalies
        num_anomalies = int(size * anomaly_rate)
        anomaly_indices = np.random.choice(size, size=num_anomalies, replace=False)
        
        for idx in anomaly_indices:
            attack_type = np.random.choice(['ddos', 'brute_force', 'resource_exhaustion'])
            
            if attack_type == 'ddos':
                df.loc[idx, 'network_traffic'] *= np.random.uniform(3, 8)
                df.loc[idx, 'cpu_usage'] = min(1.0, df.loc[idx, 'cpu_usage'] * np.random.uniform(1.5, 2.5))
                df.loc[idx, 'response_time_ms'] *= np.random.uniform(3, 10)
            elif attack_type == 'brute_force':
                df.loc[idx, 'login_attempts'] += np.random.randint(50, 200)
                df.loc[idx, 'error_rate'] *= np.random.uniform(10, 50)
            elif attack_type == 'resource_exhaustion':
                df.loc[idx, 'cpu_usage'] = min(1.0, df.loc[idx, 'cpu_usage'] + np.random.uniform(0.3, 0.6))
                df.loc[idx, 'memory_usage'] = min(1.0, df.loc[idx, 'memory_usage'] + np.random.uniform(0.2, 0.4))
            
            df.loc[idx, 'is_anomaly'] = True
            df.loc[idx, 'attack_type'] = attack_type
        
        print(f"   ✅ Generated {len(df):,} data points with {num_anomalies} anomalies")
        return df
    
    def benchmark_algorithm(self, algorithm_name: str, algorithm_func, test_data: pd.DataFrame) -> BenchmarkResult:
        """
        Benchmark a single anomaly detection algorithm
        
        Args:
            algorithm_name: Name of the algorithm
            algorithm_func: Function that takes data and returns predictions
            test_data: Test dataset with ground truth
            
        Returns:
            BenchmarkResult object
        """
        print(f"🚀 Benchmarking {algorithm_name}...")
        
        # Start monitoring
        tracemalloc.start()
        process = psutil.Process()
        start_memory = process.memory_info().rss / 1024 / 1024  # MB
        start_time = time.time()
        
        # Run algorithm
        try:
            if algorithm_name == "Enhanced Temporal Detector":
                # Use the enhanced detector
                results = algorithm_func.fit_predict(test_data)
                predictions = results['anomaly'].values
            else:
                # Use basic detector
                anomalies = algorithm_func(test_data)
                predictions = np.ones(len(test_data))
                if len(anomalies) > 0:
                    anomaly_indices = anomalies.index.tolist()
                    predictions[anomaly_indices] = -1
        except Exception as e:
            print(f"   ❌ Error in {algorithm_name}: {e}")
            return None
        
        # Calculate performance metrics
        end_time = time.time()
        processing_time = end_time - start_time
        
        # Memory usage
        current_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_usage = current_memory - start_memory
        
        # CPU usage (approximate)
        cpu_usage = psutil.cpu_percent(interval=0.1)
        
        # Calculate accuracy metrics
        ground_truth = (test_data['is_anomaly'] == True).astype(int) * 2 - 1  # Convert to -1/1
        predictions_binary = (predictions == -1).astype(int)
        ground_truth_binary = (ground_truth == -1).astype(int)
        
        # Performance metrics
        from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
        
        accuracy = accuracy_score(ground_truth_binary, predictions_binary)
        precision = precision_score(ground_truth_binary, predictions_binary, zero_division=0)
        recall = recall_score(ground_truth_binary, predictions_binary, zero_division=0)
        f1 = f1_score(ground_truth_binary, predictions_binary, zero_division=0)
        
        # False positive rate and detection rate
        true_negatives = np.sum((predictions_binary == 0) & (ground_truth_binary == 0))
        false_positives = np.sum((predictions_binary == 1) & (ground_truth_binary == 0))
        true_positives = np.sum((predictions_binary == 1) & (ground_truth_binary == 1))
        false_negatives = np.sum((predictions_binary == 0) & (ground_truth_binary == 1))
        
        fpr = false_positives / (false_positives + true_negatives) if (false_positives + true_negatives) > 0 else 0
        detection_rate = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
        
        # Throughput and latency
        throughput = len(test_data) / processing_time if processing_time > 0 else 0
        latency = (processing_time * 1000) / len(test_data) if len(test_data) > 0 else 0
        
        result = BenchmarkResult(
            algorithm_name=algorithm_name,
            dataset_size=len(test_data),
            processing_time_seconds=processing_time,
            memory_usage_mb=memory_usage,
            cpu_usage_percent=cpu_usage,
            accuracy=accuracy,
            precision=precision,
            recall=recall,
            f1_score=f1,
            false_positive_rate=fpr,
            detection_rate=detection_rate,
            throughput_points_per_second=throughput,
            latency_ms=latency
        )
        
        print(f"   ✅ {algorithm_name} completed:")
        print(f"      ⏱️ Processing time: {processing_time:.3f}s")
        print(f"      📊 Accuracy: {accuracy:.3f}")
        print(f"      🎯 F1-score: {f1:.3f}")
        print(f"      ⚡ Throughput: {throughput:.1f} points/sec")
        
        return result
    
    def run_comprehensive_benchmark(self, dataset_sizes: List[int] = None) -> List[BenchmarkResult]:
        """
        Run comprehensive benchmark across multiple algorithms and dataset sizes
        
        Args:
            dataset_sizes: List of dataset sizes to test
            
        Returns:
            List of benchmark results
        """
        if dataset_sizes is None:
            dataset_sizes = [1000, 5000, 10000, 25000]
        
        print("🏁 Starting Comprehensive Benchmark Suite")
        print("=" * 60)
        
        algorithms = [
            ("Enhanced Temporal Detector", self.enhanced_detector),
            ("Basic Isolation Forest", detect_anomalies)
        ]
        
        all_results = []
        
        for size in dataset_sizes:
            print(f"\n📊 Testing with dataset size: {size:,}")
            test_data = self.generate_test_dataset(size, anomaly_rate=0.1)
            
            for alg_name, alg_func in algorithms:
                result = self.benchmark_algorithm(alg_name, alg_func, test_data)
                if result:
                    all_results.append(result)
                    self.benchmark_results.append(result)
        
        return all_results
    
    def test_scalability(self, max_concurrent_users: int = 20, test_duration_seconds: int = 60) -> List[ScalabilityResult]:
        """
        Test system scalability under various load conditions
        
        Args:
            max_concurrent_users: Maximum number of concurrent users to simulate
            test_duration_seconds: Duration of each scalability test
            
        Returns:
            List of scalability results
        """
        print(f"📈 Starting Scalability Testing")
        print(f"   👥 Max concurrent users: {max_concurrent_users}")
        print(f"   ⏱️ Test duration: {test_duration_seconds}s per test")
        print("=" * 60)
        
        concurrent_levels = [1, 2, 5, 10, 15, max_concurrent_users]
        scalability_results = []
        
        for concurrent_users in concurrent_levels:
            print(f"\n🧪 Testing with {concurrent_users} concurrent users...")
            
            result = self.run_scalability_test(concurrent_users, test_duration_seconds)
            if result:
                scalability_results.append(result)
                self.scalability_results.append(result)
        
        return scalability_results
    
    def run_scalability_test(self, concurrent_users: int, duration_seconds: int) -> ScalabilityResult:
        """
        Run a single scalability test
        
        Args:
            concurrent_users: Number of concurrent users to simulate
            duration_seconds: Test duration
            
        Returns:
            ScalabilityResult object
        """
        # Shared data structures for collecting results
        results_queue = multiprocessing.Queue()
        
        # Start monitoring system resources
        monitor_queue = multiprocessing.Queue()
        monitor_process = multiprocessing.Process(
            target=self.monitor_system_resources,
            args=(monitor_queue, duration_seconds + 5)
        )
        monitor_process.start()
        
        # Create and start worker processes
        processes = []
        start_time = time.time()
        
        for i in range(concurrent_users):
            process = multiprocessing.Process(
                target=self.simulate_user_load,
                args=(i, results_queue, duration_seconds)
            )
            process.start()
            processes.append(process)
        
        # Wait for all processes to complete
        for process in processes:
            process.join()
        
        end_time = time.time()
        
        # Stop monitoring
        monitor_process.join(timeout=2)
        if monitor_process.is_alive():
            monitor_process.terminate()
        
        # Collect results
        individual_results = []
        while not results_queue.empty():
            individual_results.append(results_queue.get())
        
        # Collect monitoring data
        monitoring_data = []
        while not monitor_queue.empty():
            monitoring_data.append(monitor_queue.get())
        
        if not individual_results:
            print(f"   ❌ No results collected for {concurrent_users} users")
            return None
        
        # Calculate aggregate metrics
        response_times = [r['response_time_ms'] for r in individual_results]
        success_count = sum(1 for r in individual_results if r['success'])
        error_count = len(individual_results) - success_count
        
        avg_cpu = np.mean([m['cpu_percent'] for m in monitoring_data]) if monitoring_data else 0
        avg_memory = np.mean([m['memory_mb'] for m in monitoring_data]) if monitoring_data else 0
        max_memory = max([m['memory_mb'] for m in monitoring_data]) if monitoring_data else 0
        
        # Calculate data processing rate
        total_processed = sum(r['data_points_processed'] for r in individual_results)
        actual_duration = end_time - start_time
        data_points_per_second = total_processed / actual_duration if actual_duration > 0 else 0
        
        result = ScalabilityResult(
            concurrent_users=concurrent_users,
            data_points_per_second=int(data_points_per_second),
            response_time_ms=np.mean(response_times),
            cpu_utilization=avg_cpu,
            memory_utilization_mb=max_memory,
            success_rate=success_count / len(individual_results) * 100,
            error_rate=error_count / len(individual_results) * 100,
            max_latency_ms=max(response_times) if response_times else 0,
            min_latency_ms=min(response_times) if response_times else 0,
            avg_latency_ms=np.mean(response_times) if response_times else 0
        )
        
        print(f"   ✅ Completed scalability test:")
        print(f"      ⚡ Data rate: {data_points_per_second:.1f} points/sec")
        print(f"      🎯 Success rate: {result.success_rate:.1f}%")
        print(f"      ⏱️ Avg response time: {result.response_time_ms:.2f}ms")
        print(f"      🖥️ CPU utilization: {result.cpu_utilization:.1f}%")
        print(f"      💾 Memory utilization: {result.memory_utilization_mb:.1f}MB")
        
        return result
    
    def simulate_user_load(self, user_id: int, results_queue: multiprocessing.Queue, duration_seconds: int):
        """
        Simulate load from a single user
        
        Args:
            user_id: Unique user identifier
            results_queue: Queue to store results
            duration_seconds: Duration to simulate load
        """
        try:
            start_time = time.time()
            end_time = start_time + duration_seconds
            
            # Initialize detector for this user
            detector = EnhancedTemporalAnomalyDetector(contamination=0.1)
            
            data_points_processed = 0
            total_response_time = 0
            
            while time.time() < end_time:
                # Generate small batch of data
                batch_size = np.random.randint(5, 20)
                test_data = self.generate_test_dataset(batch_size, anomaly_rate=0.05)
                
                # Process data and measure response time
                process_start = time.time()
                
                try:
                    if data_points_processed == 0:
                        # First batch - train the detector
                        results = detector.fit_predict(test_data)
                    else:
                        # Subsequent batches - predict only
                        results = detector.predict(test_data)
                    
                    process_end = time.time()
                    response_time = (process_end - process_start) * 1000  # Convert to ms
                    
                    data_points_processed += len(test_data)
                    total_response_time += response_time
                    
                    # Random delay to simulate real user behavior
                    time.sleep(np.random.uniform(0.1, 0.5))
                    
                except Exception as e:
                    # Record error
                    results_queue.put({
                        'user_id': user_id,
                        'success': False,
                        'error': str(e),
                        'response_time_ms': 0,
                        'data_points_processed': 0
                    })
                    continue
            
            # Calculate average response time for this user
            avg_response_time = total_response_time / data_points_processed if data_points_processed > 0 else 0
            
            results_queue.put({
                'user_id': user_id,
                'success': True,
                'response_time_ms': avg_response_time,
                'data_points_processed': data_points_processed
            })
            
        except Exception as e:
            results_queue.put({
                'user_id': user_id,
                'success': False,
                'error': str(e),
                'response_time_ms': 0,
                'data_points_processed': 0
            })
    
    def monitor_system_resources(self, monitor_queue: multiprocessing.Queue, duration_seconds: int):
        """
        Monitor system resources during scalability testing
        
        Args:
            monitor_queue: Queue to store monitoring data
            duration_seconds: Duration to monitor
        """
        start_time = time.time()
        end_time = start_time + duration_seconds
        
        while time.time() < end_time:
            try:
                cpu_percent = psutil.cpu_percent(interval=1)
                memory_info = psutil.virtual_memory()
                memory_mb = memory_info.used / 1024 / 1024
                
                monitor_queue.put({
                    'timestamp': time.time(),
                    'cpu_percent': cpu_percent,
                    'memory_mb': memory_mb,
                    'memory_percent': memory_info.percent
                })
                
                time.sleep(0.5)  # Monitor every 0.5 seconds
                
            except Exception as e:
                print(f"Monitoring error: {e}")
                break
    
    def generate_performance_visualizations(self):
        """Generate comprehensive performance visualization charts"""
        print("📊 Generating performance visualizations...")
        
        # Set up the plotting style
        plt.style.use('seaborn-v0_8')
        fig = plt.figure(figsize=(20, 15))
        
        # 1. Benchmark Results Comparison
        if self.benchmark_results:
            # Group results by algorithm and dataset size
            benchmark_df = pd.DataFrame([asdict(r) for r in self.benchmark_results])
            
            # Accuracy comparison
            plt.subplot(3, 3, 1)
            sns.barplot(data=benchmark_df, x='dataset_size', y='accuracy', hue='algorithm_name')
            plt.title('Accuracy vs Dataset Size')
            plt.ylabel('Accuracy')
            plt.xticks(rotation=45)
            
            # Processing time comparison
            plt.subplot(3, 3, 2)
            sns.lineplot(data=benchmark_df, x='dataset_size', y='processing_time_seconds', hue='algorithm_name', marker='o')
            plt.title('Processing Time vs Dataset Size')
            plt.ylabel('Processing Time (seconds)')
            plt.yscale('log')
            
            # Memory usage comparison
            plt.subplot(3, 3, 3)
            sns.lineplot(data=benchmark_df, x='dataset_size', y='memory_usage_mb', hue='algorithm_name', marker='o')
            plt.title('Memory Usage vs Dataset Size')
            plt.ylabel('Memory Usage (MB)')
            
            # Throughput comparison
            plt.subplot(3, 3, 4)
            sns.barplot(data=benchmark_df, x='algorithm_name', y='throughput_points_per_second')
            plt.title('Throughput Comparison')
            plt.ylabel('Points per Second')
            plt.xticks(rotation=45)
            
            # F1-Score comparison
            plt.subplot(3, 3, 5)
            sns.barplot(data=benchmark_df, x='algorithm_name', y='f1_score')
            plt.title('F1-Score Comparison')
            plt.ylabel('F1-Score')
            plt.xticks(rotation=45)
            
            # False Positive Rate comparison
            plt.subplot(3, 3, 6)
            sns.barplot(data=benchmark_df, x='algorithm_name', y='false_positive_rate')
            plt.title('False Positive Rate Comparison')
            plt.ylabel('False Positive Rate')
            plt.xticks(rotation=45)
        
        # 2. Scalability Results
        if self.scalability_results:
            scalability_df = pd.DataFrame([asdict(r) for r in self.scalability_results])
            
            # Response time vs concurrent users
            plt.subplot(3, 3, 7)
            plt.plot(scalability_df['concurrent_users'], scalability_df['response_time_ms'], 'o-', linewidth=2, markersize=8)
            plt.title('Response Time vs Concurrent Users')
            plt.xlabel('Concurrent Users')
            plt.ylabel('Response Time (ms)')
            plt.grid(True, alpha=0.3)
            
            # Throughput vs concurrent users
            plt.subplot(3, 3, 8)
            plt.plot(scalability_df['concurrent_users'], scalability_df['data_points_per_second'], 's-', linewidth=2, markersize=8, color='green')
            plt.title('Throughput vs Concurrent Users')
            plt.xlabel('Concurrent Users')
            plt.ylabel('Data Points per Second')
            plt.grid(True, alpha=0.3)
            
            # Resource utilization
            plt.subplot(3, 3, 9)
            width = 0.35
            x = range(len(scalability_df))
            plt.bar([i - width/2 for i in x], scalability_df['cpu_utilization'], width, label='CPU %', alpha=0.8)
            plt.bar([i + width/2 for i in x], scalability_df['memory_utilization_mb']/10, width, label='Memory (MB/10)', alpha=0.8)
            plt.title('Resource Utilization vs Concurrent Users')
            plt.xlabel('Test Number')
            plt.ylabel('Utilization')
            plt.legend()
            plt.xticks(x, scalability_df['concurrent_users'])
        
        plt.tight_layout()
        
        # Save the visualization
        viz_file = os.path.join(self.output_dir, f'performance_evaluation_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png')
        plt.savefig(viz_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"   ✅ Visualizations saved to: {viz_file}")
        return viz_file
    
    def generate_comprehensive_report(self) -> Dict:
        """
        Generate comprehensive performance and scalability report
        
        Returns:
            Dictionary containing complete evaluation results
        """
        print("📋 Generating comprehensive evaluation report...")
        
        # Prepare benchmark summary
        benchmark_summary = {}
        if self.benchmark_results:
            benchmark_df = pd.DataFrame([asdict(r) for r in self.benchmark_results])
            
            # Group by algorithm for comparison
            for algorithm in benchmark_df['algorithm_name'].unique():
                alg_data = benchmark_df[benchmark_df['algorithm_name'] == algorithm]
                benchmark_summary[algorithm] = {
                    'avg_accuracy': alg_data['accuracy'].mean(),
                    'avg_f1_score': alg_data['f1_score'].mean(),
                    'avg_processing_time': alg_data['processing_time_seconds'].mean(),
                    'avg_memory_usage': alg_data['memory_usage_mb'].mean(),
                    'avg_throughput': alg_data['throughput_points_per_second'].mean(),
                    'avg_false_positive_rate': alg_data['false_positive_rate'].mean(),
                    'scalability_factor': alg_data['throughput_points_per_second'].max() / alg_data['throughput_points_per_second'].min()
                }
        
        # Prepare scalability summary
        scalability_summary = {}
        if self.scalability_results:
            scalability_df = pd.DataFrame([asdict(r) for r in self.scalability_results])
            scalability_summary = {
                'max_concurrent_users_tested': scalability_df['concurrent_users'].max(),
                'peak_throughput': scalability_df['data_points_per_second'].max(),
                'min_response_time': scalability_df['response_time_ms'].min(),
                'max_response_time': scalability_df['response_time_ms'].max(),
                'avg_success_rate': scalability_df['success_rate'].mean(),
                'peak_cpu_utilization': scalability_df['cpu_utilization'].max(),
                'peak_memory_utilization': scalability_df['memory_utilization_mb'].max(),
                'linear_scalability_coefficient': self.calculate_scalability_coefficient(scalability_df)
            }
        
        # Overall assessment
        overall_assessment = {
            'performance_grade': self.calculate_performance_grade(),
            'scalability_grade': self.calculate_scalability_grade(),
            'recommended_configuration': self.get_recommended_configuration(),
            'bottlenecks_identified': self.identify_bottlenecks(),
            'optimization_recommendations': self.get_optimization_recommendations()
        }
        
        # Complete report
        report = {
            'evaluation_timestamp': datetime.now().isoformat(),
            'system_specifications': {
                'cpu_count': multiprocessing.cpu_count(),
                'total_memory_gb': psutil.virtual_memory().total / (1024**3),
                'python_version': sys.version,
                'platform': sys.platform
            },
            'benchmark_results': [asdict(r) for r in self.benchmark_results],
            'scalability_results': [asdict(r) for r in self.scalability_results],
            'benchmark_summary': benchmark_summary,
            'scalability_summary': scalability_summary,
            'overall_assessment': overall_assessment
        }
        
        # Save report to file
        report_file = os.path.join(self.output_dir, f'evaluation_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json')
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        # Generate visualizations
        viz_file = self.generate_performance_visualizations()
        
        # Print summary
        print("\n📊 EVALUATION SUMMARY")
        print("=" * 60)
        
        if benchmark_summary:
            print("🎯 Algorithm Performance:")
            for alg, metrics in benchmark_summary.items():
                print(f"   {alg}:")
                print(f"      Accuracy: {metrics['avg_accuracy']:.3f}")
                print(f"      F1-Score: {metrics['avg_f1_score']:.3f}")
                print(f"      Throughput: {metrics['avg_throughput']:.1f} points/sec")
                print(f"      False Positive Rate: {metrics['avg_false_positive_rate']:.3f}")
        
        if scalability_summary:
            print(f"\n📈 Scalability Performance:")
            print(f"   Peak Throughput: {scalability_summary['peak_throughput']} points/sec")
            print(f"   Max Concurrent Users: {scalability_summary['max_concurrent_users_tested']}")
            print(f"   Average Success Rate: {scalability_summary['avg_success_rate']:.1f}%")
            print(f"   Peak Memory Usage: {scalability_summary['peak_memory_utilization']:.1f} MB")
        
        print(f"\n🏆 Overall Assessment:")
        print(f"   Performance Grade: {overall_assessment['performance_grade']}")
        print(f"   Scalability Grade: {overall_assessment['scalability_grade']}")
        
        print(f"\n📄 Full report saved to: {report_file}")
        print(f"📊 Visualizations saved to: {viz_file}")
        
        return report
    
    def calculate_scalability_coefficient(self, scalability_df: pd.DataFrame) -> float:
        """Calculate linear scalability coefficient"""
        if len(scalability_df) < 2:
            return 0.0
        
        # Linear regression to measure how well throughput scales with concurrent users
        from scipy import stats
        slope, _, r_value, _, _ = stats.linregress(
            scalability_df['concurrent_users'], 
            scalability_df['data_points_per_second']
        )
        return r_value  # R-squared indicates linear scalability
    
    def calculate_performance_grade(self) -> str:
        """Calculate overall performance grade"""
        if not self.benchmark_results:
            return "N/A"
        
        # Calculate average scores across all algorithms
        total_score = 0
        count = 0
        
        for result in self.benchmark_results:
            # Weighted scoring
            accuracy_score = result.accuracy * 30
            f1_score = result.f1_score * 25
            throughput_score = min(result.throughput_points_per_second / 100, 1) * 20  # Normalize to 0-1
            fpr_score = (1 - result.false_positive_rate) * 15  # Lower FPR is better
            efficiency_score = min(1000 / result.latency_ms, 1) * 10 if result.latency_ms > 0 else 0
            
            total_score += accuracy_score + f1_score + throughput_score + fpr_score + efficiency_score
            count += 1
        
        if count == 0:
            return "N/A"
        
        avg_score = total_score / count
        
        if avg_score >= 80:
            return "A - Excellent"
        elif avg_score >= 70:
            return "B - Good"
        elif avg_score >= 60:
            return "C - Satisfactory"
        elif avg_score >= 50:
            return "D - Needs Improvement"
        else:
            return "F - Poor"
    
    def calculate_scalability_grade(self) -> str:
        """Calculate scalability grade"""
        if not self.scalability_results:
            return "N/A"
        
        # Analyze scalability metrics
        scalability_df = pd.DataFrame([asdict(r) for r in self.scalability_results])
        
        # Key metrics for scalability assessment
        success_rate = scalability_df['success_rate'].mean()
        response_time_growth = scalability_df['response_time_ms'].max() / scalability_df['response_time_ms'].min()
        throughput_efficiency = scalability_df['data_points_per_second'].mean() / scalability_df['concurrent_users'].mean()
        
        # Scoring
        success_score = success_rate  # 0-100
        response_score = max(0, 100 - (response_time_growth - 1) * 20)  # Penalize response time growth
        throughput_score = min(throughput_efficiency, 100)
        
        overall_score = (success_score * 0.4 + response_score * 0.3 + throughput_score * 0.3)
        
        if overall_score >= 85:
            return "A - Highly Scalable"
        elif overall_score >= 75:
            return "B - Well Scalable"
        elif overall_score >= 65:
            return "C - Moderately Scalable"
        elif overall_score >= 50:
            return "D - Limited Scalability"
        else:
            return "F - Poor Scalability"
    
    def get_recommended_configuration(self) -> Dict:
        """Get recommended system configuration based on evaluation"""
        # Analysis of results to recommend optimal configuration
        recommendations = {
            'recommended_algorithm': 'Enhanced Temporal Detector',
            'optimal_batch_size': 50,
            'recommended_memory_gb': 8,
            'recommended_cpu_cores': 4,
            'max_concurrent_users': 10,
            'monitoring_interval_seconds': 1.0
        }
        
        # Adjust based on actual results
        if self.scalability_results:
            # Find the sweet spot for concurrent users (before performance degrades)
            scalability_df = pd.DataFrame([asdict(r) for r in self.scalability_results])
            optimal_users = scalability_df.loc[
                scalability_df['success_rate'] >= 95, 'concurrent_users'
            ].max()
            
            if pd.notna(optimal_users):
                recommendations['max_concurrent_users'] = int(optimal_users)
        
        return recommendations
    
    def identify_bottlenecks(self) -> List[str]:
        """Identify system bottlenecks based on evaluation results"""
        bottlenecks = []
        
        if self.benchmark_results:
            # Check for memory bottlenecks
            max_memory = max(r.memory_usage_mb for r in self.benchmark_results)
            if max_memory > 1000:  # > 1GB
                bottlenecks.append("High memory usage detected - consider optimizing feature engineering")
            
            # Check for processing time bottlenecks
            max_latency = max(r.latency_ms for r in self.benchmark_results)
            if max_latency > 100:  # > 100ms per data point
                bottlenecks.append("High processing latency - consider batch processing optimization")
        
        if self.scalability_results:
            scalability_df = pd.DataFrame([asdict(r) for r in self.scalability_results])
            
            # Check for CPU bottlenecks
            if scalability_df['cpu_utilization'].max() > 90:
                bottlenecks.append("CPU utilization bottleneck - consider parallel processing")
            
            # Check for response time degradation
            response_growth = scalability_df['response_time_ms'].max() / scalability_df['response_time_ms'].min()
            if response_growth > 3:
                bottlenecks.append("Response time degrades significantly with load - review algorithm efficiency")
        
        if not bottlenecks:
            bottlenecks.append("No significant bottlenecks identified")
        
        return bottlenecks
    
    def get_optimization_recommendations(self) -> List[str]:
        """Get optimization recommendations based on evaluation"""
        recommendations = [
            "Implement caching for frequently accessed data",
            "Consider using batch processing for better throughput",
            "Optimize feature engineering pipeline for memory efficiency",
            "Implement horizontal scaling for handling increased load",
            "Use connection pooling for database operations",
            "Consider implementing early stopping in ML algorithms",
            "Implement data compression for network transfer optimization"
        ]
        
        # Add specific recommendations based on results
        if self.benchmark_results:
            avg_accuracy = np.mean([r.accuracy for r in self.benchmark_results])
            if avg_accuracy < 0.9:
                recommendations.insert(0, "Focus on improving model accuracy through better feature engineering")
        
        return recommendations[:5]  # Return top 5 recommendations

# Example usage
if __name__ == "__main__":
    print("🚀 Starting Performance Evaluation and Scalability Assessment")
    
    # Initialize evaluator
    evaluator = PerformanceEvaluator()
    
    # Run comprehensive benchmark
    print("\n1️⃣ Running Comprehensive Benchmark...")
    benchmark_results = evaluator.run_comprehensive_benchmark([1000, 5000, 10000])
    
    # Run scalability tests
    print("\n2️⃣ Running Scalability Tests...")
    scalability_results = evaluator.test_scalability(max_concurrent_users=10, test_duration_seconds=30)
    
    # Generate comprehensive report
    print("\n3️⃣ Generating Comprehensive Report...")
    final_report = evaluator.generate_comprehensive_report()
    
    print("\n✅ Performance evaluation completed successfully!")
