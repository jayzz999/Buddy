# Buddy - System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Streamlit Frontend                      │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │ File Upload │  │ Chat Interface│  │ Settings Panel   │  │
│  └─────────────┘  └──────────────┘  └──────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                   Buddy Core Engine                     │
│                                                             │
│  ┌────────────────────────────────────────────────────┐   │
│  │  1. PDF Processing Pipeline                        │   │
│  │     ├─ PyPDFLoader (Extract text from PDFs)        │   │
│  │     ├─ RecursiveCharacterTextSplitter             │   │
│  │     └─ Chunk documents (1000 chars, 200 overlap)  │   │
│  └────────────────────────────────────────────────────┘   │
│                         │                                   │
│                         ▼                                   │
│  ┌────────────────────────────────────────────────────┐   │
│  │  2. Vector Store (FAISS)                           │   │
│  │     ├─ OpenAI Embeddings (text-embedding-3-small)  │   │
│  │     ├─ Store document chunks as vectors            │   │
│  │     └─ Fast similarity search (Top-K retrieval)    │   │
│  └────────────────────────────────────────────────────┘   │
│                         │                                   │
│                         ▼                                   │
│  ┌────────────────────────────────────────────────────┐   │
│  │  3. Language Detection                             │   │
│  │     └─ langdetect (Auto-detect user input lang)    │   │
│  └────────────────────────────────────────────────────┘   │
│                         │                                   │
│                         ▼                                   │
│  ┌────────────────────────────────────────────────────┐   │
│  │  4. Conversational Retrieval Chain                 │   │
│  │     ├─ ConversationBufferMemory                    │   │
│  │     ├─ Retriever (K=6 chunks)                      │   │
│  │     ├─ Custom System Prompt                        │   │
│  │     └─ LLM (GPT-4o / Claude-3.5-Sonnet)           │   │
│  └────────────────────────────────────────────────────┘   │
│                         │                                   │
│                         ▼                                   │
│  ┌────────────────────────────────────────────────────┐   │
│  │  5. Response Generation                            │   │
│  │     ├─ Generate answer in detected language        │   │
│  │     ├─ Include source citations                    │   │
│  │     └─ Maintain conversation context               │   │
│  └────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                  External API Services                      │
│  ┌──────────────────┐         ┌──────────────────────┐     │
│  │  OpenAI API      │         │  Anthropic API       │     │
│  │  - Embeddings    │         │  - Claude Models     │     │
│  │  - GPT Models    │         │                      │     │
│  └──────────────────┘         └──────────────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. PDF Processing Pipeline

**Input:** Multiple PDF files
**Process:**
- Extracts text from each page
- Adds metadata (source file, page number)
- Splits into manageable chunks
- Preserves context with overlap

**Output:** List of text chunks with metadata

---

### 2. Vector Store (FAISS)

**Purpose:** Fast semantic search
**Process:**
- Converts text chunks to embeddings (vectors)
- Stores in FAISS index for similarity search
- Retrieves most relevant chunks for queries

**Configuration:**
- Embedding Model: `text-embedding-3-small` (OpenAI)
- Retrieval: Top 6 chunks per query
- Distance Metric: Cosine similarity

---

### 3. Language Detection

**Purpose:** Multilingual support
**Process:**
- Detects language of user input using `langdetect`
- Adds language hint to system prompt
- Ensures response in same language

**Supported Languages:**
- English, Spanish, French, German, Italian
- Hindi, Chinese, Japanese, Korean
- Arabic, Portuguese, Russian, and more

---

### 4. Conversational Retrieval Chain

**Components:**

```
User Query
    ↓
┌─────────────────────┐
│ Conversation Memory │ ← Stores chat history
└─────────────────────┘
    ↓
┌─────────────────────┐
│ Vector Retriever    │ ← Finds relevant chunks
└─────────────────────┘
    ↓
┌─────────────────────┐
│ System Prompt       │ ← Adds instructions
└─────────────────────┘
    ↓
┌─────────────────────┐
│ LLM Processing      │ ← Generates answer
└─────────────────────┘
    ↓
Response + Sources
```

**Memory Type:** `ConversationBufferMemory`
- Stores full conversation history
- Enables context-aware responses
- Handles pronouns ("it", "this", "that")

---

### 5. LLM Configuration

**Models Supported:**

| Provider   | Models                                      |
|------------|---------------------------------------------|
| OpenAI     | gpt-4o, gpt-4-turbo, gpt-3.5-turbo         |
| Anthropic  | claude-3-5-sonnet, claude-3-opus, claude-3-sonnet |

**Settings:**
- Temperature: 0.1 (low for factual accuracy)
- System Prompt: Custom instructions for technical support
- Return Sources: Yes (with page numbers)

---

## Data Flow

### Query Processing Flow

```
1. User Input
   "Does the Robovac work on carpets?"
        ↓
2. Language Detection
   Detected: English
        ↓
3. Memory Retrieval
   Previous context: User asked about "Robovac"
        ↓
4. Vector Search
   Query embedding → FAISS → Top 6 relevant chunks
        ↓
5. Context Assembly
   Chunks: [Chunk 1: "The Robovac features..."]
           [Chunk 2: "Surface compatibility: carpets, hardwood..."]
           [Chunk 3: "Suction power adjusts automatically..."]
        ↓
6. LLM Processing
   System Prompt + Context + Chat History + Question
        ↓
7. Response Generation
   "Yes, the Robovac works on carpets. It features automatic
    suction adjustment for optimal performance on carpet surfaces."
        ↓
8. Source Citation
   Sources: [Robovac Manual, Page 12]
            [Robovac Manual, Page 8]
```

---

## Hallucination Prevention Strategy

### 1. Low Temperature
- Set to 0.1 for deterministic, factual responses
- Reduces creative extrapolation

### 2. Explicit System Instructions
```
"If a specific technical detail is NOT explicitly mentioned
in the documents, you MUST state: 'I cannot find that
specific detail in the available documents.'"
```

### 3. Source-Grounded Responses
- Every answer backed by retrieved chunks
- Source citations displayed to user
- Traceability to original document

### 4. Context-Only Responses
```python
System Prompt: "Answer based ONLY on the provided context
from technical manuals. NEVER make assumptions or provide
information not present in the context."
```

---

## Comparison Feature Architecture

### Comparison Request Detection
```
User Query: "How does Model A compare to Model B?"
        ↓
Vector Search: Retrieves chunks for BOTH models
        ↓
LLM Processing: Identifies comparison request
        ↓
Response Format: Structured comparison table
```

### Comparison Output Format
```markdown
**Comparison: Model A vs Model B**

Feature      | Model A        | Model B
-------------|----------------|----------------
Battery Life | 120 minutes    | 90 minutes
Suction Power| 2000 Pa        | Not specified
Weight       | 3.5 kg         | 4.2 kg

**Summary:** Model A has longer battery life and is lighter,
but Model B's suction power is not specified in the documents.
```

---

## Memory Management

### Conversation Buffer
```python
ConversationBufferMemory(
    memory_key="chat_history",
    return_messages=True,
    output_key="answer"
)
```

**Stores:**
- All user questions
- All assistant responses
- Enables multi-turn conversations

**Example:**
```
Turn 1:
User: "Tell me about the door lock"
Bot: [Response about door lock]

Turn 2:
User: "Does it have battery backup?"
Bot: [Knows "it" = door lock from Turn 1]

Turn 3:
User: "What colors?"
Bot: [Still knows context = door lock]
```

---

## Multilingual Processing

### Detection → Response Pipeline

```
Input: "यह कार्पेट पर काम करता है?"
   ↓
Language Detection: Hindi (hi)
   ↓
Enhanced Query: "यह कार्पेट पर काम करता है?
                 [Respond in the same language]"
   ↓
Retrieval: English document chunks
   ↓
LLM: Processes English context + Hindi query
   ↓
Output: "हाँ, Robovac कार्पेट पर काम करता है।"
```

**Key Feature:** Cross-lingual retrieval
- Documents can be in English
- Questions in any language
- Answers in question's language

---

## Performance Characteristics

| Operation              | Time      | Notes                          |
|------------------------|-----------|--------------------------------|
| PDF Upload & Process   | 2-5s      | Per document (depends on size) |
| Vector Store Creation  | 1-3s      | One-time per session          |
| Query Response         | 1-3s      | Depends on model selection    |
| Language Detection     | <100ms    | Near-instant                   |
| Memory Retrieval       | <50ms     | In-memory operation           |

---

## Security & Privacy

### Data Flow Security
```
User's Computer
    ↓ (Uploaded PDFs)
Local Memory (Temporary)
    ↓ (Text Chunks)
OpenAI/Anthropic API (Embeddings & LLM)
    ↓ (Responses)
User's Browser
```

**No Persistent Storage:**
- PDFs stored in memory only
- Vector store in RAM (not disk)
- Cleared on session end

**API Security:**
- API keys from environment variables
- TLS encryption for API calls
- No data logging by default

---

## Scalability Considerations

### Current Architecture
- **Deployment:** Single-user Streamlit app
- **Concurrency:** One user per instance
- **Vector Store:** In-memory FAISS

### Production Scaling Options

**Option 1: Streamlit Cloud**
- Deploy to Streamlit Cloud
- Automatic scaling for multiple users
- Shared vector store per deployment

**Option 2: Containerization**
- Docker container
- Deploy to AWS ECS/Fargate
- Horizontal scaling with load balancer

**Option 3: Persistent Vector Store**
- Switch to ChromaDB with disk persistence
- Save processed documents
- Faster subsequent sessions

---

## Technology Choices Rationale

| Technology | Why Chosen |
|------------|------------|
| **Streamlit** | Fast UI development, perfect for demos, clean interface |
| **LangChain** | Industry-standard RAG framework, great abstractions |
| **FAISS** | Fastest vector similarity search, local deployment |
| **OpenAI/Anthropic** | Best-in-class LLMs, reliable APIs |
| **langdetect** | Lightweight, accurate language detection |
| **PyPDFLoader** | Robust PDF parsing, preserves metadata |

---

## Future Enhancement Possibilities

1. **Persistent Vector Store**
   - Save indexed documents between sessions
   - Faster startup for repeat use

2. **Multi-User Support**
   - User authentication
   - Per-user document libraries

3. **Advanced Analytics**
   - Track most-asked questions
   - Identify knowledge gaps

4. **Export Capabilities**
   - Download Q&A history
   - Generate sales call summaries

5. **Integration APIs**
   - REST API for external systems
   - CRM integration (Salesforce, HubSpot)

---

**This architecture ensures accurate, fast, and trustworthy responses for your Sales Demo Team.**
