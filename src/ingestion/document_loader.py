"""Document loader for knowledge base files."""

import json
from pathlib import Path
from typing import List

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_core.documents import Document
from rich.console import Console

from src.config import config

console = Console()


class DocumentLoader:
    """Load and process documents from knowledge base."""

    def __init__(
        self,
        knowledge_base_dir: Path = config.knowledge_base_dir,
        chunk_size: int = config.chunk_size,
        chunk_overlap: int = config.chunk_overlap,
    ):
        """Initialize document loader.

        Args:
            knowledge_base_dir: Directory containing knowledge base files
            chunk_size: Size of text chunks for splitting
            chunk_overlap: Overlap between chunks
        """
        self.knowledge_base_dir = knowledge_base_dir
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""],
        )

    def load_documents(self) -> List[Document]:
        """Load all documents from knowledge base directory.

        Returns:
            List of loaded documents
        """
        documents = []

        console.print(
            f"[cyan]Loading documents from: {self.knowledge_base_dir}[/cyan]"
        )

        # Load markdown files
        md_docs = self._load_files_by_extension("**/*.md")
        documents.extend(md_docs)

        # Load text files
        txt_docs = self._load_files_by_extension("**/*.txt")
        documents.extend(txt_docs)

        # Load JSON files
        json_docs = self._load_json_files()
        documents.extend(json_docs)

        console.print(f"[green]✓ Loaded {len(documents)} documents[/green]")
        return documents

    def _load_files_by_extension(self, glob_pattern: str) -> List[Document]:
        """Load files matching a glob pattern.

        Args:
            glob_pattern: Glob pattern for file matching

        Returns:
            List of documents
        """
        docs = []
        for file_path in self.knowledge_base_dir.glob(glob_pattern):
            if file_path.is_file():
                try:
                    loader = TextLoader(str(file_path), encoding="utf-8")
                    file_docs = loader.load()
                    # Add metadata
                    for doc in file_docs:
                        doc.metadata["source_file"] = file_path.name
                        doc.metadata["source_type"] = file_path.suffix[1:]
                    docs.extend(file_docs)
                    console.print(f"  Loaded: {file_path.name}")
                except Exception as e:
                    console.print(
                        f"[yellow]  Warning: Could not load {file_path.name}: {e}[/yellow]"
                    )
        return docs

    def _load_json_files(self) -> List[Document]:
        """Load and process JSON files.

        Returns:
            List of documents from JSON files
        """
        docs = []
        for file_path in self.knowledge_base_dir.glob("**/*.json"):
            if file_path.is_file():
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    
                    # Convert JSON to readable text
                    text = json.dumps(data, indent=2)
                    doc = Document(
                        page_content=text,
                        metadata={
                            "source_file": file_path.name,
                            "source_type": "json",
                        },
                    )
                    docs.append(doc)
                    console.print(f"  Loaded: {file_path.name}")
                except Exception as e:
                    console.print(
                        f"[yellow]  Warning: Could not load {file_path.name}: {e}[/yellow]"
                    )
        return docs

    def split_documents(self, documents: List[Document]) -> List[Document]:
        """Split documents into chunks.

        Args:
            documents: List of documents to split

        Returns:
            List of chunked documents
        """
        console.print(
            f"[cyan]Splitting documents into chunks (size={self.chunk_size}, overlap={self.chunk_overlap})[/cyan]"
        )
        
        chunks = self.text_splitter.split_documents(documents)
        
        console.print(f"[green]✓ Created {len(chunks)} chunks[/green]")
        return chunks

    def load_and_split(self) -> List[Document]:
        """Load and split documents in one step.

        Returns:
            List of chunked documents
        """
        documents = self.load_documents()
        if not documents:
            console.print(
                "[yellow]Warning: No documents found in knowledge base[/yellow]"
            )
            return []
        
        return self.split_documents(documents)
