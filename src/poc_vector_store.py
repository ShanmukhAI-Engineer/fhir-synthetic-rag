"""POC Vector Store Manager with ChromaDB."""

from typing import List

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from rich.console import Console

from src.poc_config import poc_config
from src.poc_loader import Document

console = Console()


class POCVectorStore:
    """Lightweight vector store manager."""

    def __init__(self):
        """Initialize vector store."""
        console.print("[cyan]Initializing vector store...[/cyan]")
        
        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(
            path=str(poc_config.vector_store_dir),
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=poc_config.chroma_collection_name
        )
        
        # Initialize embedding model
        console.print(f"[cyan]Loading embedding model: {poc_config.embedding_model}[/cyan]")
        
        # Try to load model with offline fallback
        try:
            self.embedding_model = SentenceTransformer(
                poc_config.embedding_model,
                device=poc_config.embedding_device,
                cache_folder=str(poc_config.data_dir / "models")  # Use local cache
            )
        except Exception as e:
            console.print(f"[yellow]Warning: Could not download model from HuggingFace: {e}[/yellow]")
            console.print("[yellow]Trying to use cached model...[/yellow]")
            
            # Set offline mode environment variables
            import os
            os.environ["HF_HUB_OFFLINE"] = "1"
            os.environ["TRANSFORMERS_OFFLINE"] = "1"
            
            self.embedding_model = SentenceTransformer(
                poc_config.embedding_model,
                device=poc_config.embedding_device,
                cache_folder=str(poc_config.data_dir / "models")
            )
        
        console.print("[green]✓ Vector store ready[/green]")

    def add_documents(self, documents: List[Document]) -> None:
        """Add documents to vector store."""
        if not documents:
            console.print("[yellow]No documents to add[/yellow]")
            return
        
        console.print(f"[cyan]Adding {len(documents)} documents to vector store...[/cyan]")
        
        # Split documents into chunks
        chunks = self._chunk_documents(documents)
        
        # Prepare data for ChromaDB
        texts = [chunk.page_content for chunk in chunks]
        metadatas = [chunk.metadata for chunk in chunks]
        ids = [f"doc_{i}" for i in range(len(chunks))]
        
        # Generate embeddings
        console.print("[cyan]Generating embeddings...[/cyan]")
        embeddings = self.embedding_model.encode(
            texts,
            show_progress_bar=True,
            convert_to_numpy=True
        ).tolist()
        
        # Add to collection
        self.collection.add(
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )
        
        console.print(f"[green]✓ Added {len(chunks)} chunks to vector store[/green]")

    def search(self, query: str, top_k: int = None) -> List[Document]:
        """Search for relevant documents."""
        if top_k is None:
            top_k = poc_config.retrieval_top_k
        
        # Generate query embedding
        query_embedding = self.embedding_model.encode([query])[0].tolist()
        
        # Search
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )
        
        # Convert to Document objects
        documents = []
        if results["documents"] and results["documents"][0]:
            for i, text in enumerate(results["documents"][0]):
                metadata = results["metadatas"][0][i] if results["metadatas"] else {}
                documents.append(Document(content=text, metadata=metadata))
        
        return documents

    def clear(self) -> None:
        """Clear all documents from vector store."""
        console.print("[yellow]Clearing vector store...[/yellow]")
        self.client.delete_collection(poc_config.chroma_collection_name)
        self.collection = self.client.get_or_create_collection(
            name=poc_config.chroma_collection_name
        )
        console.print("[green]✓ Vector store cleared[/green]")

    def _chunk_documents(self, documents: List[Document]) -> List[Document]:
        """Split documents into chunks."""
        chunks = []
        
        for doc in documents:
            text = doc.page_content
            chunk_size = poc_config.chunk_size
            chunk_overlap = poc_config.chunk_overlap
            
            # Simple character-based chunking
            for i in range(0, len(text), chunk_size - chunk_overlap):
                chunk_text = text[i:i + chunk_size]
                if chunk_text.strip():
                    chunk_metadata = doc.metadata.copy()
                    chunk_metadata["chunk_index"] = i // (chunk_size - chunk_overlap)
                    chunks.append(Document(content=chunk_text, metadata=chunk_metadata))
        
        return chunks

    def get_stats(self) -> dict:
        """Get vector store statistics."""
        count = self.collection.count()
        return {
            "total_chunks": count,
            "collection_name": poc_config.chroma_collection_name,
            "embedding_model": poc_config.embedding_model
        }
