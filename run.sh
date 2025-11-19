#!/bin/bash
# One-Click GitHub to Excel Runner
# This script sets up everything and runs the collection

echo "=================================================="
echo "  🐍 GitHub Repository Collector - ONE CLICK RUN"
echo "=================================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.7+ first."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"
echo ""

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip first."
    exit 1
fi

echo "✅ pip3 found"
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
pip3 install -r requirements.txt --quiet

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo ""
echo "=================================================="
echo "  🚀 Starting Collection..."
echo "=================================================="
echo ""

# Check if GITHUB_TOKEN is set
if [ -z "$GITHUB_TOKEN" ]; then
    echo "⚠️  WARNING: GITHUB_TOKEN environment variable not set."
    echo "   Rate limit: 60 requests/hour (very slow!)"
    echo ""
    echo "   To increase to 5000 requests/hour:"
    echo "   1. Create a token at: https://github.com/settings/tokens"
    echo "   2. Run: export GITHUB_TOKEN='your_token_here'"
    echo "   3. Run this script again"
    echo ""
    read -p "   Continue anyway? (y/n) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo "✅ GitHub token detected - Rate limit: 5000 requests/hour"
fi

echo ""

# Run the collector
python3 github_to_excel.py

# Check if successful
if [ $? -eq 0 ]; then
    echo ""
    echo "=================================================="
    echo "  ✅ SUCCESS! Your Excel file is ready!"
    echo "=================================================="
    echo ""

    # Find the most recent Excel file
    EXCEL_FILE=$(ls -t *.xlsx 2>/dev/null | head -n 1)

    if [ -n "$EXCEL_FILE" ]; then
        echo "📂 File: $EXCEL_FILE"
        echo "📊 Size: $(du -h "$EXCEL_FILE" | cut -f1)"
        echo ""

        # Try to open the file (macOS/Linux)
        if [[ "$OSTYPE" == "darwin"* ]]; then
            echo "🎉 Opening file in Excel..."
            open "$EXCEL_FILE"
        elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
            if command -v xdg-open &> /dev/null; then
                echo "🎉 Opening file..."
                xdg-open "$EXCEL_FILE"
            fi
        fi
    fi
else
    echo ""
    echo "❌ Collection failed. Check the error messages above."
    exit 1
fi
