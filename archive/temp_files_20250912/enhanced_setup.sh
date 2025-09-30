#!/bin/bash
# Enhanced Setup Script for Threat Detection System
# Installs all dependencies for the four project objectives

echo "🚀 Enhanced Threat Detection System Setup"
echo "=========================================="
echo "📋 Setting up system to address all four objectives:"
echo "   1. Improve threat detection accuracy"
echo "   2. Temporal anomaly detection model"  
echo "   3. Real-time monitoring system"
echo "   4. Performance and scalability evaluation"
echo ""

# Check Python version
python_version=$(python3 --version 2>&1 | grep -oE '[0-9]+\.[0-9]+' | head -1)
echo "🐍 Python version: $python_version"

if (( $(echo "$python_version < 3.8" | bc -l) )); then
    echo "❌ Python 3.8+ required. Current version: $python_version"
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
echo "✅ Activating virtual environment..."
source .venv/bin/activate

# Upgrade pip
echo "⬆️ Upgrading pip..."
pip install --upgrade pip

# Install enhanced requirements
echo "📥 Installing enhanced dependencies..."
pip install -r requirements.txt

# Install additional performance monitoring tools
echo "🔧 Installing performance monitoring tools..."
pip install memory-profiler line-profiler psutil

# Verify key installations
echo ""
echo "🧪 Verifying installations..."

python3 -c "import numpy, pandas, sklearn; print('✅ Core ML libraries installed')" || echo "❌ Core ML libraries failed"
python3 -c "import matplotlib, seaborn, plotly; print('✅ Visualization libraries installed')" || echo "❌ Visualization libraries failed"  
python3 -c "import psutil, memory_profiler; print('✅ Performance monitoring tools installed')" || echo "❌ Performance tools failed"
python3 -c "import asyncio, websockets; print('✅ Real-time monitoring libraries installed')" || echo "❌ Real-time libraries failed"
python3 -c "import scipy, statsmodels; print('✅ Statistical analysis libraries installed')" || echo "❌ Statistical libraries failed"

# Create necessary directories
echo ""
echo "📁 Creating project directories..."
mkdir -p anomaly_detection
mkdir -p monitoring  
mkdir -p evaluation
mkdir -p demo_evaluation_results
mkdir -p reports

echo ""
echo "✅ Enhanced setup completed successfully!"
echo ""
echo "🎯 Ready to demonstrate all four objectives:"
echo "   1. 🎯 Enhanced accuracy with ensemble ML models"
echo "   2. 🕒 Advanced temporal anomaly detection"  
echo "   3. 📡 High-performance real-time monitoring"
echo "   4. 📊 Comprehensive performance evaluation"
echo ""
echo "🚀 Run the enhanced demo:"
echo "   python final_presentation_complete.py"
echo ""
echo "📖 See ENHANCED_OBJECTIVES_GUIDE.md for detailed usage"
