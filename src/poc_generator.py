"""POC Patient Generator with Custom Enterprise LLM and RAG."""

import json
import os
from typing import Optional

from openai import OpenAI
from pil.auth import auth
from fhir.resources.patient import Patient
from rich.console import Console

from src.poc_config import poc_config
from src.poc_vector_store import POCVectorStore

console = Console()


class POCPatientGenerator:
    """Lightweight FHIR Patient generator with OpenAI + RAG."""

    PROMPT_TEMPLATE = """You are a FHIR R4 expert that generates valid synthetic patient data.

Use the following context from your knowledge base to generate a valid FHIR Patient resource:

CONTEXT:
{context}

USER REQUEST:
{prompt}

INSTRUCTIONS:
1. Generate a valid FHIR R4 Patient resource in JSON format
2. Follow all FHIR specifications and the context provided
3. Use appropriate value sets and code systems
4. Ensure all required fields are present
5. Make the data realistic but clearly synthetic
6. Use example.com domains for emails, 555-01XX phone numbers
7. Return ONLY valid JSON, no markdown code fences or explanations

Generate the FHIR Patient resource now:"""

    def __init__(self, vector_store: POCVectorStore):
        """Initialize generator with PIL auth."""
        console.print("[cyan]Initializing Custom LLM Patient Generator...[/cyan]")
        
        self.vector_store = vector_store
        
        # Your LLM configuration from environment
        self.auth_url = os.getenv("AUTH_URL")
        self.client_url = os.getenv("CLIENT_URL")
        self.app_name = os.getenv("APP_NAME")
        self.client_id = os.getenv("CLIENT_ID")
        self.username = os.getenv("LLM_USERNAME")
        self.password = os.getenv("LLM_PASSWORD")
        
        # Validate required config
        if not all([self.auth_url, self.client_url, self.username, self.password]):
            raise ValueError(
                "Missing required LLM configuration. Please set: "
                "AUTH_URL, CLIENT_URL, LLM_USERNAME, LLM_PASSWORD in .env file"
            )
        
        # Initialize your PIL auth
        console.print("[cyan]Authenticating with PIL...[/cyan]")
        try:
            self.pil_auth_llm = auth(
                url=self.auth_url,
                login=True,
                password=self.password,
                user=self.username,
                client_id=self.client_id
            )
            
            # Refresh token
            self.pil_auth_llm.refresh()
            self.pil_apikey = self.pil_auth_llm.api_key
            
            console.print("[green]✓ Authentication successful[/green]")
        except Exception as e:
            console.print(f"[red]✗ Authentication failed: {str(e)}[/red]")
            raise
        
        # Initialize OpenAI client with your settings
        self.llm_client = OpenAI(
            base_url=self.client_url,
            api_key=self.pil_apikey,
            default_headers={
                "app-name": self.app_name or "",
                "client-id": self.client_id or ""
            }
        )
        
        console.print(f"[cyan]Using model: {poc_config.llm_model}[/cyan]")
        console.print("[green]✓ Generator ready[/green]")

    def generate(
        self,
        prompt: str,
        validate: bool = None
    ) -> dict:
        """Generate FHIR Patient resource."""
        if validate is None:
            validate = poc_config.validate_output
        
        console.print(f"[cyan]Generating patient: {prompt}[/cyan]")
        
        # Retrieve relevant context
        console.print("[cyan]Retrieving relevant context...[/cyan]")
        docs = self.vector_store.search(prompt)
        
        # Format context
        context = self._format_context(docs)
        console.print(f"[cyan]Using {len(docs)} context chunks[/cyan]")
        
        # Build full prompt
        full_prompt = self.PROMPT_TEMPLATE.format(
            context=context,
            prompt=prompt
        )
        
        # Call Custom LLM API
        console.print(f"[cyan]Calling {poc_config.llm_model} API...[/cyan]")
        try:
            # ============================================================
            # YOUR EXACT LLM CODE INTEGRATION
            # ============================================================
            
            # Refresh token (for long sessions)
            try:
                self.pil_auth_llm.refresh()
                # Update API key if it changed
                self.llm_client.api_key = self.pil_auth_llm.api_key
            except Exception as e:
                console.print(f"[yellow]Warning: Token refresh failed: {str(e)}[/yellow]")
            
            # Build messages in OpenAI format
            messages = [
                {
                    "role": "system",
                    "content": "You are a FHIR R4 expert. Generate synthetic patient data in valid FHIR Patient resource format. Output only valid JSON."
                },
                {
                    "role": "user",
                    "content": full_prompt
                }
            ]
            
            # Call your LLM using OpenAI client
            console.print("[cyan]Sending request to LLM...[/cyan]")
            response = self.llm_client.chat.completions.create(
                messages=messages,
                model=poc_config.llm_model,
                temperature=poc_config.temperature,
                max_tokens=poc_config.max_tokens
            )
            
            # Extract response text
            generated_text = response.choices[0].message.content
            
            console.print(f"[green]✓ LLM response received ({len(generated_text)} chars)[/green]")
            
            # ============================================================
            # END YOUR LLM CODE
            # ============================================================
            
            # Clean up response (remove markdown if present)
            generated_text = self._clean_response(generated_text)
            
            # Parse JSON
            patient_dict = json.loads(generated_text)
            
            # Validate if requested
            if validate:
                console.print("[cyan]Validating FHIR Patient...[/cyan]")
                Patient(**patient_dict)  # This will raise if invalid
                console.print("[green]✓ FHIR validation passed[/green]")
            
            console.print("[green]✓ Generation complete[/green]")
            
            return {
                "patient": patient_dict,
                "prompt": prompt,
                "context_chunks": len(docs),
                "model": poc_config.llm_model,
                "validated": validate
            }
            
        except json.JSONDecodeError as e:
            console.print(f"[red]Error: Invalid JSON generated: {e}[/red]")
            console.print(f"[yellow]Response was: {generated_text[:500]}...[/yellow]")
            raise
        except Exception as e:
            console.print(f"[red]Error generating patient: {e}[/red]")
            raise

    def generate_batch(
        self,
        prompts: list,
        validate: bool = None
    ) -> list:
        """Generate multiple patients."""
        results = []
        
        console.print(f"[cyan]Generating {len(prompts)} patients...[/cyan]")
        
        for i, prompt in enumerate(prompts, 1):
            console.print(f"\n[cyan]--- Patient {i}/{len(prompts)} ---[/cyan]")
            try:
                result = self.generate(prompt, validate=validate)
                results.append(result)
            except Exception as e:
                console.print(f"[red]Failed to generate patient {i}: {e}[/red]")
                results.append({"error": str(e), "prompt": prompt})
        
        console.print(f"\n[green]✓ Batch generation complete: {len(results)} results[/green]")
        return results

    def _format_context(self, docs) -> str:
        """Format retrieved documents as context."""
        if not docs:
            return "No additional context available."
        
        context_parts = []
        for i, doc in enumerate(docs, 1):
            source = doc.metadata.get("source", "unknown")
            content = doc.page_content[:500]  # Truncate if too long
            context_parts.append(f"[Source {i}: {source}]\n{content}")
        
        return "\n\n".join(context_parts)

    def _clean_response(self, text: str) -> str:
        """Clean up LLM response to extract JSON."""
        # Remove markdown code fences
        text = text.strip()
        
        if text.startswith("```"):
            # Find the end of the code fence
            lines = text.split("\n")
            # Skip first line (```json or ```)
            if lines[0].strip() in ["```json", "```"]:
                lines = lines[1:]
            # Remove last line if it's ```
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            text = "\n".join(lines)
        
        return text.strip()
