#!/bin/bash

# Setup Script for Threat Detection System
# Run this script to set up the project environment

echo "🚀 Setting up Threat Detection System"
echo "======================================"

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Check if pip3 is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip3 first."
    exit 1
fi

echo "✅ pip3 found"

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
    if [ $? -ne 0 ]; then
        echo "❌ Failed to create virtual environment"
        exit 1
    fi
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source .venv/bin/activate

# Upgrade pip
echo "📈 Upgrading pip..."
pip3 install --upgrade pip

# Install requirements
echo "📦 Installing dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ All dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Test installation
echo "🧪 Testing installation..."
python3 -c "import numpy, pandas, sklearn, matplotlib, seaborn, plotly, dash; print('✅ All packages imported successfully')"

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 Setup completed successfully!"
    echo ""
    echo "🚀 You can now run the threat detection system:"
    echo "   ./run.sh                 # Run enhanced pipeline"
    echo "   ./run.sh demo           # Run comprehensive demo"
    echo "   ./run.sh dashboard      # Launch interactive dashboard"
    echo "   ./run.sh test           # Run system tests"
    echo ""
    echo "📚 Check README.md for detailed usage instructions"
else
    echo "❌ Setup verification failed"
    exit 1
fi
