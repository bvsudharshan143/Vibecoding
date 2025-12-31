#!/bin/bash

# Digital Public Asset Framework - Automated Setup Script
# This script automates the installation and configuration process

set -e  # Exit on error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Print functions
print_header() {
    echo -e "${BLUE}============================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}============================================${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

# Check if Python is installed
check_python() {
    print_info "Checking Python installation..."
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version)
        print_success "Found $PYTHON_VERSION"
        return 0
    else
        print_error "Python 3 is not installed"
        return 1
    fi
}

# Check if pip is installed
check_pip() {
    print_info "Checking pip installation..."
    if command -v pip3 &> /dev/null; then
        print_success "pip3 is installed"
        return 0
    else
        print_error "pip3 is not installed"
        return 1
    fi
}

# Create virtual environment
create_venv() {
    print_info "Creating virtual environment..."
    if [ -d "venv" ]; then
        print_info "Virtual environment already exists, skipping..."
    else
        python3 -m venv venv
        print_success "Virtual environment created"
    fi
}

# Activate virtual environment
activate_venv() {
    print_info "Activating virtual environment..."
    if [ -f "venv/bin/activate" ]; then
        source venv/bin/activate
        print_success "Virtual environment activated"
    else
        print_error "Virtual environment activation script not found"
        exit 1
    fi
}

# Install dependencies
install_dependencies() {
    print_info "Installing Python dependencies..."
    pip install --upgrade pip
    pip install -r requirements.txt
    print_success "Dependencies installed successfully"
}

# Create .env file
create_env_file() {
    print_info "Creating .env file..."
    if [ -f ".env" ]; then
        print_info ".env file already exists, skipping..."
    else
        cp .env.example .env
        
        # Generate secret key
        SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
        
        # Update .env file
        if [ "$(uname)" == "Darwin" ]; then
            # macOS
            sed -i '' "s/your-secret-key-here-change-in-production/$SECRET_KEY/" .env
        else
            # Linux
            sed -i "s/your-secret-key-here-change-in-production/$SECRET_KEY/" .env
        fi
        
        print_success ".env file created with generated secret key"
    fi
}

# Initialize database
init_database() {
    print_info "Initializing database..."
    python3 << EOF
from app import init_db
init_db()
print("Database initialized successfully")
EOF
    print_success "Database initialized"
}

# Load sample data
load_sample_data() {
    print_info "Would you like to load sample data? (y/n)"
    read -r response
    if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
        print_info "Loading sample data..."
        python3 init_sample_data.py
        print_success "Sample data loaded"
    else
        print_info "Skipping sample data"
    fi
}

# Run tests
run_tests() {
    print_info "Would you like to run tests? (y/n)"
    read -r response
    if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
        print_info "Running tests..."
        python3 test_blockchain.py
        print_success "Tests completed"
    else
        print_info "Skipping tests"
    fi
}

# Display final information
display_info() {
    print_header "Setup Complete!"
    echo ""
    echo -e "${GREEN}The Digital Public Asset Framework is ready to use!${NC}"
    echo ""
    echo -e "${YELLOW}To start the application:${NC}"
    echo "  1. Activate virtual environment: source venv/bin/activate"
    echo "  2. Run the application: python app.py"
    echo "  3. Open browser: http://localhost:5000"
    echo ""
    echo -e "${YELLOW}Default Login Credentials:${NC}"
    echo "  Admin:    admin / admin123"
    echo "  Auditor:  auditor / auditor123"
    echo "  Citizen:  citizen / citizen123"
    echo ""
    echo -e "${RED}⚠ IMPORTANT: Change default passwords in production!${NC}"
    echo ""
}

# Main setup process
main() {
    print_header "Digital Public Asset Framework - Setup"
    echo ""
    
    # Check prerequisites
    if ! check_python; then
        print_error "Please install Python 3.8 or higher"
        exit 1
    fi
    
    if ! check_pip; then
        print_error "Please install pip3"
        exit 1
    fi
    
    echo ""
    
    # Setup process
    create_venv
    activate_venv
    install_dependencies
    create_env_file
    init_database
    
    echo ""
    
    # Optional steps
    load_sample_data
    run_tests
    
    echo ""
    
    # Display final information
    display_info
}

# Run main function
main