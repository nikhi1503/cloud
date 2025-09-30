#!/bin/bash
# Quick cleanup script for test files
# Usage: ./cleanup.sh

echo "🧹 Quick Test File Cleanup"
echo "=========================="

cd "$(dirname "$0")"
python archive/cleanup_utility.py

echo ""
echo "📊 Directory Status:"
echo "Main directory test files: $(ls test_*.py live_*.py demo_*.py 2>/dev/null | wc -l)"
echo "Archived test files: $(ls archive/test_files/*.py 2>/dev/null | wc -l)"
echo ""
echo "✅ Cleanup completed!"
