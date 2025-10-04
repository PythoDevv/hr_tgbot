#!/bin/bash

echo "🚀 Installing HR Bot for Python 3.10"
echo "====================================="

# Check if Python 3.10 is available
if ! command -v python3.10 &> /dev/null; then
    echo "❌ Python 3.10 not found. Please install Python 3.10 first."
    echo "Ubuntu/Debian: sudo apt install python3.10 python3.10-venv python3.10-dev"
    echo "CentOS/RHEL: sudo yum install python3.10 python3.10-devel"
    exit 1
fi

echo "✅ Python 3.10 found"

# Create virtual environment with Python 3.10
echo "📦 Creating virtual environment..."
python3.10 -m venv venv310

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv310/bin/activate

# Upgrade pip
echo "⬆️ Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "📚 Installing requirements..."
pip install -r requirements.txt

# Check installation
echo "🧪 Testing installation..."
python3.10 test_bot.py

echo ""
echo "🎉 Installation completed!"
echo ""
echo "To use the bot:"
echo "1. Activate environment: source venv310/bin/activate"
echo "2. Configure .env file with your bot token and database settings"
echo "3. Setup database: python3.10 setup_database.py"
echo "4. Run bot: python3.10 run.py"
