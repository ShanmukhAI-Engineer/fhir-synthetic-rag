"""Tests for document loader."""

from pathlib import Path

import pytest

from src.ingestion.document_loader import DocumentLoader


def test_document_loader_init():
    """Test document loader initialization."""
    loader = DocumentLoader()
    
    assert loader.knowledge_base_dir.exists()
    assert loader.chunk_size > 0
    assert loader.chunk_overlap >= 0
    assert loader.text_splitter is not None


def test_split_documents():
    """Test document splitting."""
    from langchain_core.documents import Document
    
    loader = DocumentLoader(chunk_size=100, chunk_overlap=20)
    
    # Create a long document
    long_text = " ".join(["This is a test sentence."] * 20)
    doc = Document(page_content=long_text, metadata={"source": "test"})
    
    chunks = loader.split_documents([doc])
    
    # Should split into multiple chunks
    assert len(chunks) > 1
    
    # Each chunk should have metadata
    for chunk in chunks:
        assert "source" in chunk.metadata
