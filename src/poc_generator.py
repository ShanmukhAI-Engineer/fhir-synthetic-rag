"""POC Patient Generator with Custom Enterprise LLM and RAG."""

import json
from typing import Optional

import requests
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
        """Initialize generator."""
        console.print("[cyan]Initializing Custom LLM Patient Generator...[/cyan]")
        
        if not poc_config.llm_api_url:
            raise ValueError(
                "LLM API URL not found. Set LLM_API_URL environment variable."
            )
        
        if not poc_config.llm_api_key:
            raise ValueError(
                "LLM API key not found. Set LLM_API_KEY environment variable."
            )
        
        self.vector_store = vector_store
        self.api_url = poc_config.llm_api_url
        self.api_key = poc_config.llm_api_key
        
        console.print(f"[cyan]Using model: {poc_config.llm_model}[/cyan]")
        console.print(f"[cyan]Endpoint: {self.api_url}[/cyan]")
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
            # Make request to custom LLM endpoint
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": poc_config.llm_model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a FHIR R4 expert. Generate only valid JSON."
                    },
                    {
                        "role": "user",
                        "content": full_prompt
                    }
                ],
                "temperature": poc_config.temperature,
                "max_tokens": poc_config.max_tokens
            }
            
            response = requests.post(
                self.api_url,
                headers=headers,
                json=payload,
                timeout=poc_config.llm_timeout
            )
            
            response.raise_for_status()  # Raise exception for bad status codes
            
            response_data = response.json()
            
            # Extract generated text (adjust based on your API's response format)
            # Common formats: response_data["choices"][0]["message"]["content"]
            # or: response_data["response"], response_data["text"], etc.
            if "choices" in response_data:
                generated_text = response_data["choices"][0]["message"]["content"].strip()
            elif "response" in response_data:
                generated_text = response_data["response"].strip()
            elif "text" in response_data:
                generated_text = response_data["text"].strip()
            else:
                # Fallback: try to get any text field
                generated_text = str(response_data).strip()
            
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
