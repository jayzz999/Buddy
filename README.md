# 🤖 Buddy — Technical Support RAG Agent

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.31-FF4B4B?logo=streamlit&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-0.1-1C3C3C?logo=langchain&logoColor=white)
![FAISS](https://img.shields.io/badge/FAISS-Vector_Store-0467DF)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o-412991?logo=openai&logoColor=white)
![Anthropic](https://img.shields.io/badge/Anthropic-Claude_3.5-D97757)
![License](https://img.shields.io/badge/License-MIT-green)

> **AI-powered technical support agent for sales teams — instant, accurate answers from product documentation with zero hallucinations.**

**Author:** Jayanth — BITS Pilani Dubai Campus

---

## 🎯 What It Does

**Buddy** is a RAG (Retrieval-Augmented Generation) chatbot that ingests technical PDF manuals and answers sales team questions in real-time. Upload product specs, ask anything, get cited answers — in any language.

### Key Capabilities

| Feature | Description |
|:--------|:-----------|
| 📚 **Multi-Document Ingestion** | Upload multiple PDFs simultaneously, auto-indexed with FAISS |
| 💬 **Conversational Memory** | Remembers context — "it", "this", "that" resolve correctly |
| 🌍 **Multilingual** | Auto-detects language and responds in the same language (50+ supported) |
| ⚖️ **Comparative Analysis** | Side-by-side product comparisons with structured tables |
| 🚫 **Zero Hallucinations** | Only answers from uploaded docs; says "I cannot find..." when info is missing |
| 📎 **Source Citations** | Every answer includes document name + page number |

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────┐
│                    BUDDY RAG PIPELINE                    │
│                                                          │
│  📄 PDF Upload (multiple files)                          │
│       │                                                  │
│       ▼                                                  │
│  ┌──────────┐    ┌──────────────┐    ┌───────────────┐   │
│  │ PyPDF    │───▶│ Recursive    │───▶│    FAISS      │   │
│  │ Loader   │    │ Text Split   │    │ Vector Store  │   │
│  │          │    │ (1000 chars, │    │ (embeddings)  │   │
│  │          │    │  200 overlap)│    │               │   │
│  └──────────┘    └──────────────┘    └───────┬───────┘   │
│                                              │           │
│  💬 User Question                            │           │
│       │                                      │           │
│       ▼                                      ▼           │
│  ┌──────────────┐    ┌───────────────────────────────┐   │
│  │  Language     │    │  Conversational Retrieval     │   │
│  │  Detection    │    │  Chain (LangChain)            │   │
│  │  (langdetect) │───▶│                               │   │
│  └──────────────┘    │  • Memory: ConversationBuffer  │   │
│                      │  • Retriever: Top-6 chunks     │   │
│  ┌──────────────┐    │  • LLM: GPT-4o / Claude 3.5   │   │
│  │  Chat History │───▶│                               │   │
│  │  (Memory)     │    └───────────────┬───────────────┘   │
│  └──────────────┘                    │                   │
│                                      ▼                   │
│                          ┌───────────────────┐           │
│                          │  Answer + Sources  │           │
│                          │  (in user's lang)  │           │
│                          └───────────────────┘           │
└──────────────────────────────────────────────────────────┘
```

---

## ⚙️ Tech Stack

| Component | Technology |
|:----------|:-----------|
| **Frontend** | Streamlit 1.31 (custom CSS) |
| **RAG Framework** | LangChain 0.1.10 |
| **Vector Store** | FAISS (CPU, fast similarity search) |
| **Embeddings** | OpenAI `text-embedding-3-small` |
| **LLM (OpenAI)** | GPT-4o, GPT-4-Turbo, GPT-3.5-Turbo |
| **LLM (Anthropic)** | Claude 3.5 Sonnet, Claude 3 Opus |
| **PDF Processing** | PyPDF + PyPDFium2 |
| **Language Detection** | langdetect (50+ languages) |
| **Memory** | LangChain ConversationBufferMemory |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- OpenAI API key **or** Anthropic API key

### Installation

```bash
# Clone the repository
git clone https://github.com/jayzz999/Buddy.git
cd Buddy

# Install dependencies
pip install -r requirements.txt

# Configure API keys
cp .env.example .env
# Edit .env and add your key(s):
#   OPENAI_API_KEY=sk-your-key-here
#   ANTHROPIC_API_KEY=sk-ant-your-key-here
```

### Run

```bash
streamlit run main.py
```

Opens at `http://localhost:8501`

---

## 📖 How to Use

### 1. Upload Documents
Upload one or more technical PDF manuals via the sidebar → click **Process Documents**.

### 2. Select Model
Choose your provider (OpenAI / Anthropic) and model in the sidebar.

### 3. Ask Questions

**Product Specs:**
```
"What is the battery life?"
"Does it support WiFi?"
"What are the dimensions?"
```

**Contextual Follow-ups:**
```
User: "Tell me about the Robovac"
Bot:  [Provides info]
User: "Does it work on carpets?"   ← Bot remembers "it" = Robovac
```

**Comparisons:**
```
"How does Model X compare to Model Y?"
"Which has better suction power?"
```

**Multilingual:**
```
"यह कार्पेट पर काम करता है?" → Answer in Hindi
"¿Funciona en alfombras?"     → Answer in Spanish
```

### 4. Verify Sources
Every answer shows document name + page number in an expandable **Sources** section.

---

## 📁 Project Structure

```
buddy/
├── main.py                  # Core Streamlit application (462 lines)
├── requirements.txt         # 26 Python dependencies
├── run.sh                   # Quick-start script
├── test_installation.py     # Dependency verification
├── .env.example             # API key template
├── README.md                # This file
├── QUICKSTART.md            # 5-minute setup guide
├── ARCHITECTURE.md          # System architecture details
├── DEMO_GUIDE.md            # Sales demo walkthrough
└── PROJECT_SUMMARY.md       # Delivery checklist
```

---

## 🔧 Configuration

| Setting | Value | Location |
|:--------|:------|:---------|
| Chunk Size | 1,000 chars | `main.py` → `create_vector_store()` |
| Chunk Overlap | 200 chars | `main.py` → `create_vector_store()` |
| Top-K Retrieval | 6 chunks | `main.py` → `initialize_conversation_chain()` |
| LLM Temperature | 0.1 | `main.py` → `initialize_conversation_chain()` |
| Embedding Model | `text-embedding-3-small` | `main.py` → `create_vector_store()` |

---

## 💡 Example Use Cases

### Multi-Product Support
Upload manuals for Smart Door Lock, Robot Vacuum, Air Purifier — Buddy searches the right manual for each question.

### Competitive Comparison
Upload your product spec + competitor spec — ask "How does ours compare?" and get a structured comparison table.

### International Sales Calls
Sales agent gets a question in Hindi → Buddy detects the language, searches documents, responds in Hindi with source citations.

---

## ⚠️ Limitations & Handling

| Scenario | Behavior |
|:---------|:---------|
| Missing information | States: *"I cannot find that specific detail in the available documents"* |
| Ambiguous question | Uses conversational memory to infer context |
| Multiple products | Retrieves from all uploaded documents |
| Language mismatch | Auto-detects and responds in user's language |
| No documents | Prompts user to upload PDFs first |

---

## 🔒 Security & Privacy

- All processing happens locally (your environment)
- Documents stored in memory only (not persisted to disk)
- API calls only to OpenAI/Anthropic — no third parties
- No data logged or transmitted elsewhere

---

## 📊 Performance

| Metric | Value |
|:-------|:------|
| PDF Load Time | 2–5 sec per document |
| Query Response | 1–3 sec (model-dependent) |
| Concurrent Users | Single-user (Streamlit default) |
| Scaling | Streamlit Cloud, Docker, or internal server |

---

## 🚢 Deployment Options

### Streamlit Cloud
```bash
# Push to GitHub, then deploy at share.streamlit.io
# Add API keys in Streamlit Cloud secrets
```

### Docker
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["streamlit", "run", "main.py"]
```

### Internal Server
```bash
streamlit run main.py --server.port 8080 --server.address 0.0.0.0
```

---

## 📦 Dependencies

```
streamlit==1.31.1        langchain==0.1.10
langchain-openai==0.0.8  langchain-anthropic==0.1.4
faiss-cpu==1.7.4         chromadb==0.4.22
openai==1.12.0           anthropic==0.18.1
pypdf==4.0.1             pypdfium2==4.26.0
langdetect==1.0.9        python-dotenv==1.0.1
tiktoken==0.6.0
```

---

## 🙏 Acknowledgments

- **LangChain** — RAG framework and conversational retrieval
- **FAISS** (Meta) — Fast similarity search
- **Streamlit** — Rapid UI prototyping
- **OpenAI / Anthropic** — LLM providers

---

> **Built for sales teams who need instant, accurate technical answers — with zero hallucinations.**
