#!/bin/bash

# Personal Finance Journal - Start Script (Linux/macOS)
# This script sets up and runs both backend and frontend development servers

set -e

echo "=== Personal Finance Journal Startup ==="
echo ""

# Get the project root directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"

echo "Project root: $PROJECT_ROOT"
echo ""

# ============================================================================
# Backend Setup
# ============================================================================

echo "Setting up backend..."

BACKEND_DIR="$PROJECT_ROOT/backend"
VENV_DIR="$BACKEND_DIR/venv"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 not found. Please install Python 3.12+"
    exit 1
fi

PYTHON_VERSION=$(python3 --version)
echo "Found: $PYTHON_VERSION"

# Create virtual environment if it doesn't exist
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment..."
    cd "$BACKEND_DIR"
    python3 -m venv venv
    echo "Virtual environment created successfully"
fi

# Activate virtual environment and install requirements
echo "Installing backend dependencies..."
cd "$BACKEND_DIR"
source venv/bin/activate

pip install -r requirements.txt --quiet
echo "Backend dependencies installed"

echo ""

# ============================================================================
# Frontend Setup
# ============================================================================

echo "Setting up frontend..."

FRONTEND_DIR="$PROJECT_ROOT/frontend"
NODE_MODULES="$FRONTEND_DIR/node_modules"

cd "$FRONTEND_DIR"

# Check if Node is installed
if ! command -v node &> /dev/null; then
    echo "ERROR: Node.js not found. Please install Node.js LTS"
    exit 1
fi

NODE_VERSION=$(node --version)
echo "Found Node: $NODE_VERSION"

# Install npm dependencies if needed
if [ ! -d "$NODE_MODULES" ]; then
    echo "Installing frontend dependencies..."
    npm install
    echo "Frontend dependencies installed"
else
    echo "Frontend dependencies already installed"
fi

echo ""

# ============================================================================
# Check for .env file
# ============================================================================

ENV_FILE="$PROJECT_ROOT/.env"
if [ ! -f "$ENV_FILE" ]; then
    echo "WARNING: No .env file found"
    echo "Creating .env template..."
    
    cat > "$ENV_FILE" << 'EOF'
# OpenAI API Configuration
# Get your API key from: https://platform.openai.com/api-keys
OPENAI_API_KEY=your-api-key-here

# Optional: Change the model (default: gpt-4o-mini)
# OPENAI_MODEL=gpt-4o-mini

# Optional: Database location (default: ./data/journal.db)
# DATABASE_URL=sqlite:///./data/journal.db
EOF
    
    echo "Created .env file. Please add your OPENAI_API_KEY"
    echo "The app will work with fallback parsing if no key is provided"
fi

echo ""

# ============================================================================
# Start Servers
# ============================================================================

echo "=== Starting Servers ==="
echo ""
echo "Backend will run at: http://127.0.0.1:8000"
echo "Frontend will run at: http://localhost:5173"
echo ""
echo "Press Ctrl+C to stop all servers"
echo ""

# Function to cleanup background processes
cleanup() {
    echo ""
    echo "Shutting down servers..."
    kill $(jobs -p) 2>/dev/null
    exit 0
}

trap cleanup SIGINT SIGTERM

# Start backend
echo "Starting backend server..."
cd "$BACKEND_DIR"
source venv/bin/activate
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000 &
BACKEND_PID=$!

sleep 3

# Start frontend
echo "Starting frontend server..."
cd "$FRONTEND_DIR"
npm run dev &
FRONTEND_PID=$!

sleep 3

# Open browser (platform-specific)
echo ""
echo "Opening browser..."
if command -v xdg-open &> /dev/null; then
    xdg-open http://localhost:5173 &> /dev/null
elif command -v open &> /dev/null; then
    open http://localhost:5173
fi

echo ""
echo "=== Startup Complete ==="
echo "Both servers are running"
echo "Press Ctrl+C to stop"
echo ""

# Wait for processes
wait