"""ChromaDB vector store for document chunks."""

from __future__ import annotations

import logging

from docmind_ai.core.constants import DEFAULT_COLLECTION
from docmind_ai.core.exceptions import CollectionError, RetrievalError
from docmind_ai.core.models import Chunk, CollectionStats, RetrievedChunk
from docmind_ai.embeddings.engine import EmbeddingEngine

logger = logging.getLogger(__name__)


class VectorStore:
    """ChromaDB-backed vector store for chunks."""

    def __init__(
        self,
        embedding_engine: EmbeddingEngine | None = None,
        collection_name: str = DEFAULT_COLLECTION,
        persist_dir: str | None = None,
    ):
        self.embedding_engine = embedding_engine or EmbeddingEngine()
        self.collection_name = collection_name
        self._client = None
        self._collection = None
        self._persist_dir = persist_dir

    @property
    def client(self):
        if self._client is None:
            self._init_client()
        return self._client

    @property
    def collection(self):
        if self._collection is None:
            self._init_client()
        return self._collection

    def add_chunks(self, chunks: list[Chunk]) -> int:
        """Add chunks to the vector store. Returns count added."""
        if not chunks:
            return 0

        try:
            texts = [c.text for c in chunks]
            ids = [c.id for c in chunks]
            metadatas = [
                {
                    "doc_id": c.doc_id,
                    "doc_filename": c.doc_filename,
                    "page_number": c.page_number or 0,
                    "section": c.section or "",
                    "chunk_index": c.chunk_index,
                    "strategy": c.strategy,
                }
                for c in chunks
            ]

            # Generate embeddings
            embeddings = self.embedding_engine.embed_texts(texts)

            # Upsert into ChromaDB
            self.collection.upsert(
                ids=ids,
                documents=texts,
                embeddings=embeddings,
                metadatas=metadatas,
            )

            logger.info("Added %d chunks to collection", len(chunks))
            return len(chunks)

        except Exception as e:
            raise CollectionError(
                f"Failed to add chunks: {e}"
            ) from e

    def search(
        self,
        query: str,
        top_k: int = 5,
        min_score: float = 0.0,
        doc_filter: str | None = None,
    ) -> list[RetrievedChunk]:
        """Search for similar chunks."""
        try:
            query_embedding = self.embedding_engine.embed_query(query)

            where_filter = None
            if doc_filter:
                where_filter = {"doc_filename": doc_filter}

            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=min(top_k, self.collection.count() or top_k),
                where=where_filter,
                include=["documents", "metadatas", "distances"],
            )

            retrieved: list[RetrievedChunk] = []
            if not results["ids"] or not results["ids"][0]:
                return retrieved

            for i, doc_id in enumerate(results["ids"][0]):
                text = results["documents"][0][i]
                meta = results["metadatas"][0][i]
                distance = results["distances"][0][i]

                # ChromaDB returns L2 distance; convert to similarity
                score = max(0.0, 1.0 - distance / 2.0)

                if score < min_score:
                    continue

                chunk = Chunk(
                    id=doc_id,
                    text=text,
                    doc_id=meta.get("doc_id", ""),
                    doc_filename=meta.get("doc_filename", ""),
                    page_number=(
                        meta.get("page_number")
                        if meta.get("page_number", 0) > 0
                        else None
                    ),
                    section=meta.get("section") or None,
                    chunk_index=meta.get("chunk_index", 0),
                    strategy=meta.get("strategy", ""),
                )

                retrieved.append(RetrievedChunk(
                    chunk=chunk,
                    score=round(score, 4),
                    rank=i + 1,
                ))

            return retrieved

        except Exception as e:
            raise RetrievalError(
                f"Search failed: {e}"
            ) from e

    def delete_document(self, doc_id: str) -> None:
        """Delete all chunks for a document."""
        try:
            self.collection.delete(
                where={"doc_id": doc_id}
            )
        except Exception as e:
            logger.warning("Failed to delete doc %s: %s", doc_id, e)

    def get_stats(self) -> CollectionStats:
        """Get collection statistics."""
        try:
            count = self.collection.count()
            return CollectionStats(
                total_chunks=count,
            )
        except Exception:
            return CollectionStats()

    def clear(self) -> None:
        """Clear all data from the collection."""
        try:
            self.client.delete_collection(self.collection_name)
            self._collection = None
            self._init_client()
        except Exception as e:
            logger.warning("Failed to clear collection: %s", e)

    def _init_client(self) -> None:
        """Initialize ChromaDB client and collection."""
        try:
            import chromadb

            if self._persist_dir:
                self._client = chromadb.PersistentClient(
                    path=self._persist_dir
                )
            else:
                self._client = chromadb.Client()

            self._collection = self._client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"},
            )

        except ImportError as e:
            raise CollectionError(
                "chromadb is required. Install with: pip install chromadb"
            ) from e
        except Exception as e:
            raise CollectionError(
                f"Failed to initialize ChromaDB: {e}"
            ) from e
