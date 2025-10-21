"""POC Configuration for lightweight FHIR RAG with Custom Enterprise LLM."""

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

    # Custom Enterprise LLM settings
    llm_api_url: Optional[str] = Field(default=None)
    llm_api_key: Optional[str] = Field(default=None)
    llm_model: str = Field(default="Llama-3.3-70B-Instruct")
    llm_timeout: int = Field(default=120)  # seconds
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
        self.llm_api_url = os.getenv("LLM_API_URL", self.llm_api_url)
        self.llm_api_key = os.getenv("LLM_API_KEY", self.llm_api_key)
        self.llm_model = os.getenv("LLM_MODEL", self.llm_model)
        
        timeout_str = os.getenv("LLM_TIMEOUT")
        if timeout_str:
            self.llm_timeout = int(timeout_str)
        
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
