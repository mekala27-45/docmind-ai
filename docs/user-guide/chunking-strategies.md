# Chunking Strategies

Chunking splits parsed documents into smaller pieces suitable for embedding and retrieval. DocMind AI ships with four strategies, each with different trade-offs between speed, coherence, and topic awareness.

---

## Overview

| Strategy | Class | Description | Best For |
|----------|-------|-------------|----------|
| `fixed` | `FixedChunker` | Fixed-size character windows with overlap | Simple, fast baseline |
| `sentence` | `SentenceChunker` | Groups sentences up to a size limit | Natural language docs |
| `recursive` | `RecursiveChunker` | Splits by paragraphs, then sentences, then characters | General-purpose (default) |
| `semantic` | `SemanticChunker` | Groups sentences by topic similarity | Topic-diverse documents |

---

## Using the Chunking Router

The simplest way to chunk a document is through the router:

```python
from docmind_ai.chunking.router import chunk_document, get_chunker, list_strategies

# List available strategies
print(list_strategies())  # ['fixed', 'sentence', 'recursive', 'semantic']

# Chunk a document (default: recursive, 512 chars, 50 overlap)
chunks = chunk_document(doc, strategy="recursive", chunk_size=512, chunk_overlap=50)

# Or get a chunker instance for reuse
chunker = get_chunker("sentence", chunk_size=1024, chunk_overlap=100)
chunks = chunker.chunk(doc)
```

!!! note
    Chunks smaller than 30 characters are automatically filtered out by `chunk_document()`.

---

## Fixed Chunking

The simplest approach: slide a fixed-size window across the full text with a configurable overlap.

```python
chunks = chunk_document(doc, strategy="fixed", chunk_size=512, chunk_overlap=50)
```

**How it works:**

1. Start at position 0 in `full_text`
2. Take `chunk_size` characters
3. Advance by `chunk_size - chunk_overlap` characters
4. Repeat until the end of the text

**Pros:** Fast, predictable chunk sizes, no NLP dependencies.

**Cons:** Splits can land mid-sentence or mid-word. No awareness of document structure.

**Page tracking:** The chunker maps each character position back to the originating `TextBlock` to assign a page number.

---

## Sentence Chunking

Groups complete sentences together until the group reaches the size limit.

```python
chunks = chunk_document(doc, strategy="sentence", chunk_size=512, chunk_overlap=50)
```

**How it works:**

1. Split the document into sentences using regex-based sentence boundary detection
2. Accumulate sentences into a group until adding the next sentence would exceed `chunk_size`
3. Save the group as a chunk
4. Carry over the last sentence(s) as overlap (up to `chunk_overlap` characters)
5. Continue until all sentences are consumed

**Pros:** Never splits mid-sentence. More readable chunks.

**Cons:** Chunk sizes vary. Very long sentences can produce oversized chunks.

---

## Recursive Chunking (Default)

A hierarchical approach that tries progressively finer separators until chunks are small enough.

```python
chunks = chunk_document(doc, strategy="recursive", chunk_size=512, chunk_overlap=50)
```

**How it works:**

The splitter uses an ordered list of separators: `\n\n` (paragraphs), `\n` (lines), `. ` (sentences), and ` ` (words).

1. Try to split on double newlines (paragraph boundaries)
2. Merge adjacent pieces that fit within `chunk_size`
3. If any piece is still too large, recursively split it using the next separator
4. As a final fallback, apply fixed-size splitting

**Pros:** Respects document structure. Paragraphs are kept intact when possible.

**Cons:** Slightly more complex. Chunk sizes can vary.

!!! tip
    Recursive chunking is the default strategy and works well for most documents. Start here unless you have a specific reason to choose another strategy.

---

## Semantic Chunking

Groups sentences by topic similarity, detecting topic shifts via word overlap between consecutive sentences.

```python
chunks = chunk_document(
    doc,
    strategy="semantic",
    chunk_size=512,
    chunk_overlap=50,
    similarity_threshold=0.2,
)
```

**How it works:**

1. Split the document into sentences
2. For each pair of consecutive sentences, compute a word overlap score (excluding stop words)
3. When the overlap drops below `similarity_threshold` and the current group is at least one-third of `chunk_size`, start a new chunk (topic shift detected)
4. Also start a new chunk when adding the next sentence would exceed `chunk_size`

**Configuration:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `chunk_size` | `512` | Maximum chunk size in characters |
| `chunk_overlap` | `50` | Not directly used; groups are topic-based |
| `similarity_threshold` | `0.2` | Word overlap ratio below which a topic shift is detected |

**Pros:** Topic-coherent chunks. Better retrieval relevance for multi-topic documents.

**Cons:** Relies on word overlap heuristic. May produce uneven chunk sizes.

---

## Choosing a Strategy

| Scenario | Recommended Strategy |
|----------|---------------------|
| Quick prototyping or benchmarking | `fixed` |
| Well-structured prose (articles, reports) | `sentence` |
| General-purpose, mixed-format documents | `recursive` |
| Documents covering many distinct topics | `semantic` |
| Not sure which to pick | `recursive` (the default) |

---

## Chunk Data Model

Every chunk is a `Chunk` Pydantic model with full metadata:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | Auto-generated 8-char UUID |
| `text` | `str` | The chunk text |
| `doc_id` | `str` | Parent document ID |
| `doc_filename` | `str` | Source filename |
| `page_number` | `int \| None` | Source page number |
| `section` | `str \| None` | Source section heading |
| `chunk_index` | `int` | Position within the document |
| `char_count` | `int` | Character count (auto-computed) |
| `token_count` | `int` | Token count (if computed) |
| `strategy` | `str` | Strategy that created this chunk |

---

## Custom Chunkers

You can implement a custom chunking strategy by subclassing `BaseChunker`:

```python
from docmind_ai.chunking.base import BaseChunker
from docmind_ai.core.models import Chunk, ParsedDocument

class MyChunker(BaseChunker):
    strategy_name = "custom"

    def chunk(self, document: ParsedDocument) -> list[Chunk]:
        # Your chunking logic here
        chunks = []
        for i, block in enumerate(document.blocks):
            chunks.append(self._make_chunk(
                text=block.text,
                doc=document,
                index=i,
                page=block.page_number,
                section=block.section,
            ))
        return chunks
```
