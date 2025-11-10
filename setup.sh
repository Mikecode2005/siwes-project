#!/bin/bash

# Bitcoin Prediction Dashboard Setup Script
# This script helps set up the entire application

set -e  # Exit on error

echo "🚀 Bitcoin Prediction Dashboard Setup"
echo "======================================"

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then 
    echo "❌ Python 3.8+ is required. Found: $python_version"
    exit 1
fi
echo "✅ Python version: $python_version"

# Check Node.js version
echo "Checking Node.js version..."
node_version=$(node --version 2>&1 | sed 's/v//')
required_node="16.0.0"

if [ "$(printf '%s\n' "$required_node" "$node_version" | sort -V | head -n1)" != "$required_node" ]; then 
    echo "❌ Node.js 16+ is required. Found: $node_version"
    exit 1
fi
echo "✅ Node.js version: $node_version"

# Create virtual environment
echo "Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
echo "Installing Python dependencies..."
cd backend
pip install --upgrade pip
pip install -r requirements.txt
cd ..

# Install Node.js dependencies
echo "Installing Node.js dependencies..."
cd frontend
npm install
cd ..

# Create necessary directories
echo "Creating necessary directories..."
mkdir -p backend/data
mkdir -p backend/models/trained
mkdir -p backend/models/checkpoints
mkdir -p data/raw
mkdir -p data/processed
mkdir -p data/historical

# Create .env file if it doesn't exist
if [ ! -f backend/.env ]; then
    echo "Creating .env file..."
    cp .env.example backend/.env
    echo "⚠️  Please update backend/.env with your API keys"
fi

# Create model directories
echo "Setting up model directories..."
touch backend/models/__init__.py
touch backend/data_processing/__init__.py
touch backend/ml/__init__.py

echo "✅ Setup completed successfully!"
echo ""
echo "🎯 Next steps:"
echo "1. Update backend/.env with your API keys (NewsAPI, etc.)"
echo "2. Start the backend: cd backend && python -m uvicorn app.main:app --reload"
echo "3. Start the frontend: cd frontend && npm run dev"
echo "4. Open http://localhost:3000 in your browser"
echo ""
echo "📚 Documentation: Check README.md for detailed usage instructions"
echo "🔧 Support: Create an issue on GitHub for help"
echo ""
echo "Happy trading! 🚀"