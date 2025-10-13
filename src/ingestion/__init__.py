"""Document ingestion and processing module."""

from src.ingestion.document_loader import DocumentLoader
from src.ingestion.embeddings import EmbeddingManager

__all__ = ["DocumentLoader", "EmbeddingManager"]
