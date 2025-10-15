"""POC Document Loader - supports PDF, Excel, CSV, TXT, JSON, URLs."""

import json
from pathlib import Path
from typing import List

import pandas as pd
import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader
from rich.console import Console

console = Console()


class Document:
    """Simple document representation."""

    def __init__(self, content: str, metadata: dict):
        self.page_content = content
        self.metadata = metadata


class POCDocumentLoader:
    """Lightweight document loader for multiple formats."""

    def load_file(self, file_path: Path) -> List[Document]:
        """Load a single file based on extension."""
        console.print(f"[cyan]Loading: {file_path.name}[/cyan]")

        suffix = file_path.suffix.lower()

        if suffix == ".pdf":
            return self._load_pdf(file_path)
        elif suffix in [".xlsx", ".xls"]:
            return self._load_excel(file_path)
        elif suffix == ".csv":
            return self._load_csv(file_path)
        elif suffix == ".txt":
            return self._load_txt(file_path)
        elif suffix == ".json":
            return self._load_json(file_path)
        else:
            console.print(f"[yellow]Unsupported file type: {suffix}[/yellow]")
            return []

    def load_directory(self, dir_path: Path) -> List[Document]:
        """Load all supported files from a directory."""
        documents = []
        supported_extensions = {".pdf", ".xlsx", ".xls", ".csv", ".txt", ".json"}

        for file_path in dir_path.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
                documents.extend(self.load_file(file_path))

        console.print(f"[green]Loaded {len(documents)} documents from {dir_path}[/green]")
        return documents

    def load_url(self, url: str) -> List[Document]:
        """Load content from a URL."""
        console.print(f"[cyan]Loading URL: {url}[/cyan]")

        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, "html.parser")

            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()

            # Get text
            text = soup.get_text()
            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = " ".join(chunk for chunk in chunks if chunk)

            return [
                Document(
                    content=text,
                    metadata={"source": url, "source_type": "url"}
                )
            ]

        except Exception as e:
            console.print(f"[red]Error loading URL {url}: {e}[/red]")
            return []

    def _load_pdf(self, file_path: Path) -> List[Document]:
        """Load PDF file."""
        try:
            reader = PdfReader(file_path)
            documents = []

            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                if text.strip():
                    documents.append(
                        Document(
                            content=text,
                            metadata={
                                "source": str(file_path),
                                "source_type": "pdf",
                                "page": i + 1
                            }
                        )
                    )

            return documents

        except Exception as e:
            console.print(f"[red]Error loading PDF {file_path}: {e}[/red]")
            return []

    def _load_excel(self, file_path: Path) -> List[Document]:
        """Load Excel file."""
        try:
            df = pd.read_excel(file_path)
            # Convert to text representation
            text = df.to_string()

            return [
                Document(
                    content=text,
                    metadata={
                        "source": str(file_path),
                        "source_type": "excel",
                        "rows": len(df),
                        "columns": len(df.columns)
                    }
                )
            ]

        except Exception as e:
            console.print(f"[red]Error loading Excel {file_path}: {e}[/red]")
            return []

    def _load_csv(self, file_path: Path) -> List[Document]:
        """Load CSV file."""
        try:
            df = pd.read_csv(file_path)
            # Convert to text representation
            text = df.to_string()

            return [
                Document(
                    content=text,
                    metadata={
                        "source": str(file_path),
                        "source_type": "csv",
                        "rows": len(df),
                        "columns": len(df.columns)
                    }
                )
            ]

        except Exception as e:
            console.print(f"[red]Error loading CSV {file_path}: {e}[/red]")
            return []

    def _load_txt(self, file_path: Path) -> List[Document]:
        """Load text file."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read()

            return [
                Document(
                    content=text,
                    metadata={
                        "source": str(file_path),
                        "source_type": "txt"
                    }
                )
            ]

        except Exception as e:
            console.print(f"[red]Error loading TXT {file_path}: {e}[/red]")
            return []

    def _load_json(self, file_path: Path) -> List[Document]:
        """Load JSON file."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            # Convert JSON to readable text
            text = json.dumps(data, indent=2)

            return [
                Document(
                    content=text,
                    metadata={
                        "source": str(file_path),
                        "source_type": "json"
                    }
                )
            ]

        except Exception as e:
            console.print(f"[red]Error loading JSON {file_path}: {e}[/red]")
            return []
