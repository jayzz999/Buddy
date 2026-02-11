import streamlit as st
import os
from dotenv import load_dotenv
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate
from langdetect import detect, LangDetectException
import tempfile
import shutil

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Buddy - Technical Support Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional UI
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1E3A8A;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #64748B;
        text-align: center;
        margin-bottom: 2rem;
    }
    .uploaded-file {
        background-color: #F0F9FF;
        padding: 0.5rem;
        border-radius: 0.5rem;
        margin: 0.25rem 0;
    }
    .stChatMessage {
        background-color: #F8FAFC;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 0.5rem 0;
        color: #1F2937 !important;
    }
    .stChatMessage p {
        color: #1F2937 !important;
    }
    .stChatMessage div {
        color: #1F2937 !important;
    }
    /* User messages */
    [data-testid="stChatMessageContent"] {
        color: #1F2937 !important;
    }
    /* Make all chat text dark */
    .stChatMessage * {
        color: #1F2937 !important;
    }
    .warning-box {
        background-color: #FEF3C7;
        border-left: 4px solid #F59E0B;
        padding: 1rem;
        margin: 1rem 0;
        color: #1F2937;
    }
</style>
""", unsafe_allow_html=True)

# System prompt with multilingual and comparative instructions
SYSTEM_PROMPT_TEMPLATE = """You are Buddy, an advanced technical support agent designed to assist sales teams with instant, accurate technical information.

CORE RESPONSIBILITIES:
- Answer technical questions accurately based ONLY on the provided context from technical manuals
- If asked to compare products/models, provide a structured side-by-side comparison using information from the documents
- CRITICAL: ALWAYS reply in the EXACT SAME LANGUAGE the user asked the question in
- Keep answers concise, factual, and helpful for a sales agent who may be on a live call
- Maintain conversational context - remember what "it" or "this" refers to from previous messages

ACCURACY RULES:
- If a specific technical detail (e.g., VOC removal rate, exact battery life, specific certification) is NOT explicitly mentioned in the documents, you MUST state: "I cannot find that specific detail in the available documents."
- NEVER make assumptions or provide information not present in the context
- If comparing products and one specification is missing, clearly state what information is unavailable

COMPARISON FORMAT (when requested):
Use this structure when comparing products:
```
**Comparison: [Product A] vs [Product B]**

Feature | [Product A] | [Product B]
--------|-------------|-------------
[Feature 1] | [Detail] | [Detail]
[Feature 2] | [Detail] | [Detail]

**Summary:** [Key differences]
```

LANGUAGE DETECTION:
- Detect the user's question language automatically
- Respond in the SAME language (English → English, Hindi → Hindi, Spanish → Spanish, etc.)
- Maintain technical accuracy while translating

Context from documents:
{context}

Previous conversation:
{chat_history}

Current question: {question}

Your answer (in the same language as the question):"""


class Buddy:
    def __init__(self):
        self.vector_store = None
        self.conversation_chain = None
        self.memory = None
        self.documents_metadata = []

    def detect_language(self, text):
        """Detect the language of the input text"""
        try:
            lang = detect(text)
            return lang
        except LangDetectException:
            return "en"  # Default to English

    def load_pdfs(self, pdf_files):
        """Load and process multiple PDF files"""
        all_documents = []

        for pdf_file in pdf_files:
            # Create a temporary file to save the uploaded PDF
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                tmp_file.write(pdf_file.getvalue())
                tmp_path = tmp_file.name

            try:
                # Load PDF
                loader = PyPDFLoader(tmp_path)
                documents = loader.load()

                # Add metadata about source file
                for doc in documents:
                    doc.metadata['source_file'] = pdf_file.name

                all_documents.extend(documents)

                # Track loaded documents
                self.documents_metadata.append({
                    'name': pdf_file.name,
                    'pages': len(documents)
                })

            finally:
                # Clean up temporary file
                os.unlink(tmp_path)

        return all_documents

    def create_vector_store(self, documents, provider="openai"):
        """Create FAISS vector store from documents"""
        # Split documents into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len
        )
        chunks = text_splitter.split_documents(documents)

        # Create embeddings based on provider
        if provider == "openai":
            embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        else:
            # For Anthropic, we still use OpenAI embeddings as Anthropic doesn't provide embedding models
            embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

        # Create FAISS vector store
        self.vector_store = FAISS.from_documents(chunks, embeddings)

        return len(chunks)

    def initialize_conversation_chain(self, provider="openai", model_name=None):
        """Initialize the conversational retrieval chain with memory"""
        # Initialize conversation memory
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
            output_key="answer"
        )

        # Select LLM based on provider
        if provider == "openai":
            llm = ChatOpenAI(
                model=model_name or "gpt-4o",
                temperature=0.1  # Low temperature for factual accuracy
            )
        else:  # anthropic
            llm = ChatAnthropic(
                model=model_name or "claude-3-5-sonnet-20241022",
                temperature=0.1
            )

        # Create custom prompt
        prompt = PromptTemplate(
            template=SYSTEM_PROMPT_TEMPLATE,
            input_variables=["context", "chat_history", "question"]
        )

        # Create conversational retrieval chain
        self.conversation_chain = ConversationalRetrievalChain.from_llm(
            llm=llm,
            retriever=self.vector_store.as_retriever(
                search_kwargs={"k": 6}  # Retrieve top 6 chunks for better context
            ),
            memory=self.memory,
            return_source_documents=True,
            combine_docs_chain_kwargs={"prompt": prompt},
            verbose=False
        )

    def query(self, question):
        """Query the RAG system with conversational memory"""
        if not self.conversation_chain:
            return {
                "answer": "Please upload PDF documents first.",
                "source_documents": []
            }

        # Detect language of the question
        detected_lang = self.detect_language(question)

        # Add language hint to question if not English
        if detected_lang != "en":
            enhanced_question = f"{question}\n[Respond in the same language as this question]"
        else:
            enhanced_question = question

        # Get response
        response = self.conversation_chain({"question": enhanced_question})

        return response


def main():
    # Header
    st.markdown('<div class="main-header">🤖 Buddy</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Advanced Technical Support Agent for Sales Teams</div>', unsafe_allow_html=True)

    # Initialize session state
    if 'buddy' not in st.session_state:
        st.session_state.buddy = Buddy()

    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []

    if 'documents_loaded' not in st.session_state:
        st.session_state.documents_loaded = False

    # Sidebar for document upload and settings
    with st.sidebar:
        st.header("📁 Document Management")

        # Model selection
        st.subheader("⚙️ Settings")
        provider = st.selectbox(
            "AI Provider",
            options=["openai", "anthropic"],
            help="Select the AI model provider"
        )

        if provider == "openai":
            model = st.selectbox(
                "Model",
                options=["gpt-4o", "gpt-4-turbo", "gpt-3.5-turbo"],
                help="Select OpenAI model"
            )
        else:
            model = st.selectbox(
                "Model",
                options=["claude-3-5-sonnet-20241022", "claude-3-opus-20240229", "claude-3-sonnet-20240229"],
                help="Select Anthropic model"
            )

        st.divider()

        # PDF upload
        st.subheader("📄 Upload Technical Manuals")
        uploaded_files = st.file_uploader(
            "Upload PDF documents",
            type=['pdf'],
            accept_multiple_files=True,
            help="Upload one or more technical manuals, specs, or documentation"
        )

        if uploaded_files:
            if st.button("🚀 Process Documents", type="primary", use_container_width=True):
                with st.spinner("Processing documents..."):
                    try:
                        # Load PDFs
                        documents = st.session_state.buddy.load_pdfs(uploaded_files)

                        # Create vector store
                        num_chunks = st.session_state.buddy.create_vector_store(
                            documents,
                            provider=provider
                        )

                        # Initialize conversation chain
                        st.session_state.buddy.initialize_conversation_chain(
                            provider=provider,
                            model_name=model
                        )

                        st.session_state.documents_loaded = True

                        st.success(f"✅ Processed {len(uploaded_files)} documents ({num_chunks} chunks)")

                        # Display loaded documents
                        st.subheader("📚 Loaded Documents")
                        for doc in st.session_state.buddy.documents_metadata:
                            st.markdown(
                                f'<div class="uploaded-file">📄 {doc["name"]} ({doc["pages"]} pages)</div>',
                                unsafe_allow_html=True
                            )

                    except Exception as e:
                        st.error(f"❌ Error processing documents: {str(e)}")

        st.divider()

        # Clear chat button
        if st.button("🗑️ Clear Chat History", use_container_width=True):
            st.session_state.chat_history = []
            if st.session_state.buddy.memory:
                st.session_state.buddy.memory.clear()
            st.rerun()

        # Information box
        st.info("""
        **Features:**
        - 📚 Multi-document support
        - 💬 Conversational memory
        - 🌍 Multilingual responses
        - ⚖️ Comparative analysis
        - ✅ No hallucinations
        """)

    # Main chat interface
    if not st.session_state.documents_loaded:
        st.markdown("""
        <div class="warning-box">
            <strong>👈 Getting Started:</strong><br>
            1. Upload one or more technical PDF documents in the sidebar<br>
            2. Click "Process Documents" to index them<br>
            3. Start asking technical questions!
        </div>
        """, unsafe_allow_html=True)

        # Example questions
        st.subheader("💡 Example Questions")
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("""
            **Product Specifications:**
            - "What is the battery life?"
            - "Does it work on carpets?"
            - "What are the dimensions?"
            """)

        with col2:
            st.markdown("""
            **Comparisons:**
            - "How does this compare to Model X?"
            - "What's the difference between versions?"
            - "Which model has better suction power?"
            """)

    else:
        # Display chat history
        for message in st.session_state.chat_history:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

                # Show sources if available
                if message["role"] == "assistant" and "sources" in message:
                    with st.expander("📎 Sources"):
                        for i, source in enumerate(message["sources"], 1):
                            st.caption(f"**Source {i}:** {source['file']} (Page {source['page']})")

        # Chat input
        if prompt := st.chat_input("Ask a technical question..."):
            # Add user message to chat
            st.session_state.chat_history.append({"role": "user", "content": prompt})

            with st.chat_message("user"):
                st.markdown(prompt)

            # Get response
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        response = st.session_state.buddy.query(prompt)
                        answer = response["answer"]

                        st.markdown(answer)

                        # Extract sources
                        sources = []
                        for doc in response.get("source_documents", []):
                            sources.append({
                                "file": doc.metadata.get("source_file", "Unknown"),
                                "page": doc.metadata.get("page", "Unknown")
                            })

                        # Show sources
                        if sources:
                            with st.expander("📎 Sources"):
                                unique_sources = []
                                for source in sources:
                                    source_id = f"{source['file']}-{source['page']}"
                                    if source_id not in [f"{s['file']}-{s['page']}" for s in unique_sources]:
                                        unique_sources.append(source)

                                for i, source in enumerate(unique_sources, 1):
                                    st.caption(f"**Source {i}:** {source['file']} (Page {source['page']})")

                        # Add assistant message to chat
                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "content": answer,
                            "sources": sources
                        })

                    except Exception as e:
                        error_msg = f"❌ Error: {str(e)}"
                        st.error(error_msg)
                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "content": error_msg
                        })


if __name__ == "__main__":
    # Check for API keys
    if not os.getenv("OPENAI_API_KEY") and not os.getenv("ANTHROPIC_API_KEY"):
        st.error("⚠️ Please set OPENAI_API_KEY or ANTHROPIC_API_KEY in your .env file")
        st.stop()

    main()
