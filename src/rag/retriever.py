"""Retriever for FHIR knowledge base."""

from typing import List

from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from rich.console import Console

from src.config import config

console = Console()


class FHIRRetriever:
    """Retrieve relevant FHIR documentation and rules."""

    def __init__(self, vector_store: Chroma, top_k: int = config.retrieval_top_k):
        """Initialize retriever.

        Args:
            vector_store: ChromaDB vector store
            top_k: Number of documents to retrieve
        """
        self.vector_store = vector_store
        self.top_k = top_k
        self.retriever: BaseRetriever = vector_store.as_retriever(
            search_kwargs={"k": top_k}
        )

    def retrieve(self, query: str) -> List[Document]:
        """Retrieve relevant documents for a query.

        Args:
            query: User query/prompt

        Returns:
            List of relevant documents
        """
        console.print(f"[cyan]Retrieving relevant context for query...[/cyan]")
        
        documents = self.retriever.get_relevant_documents(query)
        
        console.print(f"[green]✓ Retrieved {len(documents)} relevant documents[/green]")
        
        # Log sources
        sources = list(set(doc.metadata.get("source_file", "unknown") for doc in documents))
        console.print(f"  Sources: {', '.join(sources)}")
        
        return documents

    def format_context(self, documents: List[Document]) -> str:
        """Format retrieved documents into context string.

        Args:
            documents: Retrieved documents

        Returns:
            Formatted context string
        """
        context_parts = []
        
        for i, doc in enumerate(documents, 1):
            source = doc.metadata.get("source_file", "Unknown")
            content = doc.page_content.strip()
            
            context_parts.append(
                f"[Source {i}: {source}]\n{content}\n"
            )
        
        return "\n---\n".join(context_parts)

    def retrieve_and_format(self, query: str) -> str:
        """Retrieve and format context in one step.

        Args:
            query: User query/prompt

        Returns:
            Formatted context string
        """
        documents = self.retrieve(query)
        return self.format_context(documents)
