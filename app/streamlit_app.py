"""DocMind AI — Streamlit Application."""

from __future__ import annotations

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import streamlit as st  # noqa: E402

from docmind_ai.ai.mock_provider import MockProvider  # noqa: E402
from docmind_ai.ai.rag_pipeline import RAGPipeline  # noqa: E402
from docmind_ai.chunking.router import chunk_document, list_strategies  # noqa: E402
from docmind_ai.core.config import is_demo_mode  # noqa: E402
from docmind_ai.core.constants import (  # noqa: E402
    CONFIDENCE_HIGH,
    CONFIDENCE_MEDIUM,
)
from docmind_ai.embeddings.engine import EmbeddingEngine  # noqa: E402
from docmind_ai.parsing.router import parse_bytes, parse_file  # noqa: E402
from docmind_ai.retrieval.vector_store import VectorStore  # noqa: E402

# --- Page Config ---
st.set_page_config(
    page_title="DocMind AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Load CSS ---
css_path = Path(__file__).parent / "styles" / "custom.css"
if css_path.exists():
    st.markdown(f"<style>{css_path.read_text()}</style>", unsafe_allow_html=True)

# --- Session State ---
if "documents" not in st.session_state:
    st.session_state.documents = []
if "chunks" not in st.session_state:
    st.session_state.chunks = []
if "store" not in st.session_state:
    st.session_state.store = None
if "pipeline" not in st.session_state:
    st.session_state.pipeline = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "answers" not in st.session_state:
    st.session_state.answers = []


# --- Helper functions (defined before use) ---

def _init_pipeline():
    """Initialize or return the RAG pipeline."""
    if st.session_state.store is None:
        engine = EmbeddingEngine()
        st.session_state.store = VectorStore(embedding_engine=engine)

    if st.session_state.pipeline is None:
        provider = _get_provider()
        st.session_state.pipeline = RAGPipeline(
            vector_store=st.session_state.store,
            provider=provider,
        )

    return st.session_state.pipeline


def _get_provider():
    """Get the AI provider based on config."""
    if not is_demo_mode():
        try:
            from docmind_ai.ai.gemini_provider import GeminiProvider
            return GeminiProvider()
        except Exception:
            pass
    return MockProvider()


def _load_file(path: Path):
    """Load a file from disk."""
    doc = parse_file(path)
    _index_document(doc)


def _index_document(doc):
    """Chunk and index a parsed document."""
    strategy = st.session_state.get("chunk_strategy", "recursive")
    size = st.session_state.get("chunk_size", 512)

    chunks = chunk_document(doc, strategy=strategy, chunk_size=size)

    _init_pipeline()
    st.session_state.store.add_chunks(chunks)

    st.session_state.documents.append(doc)
    st.session_state.chunks.extend(chunks)
    st.toast(f"Indexed: {doc.meta.filename} ({len(chunks)} chunks)")


def _clear_all():
    """Clear all state."""
    if st.session_state.store:
        st.session_state.store.clear()
    st.session_state.documents = []
    st.session_state.chunks = []
    st.session_state.store = None
    st.session_state.pipeline = None
    st.session_state.chat_history = []
    st.session_state.answers = []
    st.rerun()


# --- Header ---
st.markdown(
    '<p class="hero-title">DocMind AI</p>',
    unsafe_allow_html=True,
)
st.markdown(
    '<p class="hero-subtitle">'
    "Upload documents. Ask questions. Get answers with citations."
    "</p>",
    unsafe_allow_html=True,
)

# --- Sidebar ---
with st.sidebar:
    st.markdown("### Document Upload")

    uploaded_files = st.file_uploader(
        "Upload documents",
        type=["pdf", "docx", "txt", "md"],
        accept_multiple_files=True,
        key="file_uploader",
    )

    # Sample documents
    st.markdown("---")
    st.markdown("### Sample Documents")
    sample_dir = Path(__file__).parent.parent / "data" / "samples"

    col1, col2 = st.columns(2)
    with col1:
        if st.button("AI Research", key="sample_ai", use_container_width=True):
            sample_path = sample_dir / "ai_research.txt"
            if sample_path.exists():
                _load_file(sample_path)
    with col2:
        if st.button("Python Guide", key="sample_py", use_container_width=True):
            sample_path = sample_dir / "python_guide.md"
            if sample_path.exists():
                _load_file(sample_path)

    # Settings
    st.markdown("---")
    st.markdown("### Settings")

    chunk_strategy = st.selectbox(
        "Chunking Strategy",
        list_strategies(),
        index=2,  # recursive
        key="chunk_strategy",
    )

    chunk_size = st.slider(
        "Chunk Size (chars)",
        100, 2000, 512, 50,
        key="chunk_size",
    )

    top_k = st.slider(
        "Chunks to Retrieve",
        1, 20, 5,
        key="top_k",
    )

    # Provider info
    st.markdown("---")
    st.markdown("### AI Provider")
    mode = "Gemini" if not is_demo_mode() else "Demo (Extractive)"
    st.markdown(f"**Active:** {mode}")

    # Stats
    if st.session_state.documents:
        st.markdown("---")
        st.markdown("### Collection")
        st.markdown(f"**Documents:** {len(st.session_state.documents)}")
        st.markdown(f"**Chunks:** {len(st.session_state.chunks)}")

    if st.button("Clear All", key="clear_all", use_container_width=True):
        _clear_all()


# --- Process uploads ---
if uploaded_files:
    for uf in uploaded_files:
        already = any(
            d.meta.filename == uf.name
            for d in st.session_state.documents
        )
        if not already:
            with st.spinner(f"Processing {uf.name}..."):
                doc = parse_bytes(uf.read(), uf.name)
                _index_document(doc)

# --- Main Tabs ---
tab_chat, tab_docs, tab_chunks, tab_history, tab_about = st.tabs([
    "Ask Questions",
    "Documents",
    "Chunk Explorer",
    "History",
    "About",
])

# === TAB 1: Ask Questions ===
with tab_chat:
    if not st.session_state.documents:
        st.info(
            "Upload a document or load a sample from the sidebar to get started!"
        )
    else:
        # Chat history display
        for entry in st.session_state.chat_history:
            with st.chat_message(entry["role"]):
                st.markdown(entry["content"])

                if entry["role"] == "assistant" and "answer" in entry:
                    ans = entry["answer"]

                    # Confidence badge
                    if ans.confidence >= CONFIDENCE_HIGH:
                        badge = '<span class="confidence-high">High confidence</span>'
                    elif ans.confidence >= CONFIDENCE_MEDIUM:
                        badge = (
                            '<span class="confidence-medium">'
                            "Medium confidence</span>"
                        )
                    else:
                        badge = '<span class="confidence-low">Low confidence</span>'

                    st.markdown(
                        f"{badge} &nbsp; | &nbsp; "
                        f"{ans.total_time_ms:.0f}ms &nbsp; | &nbsp; "
                        f"{ans.chunks_retrieved} chunks",
                        unsafe_allow_html=True,
                    )

                    # Citations
                    if ans.citations:
                        with st.expander(
                            f"{len(ans.citations)} Citations",
                            expanded=False,
                        ):
                            for c in ans.citations:
                                page = (
                                    f" - Page {c.page_number}"
                                    if c.page_number
                                    else ""
                                )
                                st.markdown(
                                    f'<div class="citation-card">'
                                    f"<strong>{c.doc_filename}{page}</strong>"
                                    f"<br>{c.text_snippet}</div>",
                                    unsafe_allow_html=True,
                                )

        # Chat input
        if prompt := st.chat_input("Ask a question about your documents..."):
            st.session_state.chat_history.append({
                "role": "user",
                "content": prompt,
            })

            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    pipeline = _init_pipeline()
                    answer = pipeline.ask(prompt)

                st.markdown(answer.answer_text)
                st.session_state.answers.append(answer)

                # Confidence
                if answer.confidence >= CONFIDENCE_HIGH:
                    badge = '<span class="confidence-high">High confidence</span>'
                elif answer.confidence >= CONFIDENCE_MEDIUM:
                    badge = (
                        '<span class="confidence-medium">'
                        "Medium confidence</span>"
                    )
                else:
                    badge = '<span class="confidence-low">Low confidence</span>'

                st.markdown(
                    f"{badge} &nbsp; | &nbsp; "
                    f"{answer.total_time_ms:.0f}ms &nbsp; | &nbsp; "
                    f"{answer.chunks_retrieved} chunks",
                    unsafe_allow_html=True,
                )

                if answer.citations:
                    with st.expander(
                        f"{len(answer.citations)} Citations",
                        expanded=True,
                    ):
                        for c in answer.citations:
                            page = (
                                f" - Page {c.page_number}"
                                if c.page_number
                                else ""
                            )
                            st.markdown(
                                f'<div class="citation-card">'
                                f"<strong>{c.doc_filename}{page}</strong>"
                                f"<br>{c.text_snippet}</div>",
                                unsafe_allow_html=True,
                            )

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": answer.answer_text,
                "answer": answer,
            })

# === TAB 2: Documents ===
with tab_docs:
    if not st.session_state.documents:
        st.info("No documents uploaded yet.")
    else:
        st.markdown(f"### {len(st.session_state.documents)} Document(s)")

        for doc in st.session_state.documents:
            with st.container():
                st.markdown(
                    f'<div class="doc-card">'
                    f"<h4>{doc.meta.filename}</h4>"
                    f"<p>Type: {doc.meta.file_type.upper()} &nbsp; | &nbsp; "
                    f"Pages: {doc.meta.page_count} &nbsp; | &nbsp; "
                    f"Words: {doc.meta.word_count:,} &nbsp; | &nbsp; "
                    f"Chars: {doc.meta.char_count:,}</p>"
                    f"</div>",
                    unsafe_allow_html=True,
                )

                with st.expander("Preview text"):
                    preview = doc.full_text[:2000]
                    if len(doc.full_text) > 2000:
                        preview += "\n\n... (truncated)"
                    st.text(preview)

# === TAB 3: Chunk Explorer ===
with tab_chunks:
    if not st.session_state.chunks:
        st.info("No chunks generated yet.")
    else:
        chunks = st.session_state.chunks
        st.markdown(f"### {len(chunks)} Chunks")

        # Stats row
        c1, c2, c3, c4 = st.columns(4)
        avg_size = sum(c.char_count for c in chunks) / max(len(chunks), 1)
        c1.metric("Total Chunks", len(chunks))
        c2.metric("Avg Size", f"{avg_size:.0f} chars")
        c3.metric("Strategy", chunks[0].strategy if chunks else "-")
        c4.metric(
            "Documents",
            len(set(c.doc_filename for c in chunks)),
        )

        st.markdown("---")

        # Chunk list
        page_size = 20
        total_pages = max(1, (len(chunks) + page_size - 1) // page_size)
        page = st.number_input(
            "Page", 1, total_pages, 1, key="chunk_page"
        )
        start = (page - 1) * page_size
        end = start + page_size

        for chunk in chunks[start:end]:
            pg = f" | Page {chunk.page_number}" if chunk.page_number else ""
            st.markdown(
                f'<div class="chunk-card">'
                f"<strong>#{chunk.chunk_index}</strong> - "
                f"{chunk.doc_filename}{pg} - "
                f"{chunk.char_count} chars<br>"
                f"<code>{chunk.text[:200]}...</code>"
                f"</div>",
                unsafe_allow_html=True,
            )

# === TAB 4: History ===
with tab_history:
    if not st.session_state.answers:
        st.info("No questions asked yet.")
    else:
        st.markdown(f"### {len(st.session_state.answers)} Question(s)")

        for ans in reversed(st.session_state.answers):
            with st.expander(f"Q: {ans.question}", expanded=False):
                st.markdown(f"**Answer:** {ans.answer_text}")
                st.markdown(
                    f"**Confidence:** {ans.confidence:.0%} &nbsp; | &nbsp; "
                    f"**Time:** {ans.total_time_ms:.0f}ms &nbsp; | &nbsp; "
                    f"**Model:** {ans.model_used}"
                )
                if ans.citations:
                    st.markdown("**Citations:**")
                    for c in ans.citations:
                        pg = f" (p.{c.page_number})" if c.page_number else ""
                        st.markdown(f"- {c.doc_filename}{pg}")

# === TAB 5: About ===
with tab_about:
    st.markdown("### About DocMind AI")
    st.markdown(
        "DocMind AI is an intelligent document Q&A system powered by "
        "**Retrieval Augmented Generation (RAG)**. Upload your documents, "
        "ask questions in plain English, and get accurate answers with "
        "source citations."
    )

    st.markdown("### How It Works")
    st.markdown("""
1. **Upload** - PDF, DOCX, TXT, or Markdown files
2. **Parse** - Extract text with page numbers and sections
3. **Chunk** - Split into optimal pieces (4 strategies available)
4. **Embed** - Generate vector embeddings (sentence-transformers)
5. **Store** - Index in ChromaDB vector database
6. **Retrieve** - Find most relevant chunks for your question
7. **Generate** - AI creates an answer with source citations
    """)

    st.markdown("### Tech Stack")
    cols = st.columns(4)
    tech = [
        ("sentence-transformers", "Embeddings"),
        ("ChromaDB", "Vector Store"),
        ("Gemini / Mock", "AI Provider"),
        ("pdfplumber", "PDF Parsing"),
    ]
    for i, (name, desc) in enumerate(tech):
        with cols[i]:
            st.markdown(
                f'<div class="metric-card">'
                f'<div class="metric-value">{name}</div>'
                f'<div class="metric-label">{desc}</div>'
                f"</div>",
                unsafe_allow_html=True,
            )

    st.markdown("---")
    st.markdown(
        "Built by **Mekala Ajay** — "
        "[GitHub](https://github.com/mekala27-45/docmind-ai)"
    )
