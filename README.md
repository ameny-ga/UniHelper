# UniHelp — AI Assistant for University Administrative Services

> **Institut International de Technologie / NAU**
> AI assistant that answers student questions grounded in official university documents.

## 🎯 What is UniHelp?

UniHelp is an AI-powered assistant that helps university students with administrative questions (registration, certificates, scholarships, internships, etc.) by using **Retrieval-Augmented Generation (RAG)** to ground all answers in official university documents.

**Key Features:**
- 💬 **Chat Assistant** — Ask questions, get grounded answers with source citations
- 📄 **Document Management** — Upload and index university documents (PDF, DOCX, TXT)
- ✉️ **Email Generator** — Generate formal administrative emails

---

## 🏗️ Architecture

```
Frontend (React/Vite)     →   FastAPI Backend   →   RAG Pipeline   →   FAISS Vector DB
   Port 5173                    Port 8000            ↓                   Local storage
                                                OpenAI API
                                              (Embeddings + LLM)
```

See [ARCHITECTURE.md](./ARCHITECTURE.md) for detailed technical explanation.

---

## ⚡ Quick Start

### Prerequisites

- **Python 3.10+**
- **Node.js 18+** and npm
- **OpenAI API key** — get one at [platform.openai.com/api-keys](https://platform.openai.com/api-keys)

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Start the server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: `http://localhost:8000`
API docs: `http://localhost:8000/docs`

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

Frontend will be available at: `http://localhost:5173`

### 3. Usage

1. **Upload Documents** — Go to "Documents" tab, upload your university PDFs/DOCX/TXT files
2. **Ask Questions** — Go to "Chat" tab, ask any administrative question
3. **Generate Emails** — Go to "Email" tab, fill in the form and generate formal emails

---

## 📁 Project Structure

```
UniHelper/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── config.py              # Environment variables & settings
│   │   ├── document_loader.py     # PDF/DOCX/TXT parsing
│   │   ├── chunker.py             # Token-based chunking with overlap
│   │   ├── embedder.py            # OpenAI embeddings API
│   │   ├── vector_store.py        # FAISS index management
│   │   ├── rag_pipeline.py        # Retrieval + LLM orchestration
│   │   ├── prompt_templates.py    # System prompts (anti-hallucination)
│   │   ├── email_generator.py     # Email generation via LLM
│   │   └── routers/
│   │       ├── __init__.py
│   │       ├── chat.py            # POST /api/chat
│   │       ├── documents.py       # Document management endpoints
│   │       └── email.py           # POST /api/email/generate
│   ├── main.py                    # FastAPI entry point
│   ├── requirements.txt
│   ├── .env.example
│   └── .gitignore
├── frontend/
│   ├── src/
│   │   ├── main.jsx               # React entry point
│   │   ├── App.jsx                # Root component + routing
│   │   ├── index.css              # Design system (CSS variables)
│   │   ├── pages/
│   │   │   ├── ChatPage.jsx       # Chat interface
│   │   │   ├── DocumentsPage.jsx  # Document management
│   │   │   └── EmailPage.jsx      # Email generator
│   │   └── services/
│   │       └── api.js             # API service layer
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
├── ARCHITECTURE.md
├── DEMO_SCRIPT.md
└── README.md
```

---

## 💰 Cost Considerations

| Action | Cost (OpenAI) |
|--------|---------------|
| Embed 1 document (20 pages) | ~$0.0002 |
| 1 chat query (gpt-4o-mini) | ~$0.001 |
| 1 email generation | ~$0.001 |
| 100 queries/day for 1 month | ~$3 |

**Recommendation:** Use `gpt-4o-mini` for the best cost/quality ratio.

---

## ⚠️ Limitations

1. **API Key Required** — The system requires a valid OpenAI API key and incurs real costs
2. **Scanned PDFs** — PDFs that are scanned images (not text) won't be parsed (would need OCR)
3. **No User Authentication** — This MVP has no login system
4. **In-Memory Chat History** — Conversation resets on page reload
5. **Single Language** — Optimized for French; works in English but prompts are in French
6. **No Concurrent Re-indexing** — Re-index operations block other index operations

---

## 🔒 Security

- CORS restricted to configured origins (not wildcard `*`)
- Environment variables for all secrets (never hardcoded)
- Input length validation on all endpoints
- System prompt hardcoded (not user-controllable)
- No sensitive data exposed to frontend

---

## 🚀 Roadmap

1. **User Authentication** — add login/registration
2. **Persistent Chat History** — store conversations in database
3. **Multi-language Support** — Arabic, English alongside French
4. **OCR Integration** — handle scanned PDF documents
5. **Admin Dashboard** — analytics on common questions
6. **Web Scraping** — auto-ingest university website content
7. **Feedback Loop** — let students rate answers to improve quality
8. **Deployment** — Docker + cloud hosting for institution-wide access

---

## 📄 License

This project was developed for the IIT/NAU AI Challenge.
