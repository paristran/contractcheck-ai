#!/bin/bash

# ContractCheck AI - Setup Script
# This script sets up the development environment

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Project root
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo -e "${BLUE}
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║        ContractCheck AI - Setup Script                   ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
${NC}"

# Check prerequisites
echo -e "${YELLOW}Checking prerequisites...${NC}"

# Check Python
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | awk '{print $2}')
    echo -e "${GREEN}✓ Python ${PYTHON_VERSION}${NC}"
else
    echo -e "${RED}✗ Python 3.11+ is required${NC}"
    exit 1
fi

# Check Node.js
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    echo -e "${GREEN}✓ Node.js ${NODE_VERSION}${NC}"
else
    echo -e "${RED}✗ Node.js 20+ is required${NC}"
    exit 1
fi

# Check Docker
if command -v docker &> /dev/null; then
    DOCKER_VERSION=$(docker --version | awk '{print $3}' | tr -d ',')
    echo -e "${GREEN}✓ Docker ${DOCKER_VERSION}${NC}"
else
    echo -e "${RED}✗ Docker is required${NC}"
    exit 1
fi

# Check Docker Compose
if command -v docker-compose &> /dev/null; then
    COMPOSE_VERSION=$(docker-compose --version | awk '{print $3}' | tr -d ',')
    echo -e "${GREEN}✓ Docker Compose ${COMPOSE_VERSION}${NC}"
else
    echo -e "${RED}✗ Docker Compose is required${NC}"
    exit 1
fi

echo ""

# Setup backend
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo -e "${BLUE}Setting up Backend (Python/FastAPI)${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"

cd "$PROJECT_ROOT/backend"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creating Python virtual environment...${NC}"
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo -e "${YELLOW}Installing Python dependencies...${NC}"
pip install --upgrade pip
pip install -r requirements.txt
echo -e "${GREEN}✓ Dependencies installed${NC}"

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}Creating .env file...${NC}"
    cp .env.example .env
    echo -e "${GREEN}✓ .env file created${NC}"
    echo -e "${YELLOW}Please edit backend/.env with your credentials${NC}"
else
    echo -e "${GREEN}✓ .env file already exists${NC}"
fi

# Setup frontend
echo ""
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo -e "${BLUE}Setting up Frontend (Next.js)${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"

cd "$PROJECT_ROOT/frontend"

# Install dependencies
if [ ! -d "node_modules" ]; then
    echo -e "${YELLOW}Installing Node.js dependencies...${NC}"
    npm install
    echo -e "${GREEN}✓ Dependencies installed${NC}"
else
    echo -e "${GREEN}✓ Dependencies already installed${NC}"
fi

# Create .env.local if it doesn't exist
if [ ! -f ".env.local" ]; then
    echo -e "${YELLOW}Creating .env.local file...${NC}"
    cp .env.example .env.local
    echo -e "${GREEN}✓ .env.local file created${NC}"
    echo -e "${YELLOW}Please edit frontend/.env.local with your credentials${NC}"
else
    echo -e "${GREEN}✓ .env.local file already exists${NC}"
fi

# Setup infrastructure
echo ""
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo -e "${BLUE}Setting up Infrastructure${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"

cd "$PROJECT_ROOT"

# Start Docker services
echo -e "${YELLOW}Starting Docker services (PostgreSQL, Redis, MinIO)...${NC}"
docker-compose up -d postgres redis minio mailhog
echo -e "${GREEN}✓ Docker services started${NC}"

# Wait for PostgreSQL to be ready
echo -e "${YELLOW}Waiting for PostgreSQL to be ready...${NC}"
sleep 5

# Run database migrations
cd "$PROJECT_ROOT/backend"
source venv/bin/activate
if [ -f "alembic.ini" ]; then
    echo -e "${YELLOW}Running database migrations...${NC}"
    alembic upgrade head
    echo -e "${GREEN}✓ Database migrations completed${NC}"
else
    echo -e "${YELLOW}No migrations to run${NC}"
fi

# Final instructions
echo ""
echo -e "${GREEN}
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║                  Setup Complete! 🎉                      ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
${NC}"

echo -e "${YELLOW}Next Steps:${NC}"
echo ""
echo -e "1. ${BLUE}Configure environment variables:${NC}"
echo -e "   • Edit ${YELLOW}backend/.env${NC} with your API keys"
echo -e "   • Edit ${YELLOW}frontend/.env.local${NC} with your credentials"
echo ""
echo -e "2. ${BLUE}Start the development servers:${NC}"
echo ""
echo -e "   ${YELLOW}# Terminal 1 - Backend${NC}"
echo -e "   cd backend"
echo -e "   source venv/bin/activate"
echo -e "   uvicorn app.main:app --reload"
echo ""
echo -e "   ${YELLOW}# Terminal 2 - Celery Worker${NC}"
echo -e "   cd backend"
echo -e "   source venv/bin/activate"
echo -e "   celery -A app.celery_app worker --loglevel=info"
echo ""
echo -e "   ${YELLOW}# Terminal 3 - Frontend${NC}"
echo -e "   cd frontend"
echo -e "   npm run dev"
echo ""
echo -e "3. ${BLUE}Access the applications:${NC}"
echo -e "   • Frontend: ${GREEN}http://localhost:3000${NC}"
echo -e "   • Backend API: ${GREEN}http://localhost:8000${NC}"
echo -e "   • API Docs: ${GREEN}http://localhost:8000/docs${NC}"
echo -e "   • Celery Flower: ${GREEN}http://localhost:5555${NC}"
echo -e "   • MinIO Console: ${GREEN}http://localhost:9001${NC}"
echo -e "   • MailHog: ${GREEN}http://localhost:8025${NC}"
echo ""
echo -e "4. ${BLUE}Useful commands:${NC}"
echo -e "   • Stop all services: ${YELLOW}docker-compose down${NC}"
echo -e "   • View logs: ${YELLOW}docker-compose logs -f${NC}"
echo -e "   • Run tests: ${YELLOW}pytest (backend)${NC} / ${YELLOW}npm run test (frontend)${NC}"
echo ""
echo -e "${GREEN}Happy coding! 🚀${NC}"
