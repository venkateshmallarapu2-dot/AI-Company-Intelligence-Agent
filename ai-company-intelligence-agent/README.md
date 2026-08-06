# 🧠 AI Company Intelligence Agent

<div align="center">

**Autonomous Business Research & Analysis System**

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![React](https://img.shields.io/badge/React-18.0+-61DAFB.svg)](https://reactjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com)
[![LangChain](https://img.shields.io/badge/LangChain-Latest-orange.svg)](https://langchain.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

*Autonomous AI agents + RAG architecture + Real-time data = Comprehensive business intelligence*

</div>

---

## 📋 Overview

The **AI Company Intelligence Agent** is an advanced, autonomous system that researches, analyzes, and generates deep business intelligence reports about any company using:

- 🤖 **Multi-Agent Architecture** (LangGraph orchestration)
- 🔍 **RAG-Based Knowledge System** (FAISS/ChromaDB vector stores)
- 🌐 **Real-Time Data Collection** (Web scraping, APIs, news)
- 💬 **AI Chat Interface** (Context-aware Q&A)
- 📊 **Advanced Analytics** (SWOT, sentiment, competitive intelligence)

## ✨ Features

### 1. Multi-Agent System

Five specialized autonomous agents working in concert:

| Agent | Purpose |
|-------|---------|
| 🔬 **Research Agent** | Gathers company info from websites, Wikipedia, news |
| 💰 **Financial Agent** | Analyzes revenue, market cap, growth, funding |
| 🎯 **Competitor Agent** | Identifies competitors, compares products & strategies |
| 📈 **Sentiment Agent** | Analyzes news & opinions for reputation assessment |
| 📄 **Report Agent** | Generates professional intelligence reports |

### 2. RAG Architecture

- **Document Upload**: PDF, DOCX, TXT, CSV, XLSX
- **Semantic Search**: FAISS or ChromaDB vector stores
- **Chunking & Embedding**: Optimized for retrieval accuracy
- **Context-Aware Chat**: Ask questions about uploaded documents

### 3. Data Sources

- **Web Search**: Google (via Serper.dev) & DuckDuckGo
- **News Articles**: NewsAPI, GNews
- **Financial Data**: Alpha Vantage, Finnhub
- **Web Scraping**: BeautifulSoup, Playwright
- **Wikipedia**: Company profiles & backgrounds

### 4. Advanced Analytics

- ✅ SWOT Analysis
- 📊 Market Opportunity Assessment
- ⚠️ Risk Evaluation
- 📈 Growth Prediction
- 💡 Investment Insights
- 🌍 Industry Trend Analysis

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (React)                        │
│  ┌─────────┐  ┌──────────┐  ┌─────────┐  ┌──────────┐    │
│  │Dashboard│  │ Analysis │  │  Chat   │  │ Reports  │    │
│  └─────────┘  └──────────┘  └─────────┘  └──────────┘    │
└────────────────────┬────────────────────────────────────────┘
                     │ REST API + WebSocket
┌────────────────────┴────────────────────────────────────────┐
│                   Backend (FastAPI)                         │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           LangGraph Orchestrator                      │  │
│  │  ┌──────┐  ┌─────────┐  ┌──────────┐  ┌─────────┐  │  │
│  │  │Research│→│Financial│→│Competitor│→│Sentiment│   │  │
│  │  └──────┘  └─────────┘  └──────────┘  └─────────┘  │  │
│  │                       ↓                               │  │
│  │                  ┌────────┐                          │  │
│  │                  │ Report │                          │  │
│  │                  └────────┘                          │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
│  ┌──────────────────┐  ┌──────────────────────────────┐   │
│  │  RAG Pipeline    │  │   External Tools             │   │
│  │  ┌────────────┐  │  │  • Web Search (Serper)       │   │
│  │  │Vector Store│  │  │  • News Fetcher (NewsAPI)    │   │
│  │  │FAISS/Chroma│  │  │  • Financial Data (AV/FH)    │   │
│  │  │Embeddings  │  │  │  • Web Scraper (BS4)         │   │
│  │  └────────────┘  │  └──────────────────────────────┘   │
│  └──────────────────┘                                       │
└─────────────────────────────────────────────────────────────┘
                     ↓
    ┌────────────────────────────────────┐
    │  LLM (GPT-4 / Claude / Llama)     │
    └────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.11+**
- **Node.js 18+**
- **Git**
- **API Keys** (OpenAI or Anthropic)

### Installation

#### 1. Clone Repository

```bash
git clone https://github.com/yourusername/ai-company-intelligence-agent.git
cd ai-company-intelligence-agent
```

#### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp ../.env.example ../.env
# Edit .env and add your API keys
```

#### 3. Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install
```

#### 4. Configure API Keys

Edit `.env` file:

```bash
# Required
OPENAI_API_KEY=sk-...  # Get from platform.openai.com
LLM_PROVIDER=openai

# Optional but recommended
SERPER_API_KEY=...     # Get from serper.dev
NEWSAPI_KEY=...        # Get from newsapi.org
ALPHA_VANTAGE_KEY=...  # Get from alphavantage.co
```

---

## 🎬 Running the Application

### Option 1: Development Mode (Recommended)

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

Access the application at **http://localhost:5173**

API documentation at **http://localhost:8000/docs**

### Option 2: Docker Compose

```bash
docker-compose up --build
```

Access the application at **http://localhost:5173**

---

## 📖 Usage Guide

### 1. Company Analysis

1. Navigate to **Home** or **Analysis** page
2. Enter a company name (e.g., "Tesla", "Microsoft", "OpenAI")
3. Click **Analyze**
4. Wait 1-2 minutes for multi-agent analysis
5. Review:
   - Company Overview
   - Financial Metrics
   - Competitive Landscape
   - Sentiment Analysis
   - Full Intelligence Report

### 2. Chat Interface

1. Go to **Analysis** page after running an analysis
2. Open the chat panel (if available in your implementation)
3. Ask questions like:
   - "What are Tesla's main competitive advantages?"
   - "Analyze the financial health of the company"
   - "Who are the top 3 competitors?"
   - "What are the biggest risks?"

### 3. Document Upload

1. Navigate to **Upload** section
2. Drag & drop or select files (PDF, DOCX, TXT, CSV, XLSX)
3. System will:
   - Extract text
   - Chunk content
   - Generate embeddings
   - Store in vector database
4. Ask questions about uploaded documents via chat

### 4. Reports

1. After analysis, go to **Reports** page
2. View structured report with:
   - Executive Summary
   - SWOT Analysis
   - Strategic Recommendations
   - Market Opportunity Assessment
   - Risk Analysis

---

## 🔧 Configuration

### LLM Providers

**OpenAI (Recommended)**
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4-turbo-preview
```

**Anthropic Claude**
```env
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-3-sonnet-20240229
```

**Ollama (Local, Free)**
```env
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3
```

### Vector Store

**FAISS (Faster, Local)**
```env
VECTOR_STORE_TYPE=faiss
FAISS_INDEX_PATH=./data/faiss_index
```

**ChromaDB (Persistent, Better Filtering)**
```env
VECTOR_STORE_TYPE=chroma
CHROMA_PERSIST_DIR=./data/chroma
```

---

## 🧪 API Examples

### Analyze Company

```bash
curl -X POST http://localhost:8000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "company_name": "Tesla",
    "analysis_types": ["general"],
    "include_competitors": true
  }'
```

### Chat

```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is Tesla's business strategy?",
    "company_context": "Tesla"
  }'
```

### Upload Document

```bash
curl -X POST http://localhost:8000/api/v1/documents/upload \
  -F "file=@annual_report_2023.pdf" \
  -F "company_name=Tesla" \
  -F "document_type=annual_report"
```

---

## 📁 Project Structure

```
ai-company-intelligence-agent/
├── backend/
│   ├── agents/              # Specialized AI agents
│   │   ├── research_agent.py
│   │   ├── financial_agent.py
│   │   ├── competitor_agent.py
│   │   ├── sentiment_agent.py
│   │   └── report_agent.py
│   ├── rag/                 # RAG pipeline
│   │   ├── document_processor.py
│   │   ├── embeddings.py
│   │   └── vector_store.py
│   ├── tools/               # External data tools
│   │   ├── web_search.py
│   │   ├── news_fetcher.py
│   │   ├── financial_data.py
│   │   └── web_scraper.py
│   ├── graph/               # LangGraph orchestration
│   │   └── intelligence_graph.py
│   ├── api/                 # FastAPI routes
│   │   ├── routes.py
│   │   └── websocket.py
│   ├── models/              # Pydantic schemas
│   ├── config.py            # Configuration
│   └── main.py              # App entry point
│
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/           # Main pages
│   │   ├── store/           # Redux store
│   │   ├── services/        # API & WebSocket
│   │   └── hooks/           # Custom hooks
│   ├── public/
│   └── package.json
│
├── docker-compose.yml       # Docker orchestration
├── .env.example             # Environment template
└── README.md                # This file
```

---

## 🛠️ Technology Stack

### Backend
- **Framework**: FastAPI
- **AI/LLM**: LangChain, LangGraph
- **Vector DB**: FAISS, ChromaDB
- **Embeddings**: OpenAI, HuggingFace
- **NLP**: NLTK, TextBlob, Transformers
- **Data**: Pandas, NumPy
- **Web**: BeautifulSoup, Playwright, Requests

### Frontend
- **Framework**: React 18
- **UI**: Tailwind CSS
- **State**: Redux Toolkit
- **Routing**: React Router
- **HTTP**: Axios
- **Markdown**: React-Markdown
- **Charts**: Recharts
- **Notifications**: React-Hot-Toast

### Infrastructure
- **API**: REST + WebSocket
- **Databases**: PostgreSQL, MongoDB, Redis
- **Containers**: Docker, Docker Compose
- **Server**: Uvicorn

---

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **LangChain** - AI orchestration framework
- **OpenAI** - GPT models
- **Anthropic** - Claude models
- **FastAPI** - Modern Python web framework
- **React** - UI library

---

## 📞 Support

For issues, questions, or suggestions:

- Open an [Issue](https://github.com/yourusername/ai-company-intelligence-agent/issues)
- Email: your.email@example.com

---

<div align="center">

**Built with ❤️ using AI + Python + React**

⭐ Star this repo if you find it useful!

</div>
