"""POC Configuration for lightweight FHIR RAG with OpenAI."""

import os
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field


class POCConfig(BaseModel):
    """POC Configuration settings."""

    # Paths
    project_root: Path = Field(default_factory=lambda: Path(__file__).parent.parent)
    data_dir: Path = Field(default_factory=lambda: Path(__file__).parent.parent / "data")
    knowledge_base_dir: Path = Field(
        default_factory=lambda: Path(__file__).parent.parent / "data" / "knowledge_base"
    )
    vector_store_dir: Path = Field(
        default_factory=lambda: Path(__file__).parent.parent / "data" / "vector_store_poc"
    )

    # OpenAI settings
    openai_api_key: Optional[str] = Field(default=None)
    openai_model: str = Field(default="gpt-3.5-turbo")
    temperature: float = Field(default=0.7)
    max_tokens: int = Field(default=2048)

    # Embedding settings
    embedding_model: str = Field(default="sentence-transformers/all-MiniLM-L6-v2")
    embedding_device: str = Field(default="cpu")

    # RAG settings
    retrieval_top_k: int = Field(default=5)
    chunk_size: int = Field(default=1000)
    chunk_overlap: int = Field(default=200)

    # ChromaDB settings
    chroma_collection_name: str = Field(default="fhir_poc_kb")

    # FHIR settings
    validate_output: bool = Field(default=True)

    class Config:
        """Pydantic config."""

        arbitrary_types_allowed = True

    def __init__(self, **kwargs):  # type: ignore
        """Initialize configuration from environment."""
        super().__init__(**kwargs)

        # Load from environment
        self.openai_api_key = os.getenv("OPENAI_API_KEY", self.openai_api_key)
        self.openai_model = os.getenv("OPENAI_MODEL", self.openai_model)
        
        temp_str = os.getenv("TEMPERATURE")
        if temp_str:
            self.temperature = float(temp_str)
            
        max_tokens_str = os.getenv("MAX_TOKENS")
        if max_tokens_str:
            self.max_tokens = int(max_tokens_str)

        # Ensure directories exist
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.knowledge_base_dir.mkdir(parents=True, exist_ok=True)
        self.vector_store_dir.mkdir(parents=True, exist_ok=True)


# Global config instance
poc_config = POCConfig()
