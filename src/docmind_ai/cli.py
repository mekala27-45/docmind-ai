"""CLI for DocMind AI."""

from __future__ import annotations

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


@click.group()
@click.version_option()
def main():
    """DocMind AI — Intelligent Document Q&A with RAG."""


@main.command()
@click.argument("file_path")
def ingest(file_path: str):
    """Parse and index a document."""
    from docmind_ai.chunking.router import chunk_document
    from docmind_ai.embeddings.engine import EmbeddingEngine
    from docmind_ai.parsing.router import parse_file
    from docmind_ai.retrieval.vector_store import VectorStore

    with console.status("[bold blue]Parsing document..."):
        doc = parse_file(file_path)

    console.print(f"[green]Parsed:[/green] {doc.meta.filename}")
    console.print(f"  Pages: {doc.meta.page_count}")
    console.print(f"  Words: {doc.meta.word_count:,}")

    with console.status("[bold blue]Chunking..."):
        chunks = chunk_document(doc)

    console.print(f"  Chunks: {len(chunks)}")

    with console.status("[bold blue]Embedding & indexing..."):
        engine = EmbeddingEngine()
        store = VectorStore(embedding_engine=engine)
        store.add_chunks(chunks)

    console.print("[bold green]Document indexed successfully!")


@main.command()
@click.argument("file_path")
@click.argument("question")
def ask(file_path: str, question: str):
    """Ask a question about a document."""
    from docmind_ai.ai.rag_pipeline import RAGPipeline
    from docmind_ai.chunking.router import chunk_document
    from docmind_ai.embeddings.engine import EmbeddingEngine
    from docmind_ai.parsing.router import parse_file
    from docmind_ai.retrieval.vector_store import VectorStore

    with console.status("[bold blue]Processing..."):
        doc = parse_file(file_path)
        chunks = chunk_document(doc)
        engine = EmbeddingEngine()
        store = VectorStore(embedding_engine=engine)
        store.add_chunks(chunks)
        pipeline = RAGPipeline(store)
        answer = pipeline.ask(question)

    console.print(Panel(
        answer.answer_text,
        title=f"[bold]{question}",
        border_style="blue",
    ))

    if answer.citations:
        console.print("\n[bold]Citations:[/bold]")
        for c in answer.citations:
            page = f" (p. {c.page_number})" if c.page_number else ""
            console.print(f"  - {c.doc_filename}{page}")

    console.print(
        f"\n[dim]Confidence: {answer.confidence:.0%} | "
        f"Time: {answer.total_time_ms:.0f}ms | "
        f"Chunks: {answer.chunks_retrieved}[/dim]"
    )


@main.command()
def demo():
    """Run a demo with sample documents."""
    console.print(Panel(
        "[bold]DocMind AI Demo[/bold]\n\n"
        "Run the Streamlit app for the full experience:\n"
        "[cyan]streamlit run app/streamlit_app.py[/cyan]",
        border_style="blue",
    ))


@main.command()
def list_strategies():
    """List available chunking strategies."""
    from docmind_ai.chunking.router import list_strategies as ls

    table = Table(title="Chunking Strategies")
    table.add_column("Strategy", style="cyan")
    table.add_column("Description")

    descs = {
        "fixed": "Fixed-size character chunks with overlap",
        "sentence": "Group sentences up to chunk size",
        "recursive": "Split by paragraphs → sentences → fixed",
        "semantic": "Group sentences by topic similarity",
    }

    for name in ls():
        table.add_row(name, descs.get(name, ""))

    console.print(table)


@main.command()
def list_providers():
    """List available AI providers."""
    from docmind_ai.core.config import get_available_providers

    table = Table(title="AI Providers")
    table.add_column("Provider", style="cyan")
    table.add_column("Available", style="green")
    table.add_column("Cost")

    for p in get_available_providers():
        avail = "Yes" if p["available"] else "No"
        table.add_row(p["name"], avail, p["cost"])

    console.print(table)
