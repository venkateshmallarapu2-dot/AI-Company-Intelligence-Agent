# 🚀 Setup & Deployment Guide

Complete step-by-step guide to set up and deploy the AI Company Intelligence Agent.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Running the Application](#running-the-application)
5. [API Keys Setup](#api-keys-setup)
6. [Troubleshooting](#troubleshooting)
7. [Production Deployment](#production-deployment)

---

## Prerequisites

### Required Software

- **Python 3.11+** - [Download](https://www.python.org/downloads/)
- **Node.js 18+** - [Download](https://nodejs.org/)
- **Git** - [Download](https://git-scm.com/)

### Optional (for full features)

- **Docker & Docker Compose** - [Download](https://www.docker.com/)
- **PostgreSQL 16+** (if not using Docker)
- **MongoDB 7+** (if not using Docker)
- **Redis 7+** (if not using Docker)

### API Keys (Minimum Required)

- **OpenAI API Key** - [Get here](https://platform.openai.com/api-keys)
  - OR **Anthropic API Key** - [Get here](https://console.anthropic.com/)
  - OR **Ollama** (free, local) - [Install](https://ollama.ai/)

---

## Installation

### Step 1: Clone Repository

```bash
git clone <repository-url>
cd ai-company-intelligence-agent
```

### Step 2: Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install Python dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 3: Frontend Setup

```bash
# Open a new terminal
cd frontend

# Install Node dependencies
npm install
```

---

## Configuration

### Step 1: Create Environment File

```bash
# From project root
cp .env.example .env
```

### Step 2: Edit .env File

#### Minimum Configuration (OpenAI)

```env
# Required
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-proj-...  # Your OpenAI API key
OPENAI_MODEL=gpt-4-turbo-preview

# Vector Store
VECTOR_STORE_TYPE=faiss
FAISS_INDEX_PATH=./data/faiss_index
```

#### Alternative: Anthropic Claude

```env
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-3-sonnet-20240229
```

#### Alternative: Ollama (Free, Local)

```bash
# Install Ollama first
# macOS/Linux: brew install ollama
# Windows: download from ollama.ai

# Pull a model
ollama pull llama3

# In .env:
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3
```

### Step 3: Optional API Keys (Recommended)

Add these to `.env` for enhanced features:

```env
# Web Search (2500 free searches/month)
SERPER_API_KEY=...  # Get from serper.dev

# News Articles (100 free requests/day)
NEWSAPI_KEY=...  # Get from newsapi.org

# Financial Data (25 free requests/day)
ALPHA_VANTAGE_KEY=...  # Get from alphavantage.co

# Stock Data (60 free requests/min)
FINNHUB_API_KEY=...  # Get from finnhub.io
```

---

## Running the Application

### Option 1: Development Mode (Recommended for Testing)

**Terminal 1 - Start Backend:**

```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate

# Run FastAPI server
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

**Terminal 2 - Start Frontend:**

```bash
cd frontend
npm run dev
```

Frontend will be available at: http://localhost:5173

### Option 2: Docker Compose (Full Stack)

```bash
# From project root
docker-compose up --build

# Or run in background
docker-compose up -d --build
```

Services:
- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- PostgreSQL: localhost:5432
- MongoDB: localhost:27017
- Redis: localhost:6379

**Stop containers:**
```bash
docker-compose down

# Remove volumes (reset databases)
docker-compose down -v
```

---

## API Keys Setup

### OpenAI (Recommended)

1. Go to https://platform.openai.com/
2. Sign up / Log in
3. Navigate to API Keys section
4. Create new secret key
5. Copy key and paste in `.env`:
   ```env
   OPENAI_API_KEY=sk-proj-...
   ```
6. Add payment method for usage (starts at $5)

### Serper.dev (Google Search)

1. Go to https://serper.dev/
2. Sign up for free account
3. Get API key from dashboard
4. Add to `.env`:
   ```env
   SERPER_API_KEY=...
   ```
5. Free tier: 2,500 searches/month

### NewsAPI

1. Go to https://newsapi.org/
2. Sign up for free account
3. Copy API key
4. Add to `.env`:
   ```env
   NEWSAPI_KEY=...
   ```
5. Free tier: 100 requests/day

### Alpha Vantage

1. Go to https://alphavantage.co/
2. Get free API key
3. Add to `.env`:
   ```env
   ALPHA_VANTAGE_KEY=...
   ```
5. Free tier: 25 requests/day

### Finnhub

1. Go to https://finnhub.io/
2. Sign up for free account
3. Copy API key
4. Add to `.env`:
   ```env
   FINNHUB_API_KEY=...
   ```
5. Free tier: 60 requests/minute

---

## Troubleshooting

### Backend Issues

**Issue: `ModuleNotFoundError`**
```bash
# Solution: Reinstall dependencies
pip install -r requirements.txt
```

**Issue: `OpenAI API key not found`**
```bash
# Solution: Check .env file
cat .env | grep OPENAI_API_KEY
# Make sure it's set correctly
```

**Issue: `Vector store initialization failed`**
```bash
# Solution: Create data directory
mkdir -p data/faiss_index
mkdir -p data/chroma
```

**Issue: Port 8000 already in use**
```bash
# Solution: Change port in .env
PORT=8001

# Or kill process on port 8000
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux:
lsof -ti:8000 | xargs kill -9
```

### Frontend Issues

**Issue: `npm install` fails**
```bash
# Solution: Clear cache and retry
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

**Issue: Port 5173 already in use**
```bash
# Solution: Vite will auto-increment to 5174
# Or kill process:
# Windows: See above
# macOS/Linux: lsof -ti:5173 | xargs kill -9
```

**Issue: API requests fail (CORS)**
```bash
# Solution: Check backend CORS settings in config.py
# Make sure frontend URL is in CORS_ORIGINS list
```

### Docker Issues

**Issue: `docker-compose` not found**
```bash
# Solution: Use docker compose (v2)
docker compose up
```

**Issue: Containers won't start**
```bash
# Solution: Check logs
docker-compose logs backend
docker-compose logs frontend

# Rebuild
docker-compose down
docker-compose up --build
```

---

## Production Deployment

### Option 1: Traditional Server

#### Backend (Uvicorn + Nginx)

```bash
# Install production dependencies
pip install gunicorn

# Run with Gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app \
  --bind 0.0.0.0:8000 \
  --timeout 120

# Configure Nginx reverse proxy
# /etc/nginx/sites-available/intel-agent
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:5173;
    }

    location /api {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /ws {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

#### Frontend (Build + Serve)

```bash
# Build for production
npm run build

# Serve with any static server
npm install -g serve
serve -s dist -p 5173

# Or use Nginx to serve static files
```

### Option 2: Docker Swarm / Kubernetes

See `docker-compose.yml` for container configuration.

For Kubernetes deployment, create:
- Deployments for backend & frontend
- Services for routing
- ConfigMaps for environment
- Secrets for API keys
- PersistentVolumes for data

### Option 3: Cloud Platforms

#### AWS

- **EC2**: Traditional server setup
- **ECS**: Docker containers
- **Lambda**: Serverless (requires adaptation)
- **RDS**: PostgreSQL database
- **DocumentDB**: MongoDB compatible
- **ElastiCache**: Redis cache

#### Google Cloud

- **Cloud Run**: Serverless containers
- **GKE**: Kubernetes
- **Cloud SQL**: PostgreSQL
- **Firestore**: Document database

#### Azure

- **App Service**: Web apps
- **Container Instances**: Docker
- **AKS**: Kubernetes
- **PostgreSQL**: Managed database

### Environment Variables for Production

```env
DEBUG=false
HOST=0.0.0.0
PORT=8000

# Use production database URLs
DATABASE_URL=postgresql://user:pass@prod-db:5432/intel
MONGODB_URL=mongodb://prod-mongo:27017
REDIS_URL=redis://prod-redis:6379

# Add production frontend URL to CORS
CORS_ORIGINS=["https://yourdomain.com"]
```

### Security Checklist

- [ ] Change all default passwords
- [ ] Use HTTPS/TLS certificates
- [ ] Set strong secret keys
- [ ] Enable rate limiting
- [ ] Configure firewall rules
- [ ] Regular security updates
- [ ] Monitor API usage
- [ ] Backup databases regularly
- [ ] Use secrets manager for API keys
- [ ] Enable logging and monitoring

---

## Next Steps

1. ✅ Complete installation
2. ✅ Configure API keys
3. ✅ Run the application
4. 📚 Read the [README.md](README.md) for usage guide
5. 🧪 Try analyzing a company
6. 📄 Upload documents for RAG
7. 💬 Test the chat interface
8. 📊 Generate intelligence reports

---

## Support

For issues or questions:
- Check [Troubleshooting](#troubleshooting)
- Review [README.md](README.md)
- Open an issue on GitHub
- Contact: your.email@example.com

---

**Happy analyzing! 🚀**
