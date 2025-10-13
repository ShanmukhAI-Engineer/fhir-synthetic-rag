"""Embedding management and vector store integration."""

from pathlib import Path
from typing import List, Optional

import chromadb
from chromadb.config import Settings
from langchain.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from rich.console import Console

from src.config import config

console = Console()


class EmbeddingManager:
    """Manage embeddings and vector store operations."""

    def __init__(
        self,
        embedding_model: str = config.embedding_model,
        vector_store_dir: Path = config.vector_store_dir,
        collection_name: str = config.chroma_collection_name,
        device: str = config.embedding_device,
    ):
        """Initialize embedding manager.

        Args:
            embedding_model: Name of the embedding model
            vector_store_dir: Directory for vector store persistence
            collection_name: Name of the ChromaDB collection
            device: Device to run embeddings on ('cpu' or 'cuda')
        """
        self.embedding_model_name = embedding_model
        self.vector_store_dir = vector_store_dir
        self.collection_name = collection_name
        self.device = device
        
        # Initialize embeddings
        console.print(f"[cyan]Initializing embedding model: {embedding_model}[/cyan]")
        self.embeddings = HuggingFaceEmbeddings(
            model_name=embedding_model,
            model_kwargs={"device": device},
            encode_kwargs={"normalize_embeddings": True},
        )
        
        # ChromaDB client
        self.chroma_client = chromadb.PersistentClient(
            path=str(vector_store_dir),
            settings=Settings(anonymized_telemetry=False),
        )
        
        self.vector_store: Optional[Chroma] = None

    def create_vector_store(
        self, documents: List[Document], force_recreate: bool = False
    ) -> Chroma:
        """Create or load vector store from documents.

        Args:
            documents: List of documents to embed
            force_recreate: If True, delete existing collection and recreate

        Returns:
            Chroma vector store
        """
        if force_recreate:
            console.print("[yellow]Deleting existing collection...[/yellow]")
            try:
                self.chroma_client.delete_collection(name=self.collection_name)
            except Exception:
                pass  # Collection doesn't exist

        if not documents:
            console.print("[yellow]Warning: No documents to embed[/yellow]")
            # Try to load existing collection
            try:
                self.vector_store = Chroma(
                    client=self.chroma_client,
                    collection_name=self.collection_name,
                    embedding_function=self.embeddings,
                )
                return self.vector_store
            except Exception:
                raise ValueError("No documents provided and no existing collection found")

        console.print(f"[cyan]Creating vector store with {len(documents)} chunks...[/cyan]")
        
        self.vector_store = Chroma.from_documents(
            documents=documents,
            embedding=self.embeddings,
            client=self.chroma_client,
            collection_name=self.collection_name,
            persist_directory=str(self.vector_store_dir),
        )
        
        console.print("[green]✓ Vector store created successfully[/green]")
        return self.vector_store

    def load_vector_store(self) -> Chroma:
        """Load existing vector store.

        Returns:
            Chroma vector store
        """
        console.print(f"[cyan]Loading existing vector store: {self.collection_name}[/cyan]")
        
        self.vector_store = Chroma(
            client=self.chroma_client,
            collection_name=self.collection_name,
            embedding_function=self.embeddings,
        )
        
        # Check if collection has documents
        try:
            collection = self.chroma_client.get_collection(self.collection_name)
            count = collection.count()
            console.print(f"[green]✓ Loaded vector store with {count} documents[/green]")
        except Exception:
            console.print(
                "[yellow]Warning: Could not verify collection count[/yellow]"
            )
        
        return self.vector_store

    def get_vector_store(self, documents: Optional[List[Document]] = None) -> Chroma:
        """Get vector store, creating if necessary.

        Args:
            documents: Optional documents to create vector store if it doesn't exist

        Returns:
            Chroma vector store
        """
        try:
            # Try to load existing
            return self.load_vector_store()
        except Exception:
            if documents:
                console.print(
                    "[yellow]Existing vector store not found, creating new one...[/yellow]"
                )
                return self.create_vector_store(documents)
            else:
                raise ValueError(
                    "Vector store not found and no documents provided to create one"
                )

    def similarity_search(
        self, query: str, k: int = config.retrieval_top_k
    ) -> List[Document]:
        """Search for similar documents.

        Args:
            query: Search query
            k: Number of results to return

        Returns:
            List of similar documents
        """
        if not self.vector_store:
            raise ValueError("Vector store not initialized. Call get_vector_store() first.")
        
        results = self.vector_store.similarity_search(query, k=k)
        return results

    def similarity_search_with_score(
        self, query: str, k: int = config.retrieval_top_k
    ) -> List[tuple[Document, float]]:
        """Search for similar documents with scores.

        Args:
            query: Search query
            k: Number of results to return

        Returns:
            List of (document, score) tuples
        """
        if not self.vector_store:
            raise ValueError("Vector store not initialized. Call get_vector_store() first.")
        
        results = self.vector_store.similarity_search_with_score(query, k=k)
        return results

    def get_stats(self) -> dict:
        """Get vector store statistics.

        Returns:
            Dictionary with statistics
        """
        try:
            collection = self.chroma_client.get_collection(self.collection_name)
            count = collection.count()
            return {
                "collection_name": self.collection_name,
                "document_count": count,
                "embedding_model": self.embedding_model_name,
                "vector_store_path": str(self.vector_store_dir),
            }
        except Exception as e:
            return {"error": str(e)}
