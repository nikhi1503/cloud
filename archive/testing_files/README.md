# Testing Files Directory

This directory contains all testing and development files created during the development process.

## 📁 Contents:

### 🧪 GCP Testing Scripts:
- `test_gcp_metric.py` - Simple GCP metric test script
- `simple_gcp_pusher.py` - Basic GCP metric pusher
- `continuous_gcp_pusher.py` - Continuous metric pushing (5 minutes)
- `immediate_test.py` - Quick single metric test
- `gcp_metric_pusher.py` - Main GCP metric pusher class
- `realtime_gcp_stress_test.py` - Real-time CPU stress test with GCP monitoring

### 📋 Log Files:
- `gcp_metric_status.txt` - Status logs from metric pushing
- `gcp_push_log.txt` - Push operation logs

### 🛠️ Utility Scripts:
- `cleanup_project.py` - Script used to organize these files

## 🎯 Purpose:
These files were created for testing and development of the GCP monitoring integration feature. They demonstrate:
- GCP Cloud Monitoring API integration
- Real-time metric pushing
- CPU stress testing with cloud monitoring
- Error handling and fallback mechanisms

## ⚠️ Note:
These are development/testing files and are not required for the main project functionality. The core GCP integration is handled by the main project files in the parent directory.

## 🗑️ Safe to Delete:
All files in this directory can be safely deleted if you want to clean up the project further. The main project functionality will not be affected.
