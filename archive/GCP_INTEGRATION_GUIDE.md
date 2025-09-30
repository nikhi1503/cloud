# GCP Integration Setup Guide

This guide explains how to integrate the Threat Detection System with Google Cloud Platform services.

## Prerequisites

1. **Google Cloud Project**: You need an active GCP project
2. **Service Account**: A service account with appropriate permissions
3. **GCP Credentials**: JSON key file for authentication

## GCP Services Used

### 1. Cloud Logging
- **Purpose**: Store anomaly detection logs
- **Features**: 
  - Structured logging with severity levels
  - Real-time log streaming
  - Log-based metrics and alerts

### 2. Cloud Monitoring
- **Purpose**: Create custom metrics and dashboards
- **Features**:
  - Custom metrics for anomaly counts
  - Alert policies for automated notifications
  - Dashboard visualization

### 3. Secret Manager (Optional)
- **Purpose**: Securely store email credentials
- **Features**:
  - Encrypted secret storage
  - Version management
  - Audit logging

## Setup Instructions

### Step 1: Create GCP Project
```bash
# Create a new project (or use existing)
gcloud projects create your-project-id
gcloud config set project your-project-id
```

### Step 2: Enable Required APIs
```bash
# Enable necessary APIs
gcloud services enable logging.googleapis.com
gcloud services enable monitoring.googleapis.com
gcloud services enable secretmanager.googleapis.com
```

### Step 3: Create Service Account
```bash
# Create service account
gcloud iam service-accounts create threat-detection-sa \
    --display-name="Threat Detection Service Account"

# Grant necessary permissions
gcloud projects add-iam-policy-binding your-project-id \
    --member="serviceAccount:threat-detection-sa@your-project-id.iam.gserviceaccount.com" \
    --role="roles/logging.logWriter"

gcloud projects add-iam-policy-binding your-project-id \
    --member="serviceAccount:threat-detection-sa@your-project-id.iam.gserviceaccount.com" \
    --role="roles/monitoring.metricWriter"

gcloud projects add-iam-policy-binding your-project-id \
    --member="serviceAccount:threat-detection-sa@your-project-id.iam.gserviceaccount.com" \
    --role="roles/secretmanager.secretAccessor"
```

### Step 4: Download Service Account Key
```bash
# Create and download key
gcloud iam service-accounts keys create gcp-credentials.json \
    --iam-account=threat-detection-sa@your-project-id.iam.gserviceaccount.com
```

### Step 5: Update Environment Variables
Add these to your `.env` file:
```bash
# GCP Configuration
GCP_PROJECT_ID=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=gcp-credentials.json
```

### Step 6: Install GCP Libraries
```bash
# Activate virtual environment
source .venv/bin/activate

# Install GCP dependencies
pip install google-cloud-logging google-cloud-monitoring google-cloud-secretmanager
```

## GCP Integration Features

### 1. Real-time Logging
```python
# Logs are automatically sent to GCP Cloud Logging
# View them in: GCP Console > Logging > Logs Explorer
# Filter by: logName="projects/your-project-id/logs/threat-detection-system"
```

### 2. Custom Metrics
```python
# Custom metrics are created for each anomaly type:
# - custom.googleapis.com/threat_detection/ddos_attack_count
# - custom.googleapis.com/threat_detection/brute_force_attack_count
# - custom.googleapis.com/threat_detection/resource_exhaustion_count
```

### 3. Alert Policies
The system can create GCP Alert Policies that:
- Monitor anomaly counts
- Send notifications via email/SMS
- Trigger automated responses

### 4. Dashboard Integration
Create custom dashboards in GCP Monitoring to visualize:
- Anomaly trends over time
- Threat severity distribution
- System performance metrics

## Monitoring Queries

### View Anomaly Logs
```sql
resource.type="global"
logName="projects/your-project-id/logs/threat-detection-system"
jsonPayload.anomaly_type="DDOS_ATTACK"
```

### Create Log-based Metrics
```sql
resource.type="global"
jsonPayload.anomaly_type!=""
```

## Security Best Practices

1. **Least Privilege**: Grant minimal required permissions
2. **Key Rotation**: Regularly rotate service account keys
3. **Network Security**: Use VPC and firewall rules
4. **Audit Logging**: Enable Cloud Audit Logs
5. **Secret Management**: Store sensitive data in Secret Manager

## Troubleshooting

### Common Issues

1. **Authentication Failed**
   - Check GOOGLE_APPLICATION_CREDENTIALS path
   - Verify service account permissions
   - Ensure JSON key file is valid

2. **API Not Enabled**
   - Enable required APIs in GCP Console
   - Wait a few minutes for propagation

3. **Permission Denied**
   - Check IAM roles for service account
   - Verify project ID is correct

### Debug Commands
```bash
# Test authentication
gcloud auth application-default print-access-token

# Check active project
gcloud config get-value project

# List enabled APIs
gcloud services list --enabled
```

## Cost Optimization

- **Log Retention**: Set appropriate log retention periods
- **Metric Resolution**: Use appropriate metric intervals
- **Alert Frequency**: Avoid excessive alert notifications
- **Resource Cleanup**: Regularly clean up unused resources

## Next Steps

1. Set up GCP Dashboard for visualization
2. Configure additional alert policies
3. Integrate with other GCP services (Pub/Sub, Cloud Functions)
4. Set up automated incident response workflows
