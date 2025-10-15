"""POC CLI for FHIR Patient Generation."""

import json
from pathlib import Path
from typing import Optional

import typer
from dotenv import load_dotenv
from rich.console import Console
from rich.json import JSON
from rich.panel import Panel

from src.poc_config import poc_config
from src.poc_loader import POCDocumentLoader
from src.poc_vector_store import POCVectorStore
from src.poc_generator import POCPatientGenerator

# Load environment variables
load_dotenv()

app = typer.Typer(help="POC: Lightweight FHIR Patient Generator with OpenAI + RAG")
console = Console()


@app.command()
def ingest(
    source: str = typer.Argument(..., help="Path to file/directory or URL to ingest"),
    clear: bool = typer.Option(False, "--clear", help="Clear existing vector store first")
) -> None:
    """Ingest documents into the knowledge base."""
    console.print("[bold cyan]POC: Document Ingestion[/bold cyan]\n")
    
    # Initialize components
    loader = POCDocumentLoader()
    vector_store = POCVectorStore()
    
    # Clear if requested
    if clear:
        vector_store.clear()
    
    # Load documents
    documents = []
    source_path = Path(source)
    
    if source.startswith("http://") or source.startswith("https://"):
        # Load from URL
        documents = loader.load_url(source)
    elif source_path.is_file():
        # Load single file
        documents = loader.load_file(source_path)
    elif source_path.is_dir():
        # Load directory
        documents = loader.load_directory(source_path)
    else:
        console.print(f"[red]Error: {source} is not a valid file, directory, or URL[/red]")
        raise typer.Exit(1)
    
    if not documents:
        console.print("[yellow]No documents loaded[/yellow]")
        raise typer.Exit(1)
    
    # Add to vector store
    vector_store.add_documents(documents)
    
    # Show stats
    stats = vector_store.get_stats()
    console.print(f"\n[green]✓ Knowledge base updated:[/green]")
    console.print(f"  Total chunks: {stats['total_chunks']}")
    console.print(f"  Collection: {stats['collection_name']}")


@app.command()
def generate(
    prompt: str = typer.Argument(..., help="Description of patient to generate"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Output file path"),
    no_validate: bool = typer.Option(False, "--no-validate", help="Skip FHIR validation")
) -> None:
    """Generate a single FHIR Patient resource."""
    console.print("[bold cyan]POC: Patient Generation[/bold cyan]\n")
    
    # Initialize components
    vector_store = POCVectorStore()
    generator = POCPatientGenerator(vector_store)
    
    # Generate
    result = generator.generate(prompt, validate=not no_validate)
    
    # Display
    patient_json = json.dumps(result["patient"], indent=2)
    console.print(
        Panel(
            JSON(patient_json),
            title="Generated FHIR Patient",
            border_style="green"
        )
    )
    
    # Save if requested
    if output:
        output.write_text(patient_json)
        console.print(f"\n[green]✓ Saved to: {output}[/green]")
    
    # Show metadata
    console.print(f"\n[cyan]Metadata:[/cyan]")
    console.print(f"  Context chunks used: {result['context_chunks']}")
    console.print(f"  Model: {result['model']}")
    console.print(f"  Validated: {result['validated']}")


@app.command()
def batch(
    prompts_file: Path = typer.Argument(..., help="File containing prompts (one per line)"),
    output_dir: Path = typer.Option(Path("output"), "--output-dir", "-o", help="Output directory"),
    no_validate: bool = typer.Option(False, "--no-validate", help="Skip FHIR validation")
) -> None:
    """Generate multiple patients from a prompts file."""
    console.print("[bold cyan]POC: Batch Generation[/bold cyan]\n")
    
    # Read prompts
    if not prompts_file.exists():
        console.print(f"[red]Error: {prompts_file} not found[/red]")
        raise typer.Exit(1)
    
    prompts = [line.strip() for line in prompts_file.read_text().splitlines() if line.strip()]
    console.print(f"[cyan]Loaded {len(prompts)} prompts from {prompts_file}[/cyan]\n")
    
    # Initialize components
    vector_store = POCVectorStore()
    generator = POCPatientGenerator(vector_store)
    
    # Generate
    results = generator.generate_batch(prompts, validate=not no_validate)
    
    # Save results
    output_dir.mkdir(parents=True, exist_ok=True)
    
    successful = 0
    for i, result in enumerate(results, 1):
        if "error" not in result:
            output_file = output_dir / f"patient_{i:03d}.json"
            output_file.write_text(json.dumps(result["patient"], indent=2))
            successful += 1
    
    console.print(f"\n[green]✓ Generated {successful}/{len(prompts)} patients[/green]")
    console.print(f"[green]✓ Saved to: {output_dir}[/green]")


@app.command()
def stats() -> None:
    """Show knowledge base statistics."""
    console.print("[bold cyan]POC: Knowledge Base Statistics[/bold cyan]\n")
    
    vector_store = POCVectorStore()
    stats = vector_store.get_stats()
    
    console.print(f"[cyan]Vector Store:[/cyan]")
    console.print(f"  Total chunks: {stats['total_chunks']}")
    console.print(f"  Collection: {stats['collection_name']}")
    console.print(f"  Embedding model: {stats['embedding_model']}")
    
    console.print(f"\n[cyan]Configuration:[/cyan]")
    console.print(f"  OpenAI model: {poc_config.openai_model}")
    console.print(f"  Temperature: {poc_config.temperature}")
    console.print(f"  Max tokens: {poc_config.max_tokens}")
    console.print(f"  Retrieval top-k: {poc_config.retrieval_top_k}")
    console.print(f"  Chunk size: {poc_config.chunk_size}")


if __name__ == "__main__":
    app()
