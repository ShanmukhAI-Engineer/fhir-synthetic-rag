"""RAG chain for generation with context."""

from typing import Optional, Union

from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain_community.llms import Ollama
from langchain_openai import ChatOpenAI
from rich.console import Console

from src.config import config
from src.rag.retriever import FHIRRetriever

console = Console()


class RAGChain:
    """RAG chain combining retrieval and generation."""

    PROMPT_TEMPLATE = """You are a FHIR R4 expert system that generates valid synthetic patient data.

Use the following context from FHIR specifications, HL7 standards, and custom rules to generate a valid FHIR Patient resource.

CONTEXT:
{context}

USER REQUEST:
{user_prompt}

INSTRUCTIONS:
1. Generate a valid FHIR R4 Patient resource in JSON format
2. Follow all FHIR specifications and cardinality requirements
3. Use appropriate value sets and code systems
4. Ensure all required fields are present
5. Make the data realistic but clearly synthetic
6. Use example.com domains for emails, 555-01XX phone numbers
7. Include relevant fields based on the user's request (e.g., conditions, demographics)
8. Return ONLY valid JSON, no markdown code fences or explanations

Generate the FHIR Patient resource now:
"""

    def __init__(
        self,
        retriever: FHIRRetriever,
        provider: str = config.llm_provider,
        llm_model: str = config.llm_model,
        llm_base_url: str = config.llm_base_url,
        temperature: float = config.llm_temperature,
        max_tokens: int = config.llm_max_tokens,
    ):
        """Initialize RAG chain.

        Args:
            retriever: FHIR retriever
            provider: LLM provider ("ollama" or "openai")
            llm_model: LLM model name
            llm_base_url: Base URL for LLM API (Ollama)
            temperature: Generation temperature
            max_tokens: Maximum tokens to generate
        """
        self.retriever = retriever
        self.provider = provider

        # Initialize LLM based on provider
        if provider.lower() == "openai":
            console.print(f"[cyan]Initializing OpenAI LLM: {config.openai_model}[/cyan]")
            if not config.openai_api_key:
                raise ValueError(
                    "OpenAI API key not found. Set OPENAI_API_KEY environment variable."
                )
            self.llm = ChatOpenAI(
                model=config.openai_model,
                temperature=temperature,
                max_tokens=max_tokens,
                api_key=config.openai_api_key,
            )
        else:  # Default to Ollama
            console.print(f"[cyan]Initializing Ollama LLM: {llm_model}[/cyan]")
            self.llm = Ollama(
                model=llm_model,
                base_url=llm_base_url,
                temperature=temperature,
                num_predict=max_tokens,
            )

        # Create prompt template
        self.prompt = PromptTemplate(
            template=self.PROMPT_TEMPLATE,
            input_variables=["context", "user_prompt"],
        )

        # Create chain
        self.chain = LLMChain(llm=self.llm, prompt=self.prompt)

    def generate(self, user_prompt: str, context: Optional[str] = None) -> str:
        """Generate FHIR Patient resource.

        Args:
            user_prompt: User's generation request
            context: Optional pre-retrieved context. If None, will retrieve automatically

        Returns:
            Generated FHIR Patient JSON
        """
        # Retrieve context if not provided
        if context is None:
            context = self.retriever.retrieve_and_format(user_prompt)

        console.print("[cyan]Generating FHIR Patient resource...[/cyan]")

        # Generate
        result = self.chain.run(context=context, user_prompt=user_prompt)

        console.print("[green]✓ Generation complete[/green]")

        return result.strip()

    def generate_with_details(
        self, user_prompt: str
    ) -> dict:
        """Generate with additional metadata.

        Args:
            user_prompt: User's generation request

        Returns:
            Dictionary with generated resource and metadata
        """
        # Retrieve context
        documents = self.retriever.retrieve(user_prompt)
        context = self.retriever.format_context(documents)

        # Generate
        generated = self.generate(user_prompt, context=context)

        return {
            "generated_resource": generated,
            "user_prompt": user_prompt,
            "retrieved_sources": [
                doc.metadata.get("source_file", "unknown") for doc in documents
            ],
            "num_context_docs": len(documents),
        }
