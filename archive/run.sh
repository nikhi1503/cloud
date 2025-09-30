"""
Quick System Setup for Cloud Threat Detection
Enhancing Threat Detection in Cloud Environments Through Temporal Anomaly Modeling
"""

import os
from pathlib import Path
import logging

def setup_project_structure():
    """Setup the complete project structure."""
    print("🚀 Setting up Threat Detection System...")
    print("Project: Enhancing Threat Detection in Cloud Environments Through Temporal Anomaly Modeling")
    
    # Create directories
    directories = [
        'data_ingestion',
        'preprocessing', 
        'anomaly_detection',
        'cloud_integration',
        'simulation',
        'reporting',
        'utils',
        'logs',
        'reports',
        'data',
        'models',
        'alerts'
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        
        # Create __init__.py for Python packages
        if directory not in ['logs', 'reports', 'data', 'models', 'alerts']:
            init_file = Path(directory) / '__init__.py'
            if not init_file.exists():
                init_file.write_text(f'"""{directory.replace("_", " ").title()} module."""\n')
        
        print(f"✅ Created: {directory}/")
    
    # Create requirements.txt
    requirements = """
pandas>=2.0.0
numpy>=1.24.0
scikit-learn>=1.3.0
matplotlib>=3.7.0
plotly>=5.15.0
python-dotenv>=1.0.0
google-cloud-monitoring>=2.15.0
google-cloud-logging>=3.5.0
""".strip()
    
    with open('requirements.txt', 'w') as f:
        f.write(requirements)
    print("✅ Created: requirements.txt")
    
    # Create basic .env file
    if not Path('.env').exists():
        env_content = """# Cloud Threat Detection Configuration
GCP_PROJECT_ID=mimetic-asset-462914
GOOGLE_APPLICATION_CREDENTIALS=./gcp-threat-detection-key.json
ANOMALY_THRESHOLD=0.15
TEMPORAL_WINDOW_SIZE=24
MONITORING_INTERVAL=300
LOG_LEVEL=INFO
"""
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✅ Created: .env")
    
    print("🎉 Project structure setup completed!")
    print("\nNext steps:")
    print("1. Run: ./run.sh auto-status")
    print("2. Run: ./run.sh auto-test") 
    print("3. Run: ./run.sh auto-single")

if __name__ == "__main__":
    setup_project_structure()