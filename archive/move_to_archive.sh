#!/bin/bash
# Archive unwanted files for clean repository

echo "🗂️ Moving unwanted files to archive folder..."

# Files to move to archive (development/test files)
files_to_archive=(
    "dashboard_refresher.py"
    "run_project_final.py" 
    "run_ingestion.py"
    "PRESENTATION_READY_STATUS.txt"
)

# Move files to archive
for file in "${files_to_archive[@]}"; do
    if [ -f "$file" ]; then
        mv "$file" archive/
        echo "✅ Moved $file to archive"
    else
        echo "ℹ️  $file not found"
    fi
done

echo "✅ Archive cleanup complete!"
echo "📋 Remaining core files:"
ls -1 *.py *.json *.csv *.txt *.md 2>/dev/null | sort
