"""Configuration settings for FHIR Synthetic RAG."""

import os
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field


class Config(BaseModel):
    """Application configuration."""

    # Paths
    project_root: Path = Field(default_factory=lambda: Path(__file__).parent.parent)
    data_dir: Path = Field(default_factory=lambda: Path(__file__).parent.parent / "data")
    knowledge_base_dir: Path = Field(
        default_factory=lambda: Path(__file__).parent.parent / "data" / "knowledge_base"
    )
    vector_store_dir: Path = Field(
        default_factory=lambda: Path(__file__).parent.parent / "data" / "vector_store"
    )

    # LLM settings
    llm_provider: str = Field(default="ollama")  # "ollama" or "openai"
    llm_model: str = Field(default="llama3")
    llm_base_url: str = Field(default="http://localhost:11434")  # Ollama default
    llm_temperature: float = Field(default=0.7)
    llm_max_tokens: int = Field(default=2048)

    # OpenAI settings
    openai_api_key: Optional[str] = Field(default=None)
    openai_model: str = Field(default="gpt-3.5-turbo")  # or "gpt-4"

    # Embedding settings
    embedding_model: str = Field(default="sentence-transformers/all-MiniLM-L6-v2")
    embedding_device: str = Field(default="cpu")  # or "cuda" if GPU available

    # ChromaDB settings
    chroma_collection_name: str = Field(default="fhir_knowledge_base")
    chroma_distance_function: str = Field(default="cosine")

    # RAG settings
    retrieval_top_k: int = Field(default=5)
    chunk_size: int = Field(default=1000)
    chunk_overlap: int = Field(default=200)

    # FHIR settings
    fhir_version: str = Field(default="R4")
    validate_output: bool = Field(default=True)

    class Config:
        """Pydantic config."""

        arbitrary_types_allowed = True

    def __init__(self, **kwargs):  # type: ignore
        """Initialize configuration, loading from environment if available."""
        super().__init__(**kwargs)

        # Override from environment variables
        self.llm_provider = os.getenv("LLM_PROVIDER", self.llm_provider)
        self.llm_model = os.getenv("LLM_MODEL", self.llm_model)
        self.llm_base_url = os.getenv("LLM_BASE_URL", self.llm_base_url)
        self.embedding_model = os.getenv("EMBEDDING_MODEL", self.embedding_model)

        # OpenAI configuration
        self.openai_api_key = os.getenv("OPENAI_API_KEY", self.openai_api_key)
        self.openai_model = os.getenv("OPENAI_MODEL", self.openai_model)

        # Ensure directories exist
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.knowledge_base_dir.mkdir(parents=True, exist_ok=True)
        self.vector_store_dir.mkdir(parents=True, exist_ok=True)


# Global config instance
config = Config()
