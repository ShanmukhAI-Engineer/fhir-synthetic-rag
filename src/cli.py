"""Command-line interface for FHIR Synthetic RAG."""

import json
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.json import JSON
from rich.panel import Panel

from src.generation.patient_generator import PatientGenerator

app = typer.Typer(help="FHIR Synthetic RAG - Generate synthetic FHIR patient data")
console = Console()


@app.command()
def generate(
    prompt: str = typer.Argument(..., help="Prompt describing the patient to generate"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Output file path"),
    no_validate: bool = typer.Option(False, "--no-validate", help="Skip FHIR validation"),
    reingest: bool = typer.Option(False, "--reingest", help="Re-ingest documents before generating"),
) -> None:
    """Generate a synthetic FHIR Patient resource from a prompt."""
    try:
        # Initialize generator
        generator = PatientGenerator(force_reingest=reingest)
        
        # Generate
        result = generator.generate(prompt, validate=not no_validate)
        
        if result["success"]:
            patient_json = result["patient_json"]
            
            # Display result
            console.print(Panel(JSON(patient_json), title="Generated FHIR Patient", border_style="green"))
            console.print(f"\n[green]✓ Validation:[/green] {result['validation_message']}")
            console.print(f"[cyan]Sources:[/cyan] {', '.join(result['sources'])}")
            console.print(f"[cyan]Attempts:[/cyan] {result['attempts']}")
            
            # Save to file if requested
            if output:
                output.write_text(patient_json)
                console.print(f"\n[green]✓ Saved to:[/green] {output}")
        else:
            console.print(f"[red]✗ Generation failed:[/red] {result.get('error', 'Unknown error')}")
            raise typer.Exit(code=1)
            
    except Exception as e:
        console.print(f"[red]Error:[/red] {str(e)}")
        raise typer.Exit(code=1)


@app.command()
def ingest(
    force: bool = typer.Option(False, "--force", "-f", help="Force re-ingestion"),
) -> None:
    """Ingest documents into the vector store."""
    try:
        console.print("[cyan]Starting document ingestion...[/cyan]")
        generator = PatientGenerator(initialize_vector_store=False)
        generator.ingest_documents(force_recreate=force)
        console.print("[green]✓ Ingestion complete[/green]")
    except Exception as e:
        console.print(f"[red]Error:[/red] {str(e)}")
        raise typer.Exit(code=1)


@app.command()
def fetch_specs() -> None:
    """Fetch FHIR specifications from hl7.org."""
    try:
        console.print("[cyan]Fetching FHIR specifications...[/cyan]")
        import sys
        sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
        from fetch_fhir_specs import fetch_fhir_specs
        fetch_fhir_specs()
        console.print("[green]✓ FHIR specs fetched successfully[/green]")
    except Exception as e:
        console.print(f"[red]Error:[/red] {str(e)}")
        raise typer.Exit(code=1)


@app.command()
def stats() -> None:
    """Show system statistics."""
    try:
        generator = PatientGenerator(initialize_vector_store=True)
        stats_data = generator.get_stats()
        
        console.print(Panel.fit(
            "\n".join(f"[cyan]{k}:[/cyan] {v}" for k, v in stats_data.items()),
            title="System Statistics",
            border_style="blue"
        ))
    except Exception as e:
        console.print(f"[red]Error:[/red] {str(e)}")
        raise typer.Exit(code=1)


@app.command()
def batch(
    input_file: Path = typer.Argument(..., help="JSON file with array of prompts"),
    output_dir: Path = typer.Option(Path("output"), "--output-dir", "-o", help="Output directory"),
) -> None:
    """Generate multiple patients from a batch file."""
    try:
        # Load prompts
        with open(input_file) as f:
            prompts = json.load(f)
        
        if not isinstance(prompts, list):
            console.print("[red]Error:[/red] Input file must contain a JSON array of prompts")
            raise typer.Exit(code=1)
        
        # Create output directory
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize generator once
        generator = PatientGenerator()
        
        # Generate for each prompt
        results = []
        for i, prompt in enumerate(prompts, 1):
            console.print(f"\n[bold]Processing {i}/{len(prompts)}:[/bold] {prompt}")
            result = generator.generate(prompt)
            
            if result["success"]:
                # Save individual file
                output_file = output_dir / f"patient_{i:03d}.json"
                output_file.write_text(result["patient_json"])
                console.print(f"[green]✓ Saved:[/green] {output_file}")
                results.append(result["patient_dict"])
            else:
                console.print(f"[red]✗ Failed:[/red] {prompt}")
        
        # Save batch output
        batch_output = output_dir / "batch_output.json"
        batch_output.write_text(json.dumps(results, indent=2))
        console.print(f"\n[green]✓ Batch complete. Generated {len(results)}/{len(prompts)} patients[/green]")
        console.print(f"[cyan]Output directory:[/cyan] {output_dir}")
        
    except Exception as e:
        console.print(f"[red]Error:[/red] {str(e)}")
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
