"""Main patient generator combining all components."""

import json
from typing import Optional

from rich.console import Console

from src.config import config
from src.generation.validator import FHIRValidator
from src.ingestion.document_loader import DocumentLoader
from src.ingestion.embeddings import EmbeddingManager
from src.rag.chain import RAGChain
from src.rag.retriever import FHIRRetriever

console = Console()


class PatientGenerator:
    """Main class for generating synthetic FHIR Patient resources."""

    def __init__(
        self,
        initialize_vector_store: bool = True,
        force_reingest: bool = False,
    ):
        """Initialize patient generator.

        Args:
            initialize_vector_store: Whether to initialize vector store on startup
            force_reingest: If True, re-ingest all documents
        """
        console.print("[bold cyan]Initializing FHIR Synthetic RAG Patient Generator[/bold cyan]")
        console.print("=" * 70)
        
        # Initialize embedding manager
        self.embedding_manager = EmbeddingManager()
        
        # Initialize or load vector store
        if initialize_vector_store:
            if force_reingest:
                console.print("[yellow]Force re-ingesting documents...[/yellow]")
                loader = DocumentLoader()
                chunks = loader.load_and_split()
                self.vector_store = self.embedding_manager.create_vector_store(
                    chunks, force_recreate=True
                )
            else:
                try:
                    self.vector_store = self.embedding_manager.load_vector_store()
                except Exception:
                    console.print("[yellow]No existing vector store found, creating new one...[/yellow]")
                    loader = DocumentLoader()
                    chunks = loader.load_and_split()
                    self.vector_store = self.embedding_manager.create_vector_store(chunks)
        else:
            self.vector_store = None  # type: ignore
        
        # Initialize retriever and chain
        if self.vector_store:
            self.retriever = FHIRRetriever(self.vector_store)
            self.rag_chain = RAGChain(self.retriever)
        else:
            self.retriever = None  # type: ignore
            self.rag_chain = None  # type: ignore
        
        # Initialize validator
        self.validator = FHIRValidator()
        
        console.print("[bold green]✓ Initialization complete[/bold green]")
        console.print("=" * 70)

    def generate(
        self,
        prompt: str,
        validate: bool = config.validate_output,
        max_retries: int = 2,
    ) -> dict:
        """Generate a synthetic FHIR Patient resource.

        Args:
            prompt: User prompt describing the patient to generate
            validate: Whether to validate the generated resource
            max_retries: Maximum number of retry attempts if validation fails

        Returns:
            Dictionary with generated resource and metadata
        """
        if not self.rag_chain:
            raise ValueError("RAG chain not initialized. Call ingest_documents() first.")
        
        console.print("\n" + "=" * 70)
        console.print(f"[bold]Prompt:[/bold] {prompt}")
        console.print("=" * 70)
        
        attempt = 0
        while attempt <= max_retries:
            if attempt > 0:
                console.print(f"[yellow]Retry attempt {attempt}/{max_retries}...[/yellow]")
            
            # Generate with RAG
            result = self.rag_chain.generate_with_details(prompt)
            generated = result["generated_resource"]
            
            # Validate if requested
            if validate:
                is_valid, message, patient_obj = self.validator.validate_and_fix(generated)
                
                if is_valid:
                    # Success!
                    console.print("[bold green]✓ Generated valid FHIR Patient resource[/bold green]")
                    
                    # Clean JSON for output
                    cleaned_json = self.validator.extract_json_from_text(generated)
                    
                    return {
                        "success": True,
                        "patient_json": cleaned_json,
                        "patient_dict": json.loads(cleaned_json),
                        "patient_object": patient_obj,
                        "validation_message": message,
                        "prompt": prompt,
                        "sources": result["retrieved_sources"],
                        "attempts": attempt + 1,
                    }
                else:
                    console.print(f"[red]Validation failed: {message}[/red]")
                    attempt += 1
            else:
                # No validation requested
                console.print("[yellow]⚠ Validation skipped[/yellow]")
                cleaned_json = self.validator.extract_json_from_text(generated)
                
                return {
                    "success": True,
                    "patient_json": cleaned_json,
                    "patient_dict": json.loads(cleaned_json) if cleaned_json else {},
                    "patient_object": None,
                    "validation_message": "Validation skipped",
                    "prompt": prompt,
                    "sources": result["retrieved_sources"],
                    "attempts": 1,
                }
        
        # All retries exhausted
        console.print("[bold red]✗ Failed to generate valid resource after all retries[/bold red]")
        return {
            "success": False,
            "error": "Failed to generate valid FHIR resource after maximum retries",
            "prompt": prompt,
            "attempts": max_retries + 1,
        }

    def ingest_documents(self, force_recreate: bool = False) -> None:
        """Ingest documents into vector store.

        Args:
            force_recreate: If True, delete and recreate vector store
        """
        console.print("[cyan]Ingesting documents...[/cyan]")
        
        loader = DocumentLoader()
        chunks = loader.load_and_split()
        
        if not chunks:
            console.print("[red]Error: No documents found to ingest[/red]")
            return
        
        self.vector_store = self.embedding_manager.create_vector_store(
            chunks, force_recreate=force_recreate
        )
        
        # Reinitialize retriever and chain
        self.retriever = FHIRRetriever(self.vector_store)
        self.rag_chain = RAGChain(self.retriever)
        
        console.print("[green]✓ Ingestion complete[/green]")

    def get_stats(self) -> dict:
        """Get generator statistics.

        Returns:
            Dictionary with statistics
        """
        stats = {
            "embedding_model": config.embedding_model,
            "llm_model": config.llm_model,
            "retrieval_top_k": config.retrieval_top_k,
            "validation_enabled": config.validate_output,
        }
        
        if self.embedding_manager:
            stats.update(self.embedding_manager.get_stats())
        
        return stats
