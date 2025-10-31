# 🎯 YOUR EXACT LLM INTEGRATION

## Your LLM Code Structure

Based on your code, you use:
- **OpenAI client** with custom base_url
- **pil.auth** for authentication
- **Custom headers** and authentication flow

---

## 📝 **EXACT Integration Code**

### **Step 1: Modify `src/poc_generator.py` Imports**

Add these imports at the top of the file (around line 1-15):

```python
from openai import OpenAI
from pil.auth import auth
```

---

### **Step 2: Modify `__init__` Method**

Replace the `__init__` method (lines 39-60) with:

```python
def __init__(self, vector_store: POCVectorStore):
    """Initialize generator with your LLM setup."""
    console.print("[cyan]Initializing Custom LLM Patient Generator...[/cyan]")
    
    self.vector_store = vector_store
    
    # Your LLM configuration (add these to .env or hardcode for testing)
    self.auth_url = os.getenv("AUTH_URL", "your-auth-url")
    self.client_url = os.getenv("CLIENT_URL", "your-client-url")
    self.app_name = os.getenv("APP_NAME", "your-app-name")
    self.client_id = os.getenv("CLIENT_ID", "your-client-id")
    self.username = os.getenv("LLM_USERNAME", "your-username")
    self.password = os.getenv("LLM_PASSWORD", "your-password")
    
    # Initialize your auth
    console.print("[cyan]Authenticating with PIL...[/cyan]")
    self.pil_auth_llm = auth(
        url=self.auth_url,
        login=True,
        password=self.password,
        user=self.username,
        client_id=self.client_id
    )
    
    # Refresh token
    self.pil_auth_llm.refresh()
    self.pil_apikey = self.pil_auth_llm.api_key  # Adjust if different attribute name
    
    # Initialize OpenAI client with your settings
    self.llm_client = OpenAI(
        base_url=self.client_url,
        api_key=self.pil_apikey,
        default_headers={
            "app-name": self.app_name,
            "client-id": self.client_id
            # Add any other headers you need
        }
    )
    
    console.print(f"[cyan]Using model: {poc_config.llm_model}[/cyan]")
    console.print("[green]✓ Generator ready[/green]")
```

---

### **Step 3: Replace LLM Call Section**

In the `generate()` method, replace lines 87-135 with:

```python
# Call Custom LLM API
console.print(f"[cyan]Calling {poc_config.llm_model} API...[/cyan]")
try:
    # ============================================================
    # YOUR EXACT LLM CODE INTEGRATION
    # ============================================================
    
    # Refresh token (optional, if needed for long sessions)
    self.pil_auth_llm.refresh()
    
    # Build messages in OpenAI format
    messages = [
        {
            "role": "system",
            "content": "You are a FHIR R4 expert. Generate synthetic patient data in valid FHIR Patient resource format. Output only valid JSON."
        },
        {
            "role": "user",
            "content": full_prompt  # This has the FHIR instructions + RAG context
        }
    ]
    
    # Call your LLM using OpenAI client
    console.print("[cyan]Sending request to LLM...[/cyan]")
    response = self.llm_client.chat.completions.create(
        messages=messages,
        model=poc_config.llm_model,  # Your MODEL (e.g., "Llama-3.3-70B-Instruct")
        temperature=poc_config.temperature,
        max_tokens=poc_config.max_tokens
    )
    
    # Extract response text
    generated_text = response.choices[0].message.content
    
    console.print(f"[green]✓ LLM response received ({len(generated_text)} chars)[/green]")
    
    # ============================================================
    # END YOUR LLM CODE
    # ============================================================
    
    # Clean up response (KEEP THIS)
    generated_text = self._clean_response(generated_text)
```

---

## 🔧 **Configuration (.env file)**

Add these to your `.env` file:

```bash
# Your LLM Authentication
AUTH_URL=https://your-auth-endpoint.com
CLIENT_URL=https://your-llm-endpoint.com/v1
APP_NAME=your-app-name
CLIENT_ID=your-client-id
LLM_USERNAME=your-username
LLM_PASSWORD=your-password

# Model configuration
LLM_MODEL=Llama-3.3-70B-Instruct
TEMPERATURE=0.7
MAX_TOKENS=2048
```

---

## 📄 **Complete Modified File**

Here's the complete modified `poc_generator.py`:

```python
"""
POC Patient Generator - Custom LLM with PIL Auth
"""
import json
import os
from typing import List, Optional
from rich.console import Console
from fhir.resources.patient import Patient

# Your LLM imports
from openai import OpenAI
from pil.auth import auth

from . import poc_config
from .poc_vector_store import POCVectorStore

console = Console()


class POCPatientGenerator:
    """Generate synthetic FHIR Patient resources using custom LLM."""
    
    def __init__(self, vector_store: POCVectorStore):
        """Initialize generator with your LLM setup."""
        console.print("[cyan]Initializing Custom LLM Patient Generator...[/cyan]")
        
        self.vector_store = vector_store
        
        # Your LLM configuration
        self.auth_url = os.getenv("AUTH_URL")
        self.client_url = os.getenv("CLIENT_URL")
        self.app_name = os.getenv("APP_NAME")
        self.client_id = os.getenv("CLIENT_ID")
        self.username = os.getenv("LLM_USERNAME")
        self.password = os.getenv("LLM_PASSWORD")
        
        # Validate required config
        if not all([self.auth_url, self.client_url, self.username, self.password]):
            raise ValueError("Missing required LLM configuration. Check .env file.")
        
        # Initialize your auth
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
        validate: bool = True
    ) -> dict:
        """Generate FHIR Patient using your LLM."""
        console.print(f"[cyan]Generating patient: {prompt}[/cyan]")
        
        # Retrieve relevant context from vector store
        console.print("[cyan]Retrieving relevant context...[/cyan]")
        docs = self.vector_store.search(prompt, top_k=poc_config.retrieval_top_k)
        console.print(f"[cyan]Using {len(docs)} context chunks[/cyan]")
        
        # Build prompt with context
        full_prompt = self._build_prompt(
            context=docs,
            prompt=prompt
        )
        
        # Call Custom LLM API
        console.print(f"[cyan]Calling {poc_config.llm_model} API...[/cyan]")
        try:
            # ============================================================
            # YOUR EXACT LLM CODE INTEGRATION
            # ============================================================
            
            # Refresh token (optional, for long sessions)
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
            
            # Clean up response
            generated_text = self._clean_response(generated_text)
            
            # Parse JSON
            patient_data = json.loads(generated_text)
            
            # Validate FHIR
            if validate:
                console.print("[cyan]Validating FHIR Patient...[/cyan]")
                patient = Patient(**patient_data)
                patient_dict = patient.dict()
                console.print("[green]✓ FHIR validation passed[/green]")
            else:
                patient_dict = patient_data
            
            console.print("[green]✓ Generation complete[/green]")
            
            return {
                "patient": patient_dict,
                "prompt": prompt,
                "context_chunks": len(docs),
                "model": poc_config.llm_model,
                "validated": validate
            }
            
        except json.JSONDecodeError as e:
            console.print(f"[red]✗ Invalid JSON response: {str(e)}[/red]")
            console.print(f"[yellow]Response preview: {generated_text[:500]}[/yellow]")
            raise
        except Exception as e:
            console.print(f"[red]✗ Generation failed: {str(e)}[/red]")
            raise
    
    def _build_prompt(self, context: List[str], prompt: str) -> str:
        """Build full prompt with RAG context."""
        context_text = "\n\n".join([f"Context {i+1}:\n{doc}" for i, doc in enumerate(context)])
        
        full_prompt = f"""You are a FHIR R4 expert. Generate a synthetic FHIR Patient resource based on the request below.

**IMPORTANT:** Output ONLY valid JSON following the FHIR R4 Patient resource schema. Do not include explanations, markdown, or any text outside the JSON.

{'Context from knowledge base:' if context_text else 'No context available.'}
{context_text}

Request: {prompt}

Generate a complete FHIR Patient resource with:
- resourceType: "Patient"
- id: unique identifier
- identifier: array with at least one identifier
- name: array with HumanName
- gender: "male", "female", "other", or "unknown"
- birthDate: YYYY-MM-DD format
- address: array with Address
- telecom: array with ContactPoint (phone, email)
- Additional clinical elements based on the request

Output only the JSON object:"""
        
        return full_prompt
    
    def _clean_response(self, text: str) -> str:
        """Clean LLM response to extract JSON."""
        # Remove markdown code blocks
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        
        # Remove leading/trailing whitespace
        text = text.strip()
        
        return text
```

---

## 🚀 **Quick Setup**

### **1. Download the modified file**

Save the complete code above to `src/poc_generator.py`

### **2. Update your `.env`**

```bash
# Your authentication
AUTH_URL=https://your-auth-url.com
CLIENT_URL=https://your-llm-endpoint.com/v1
APP_NAME=your-app
CLIENT_ID=your-client-id
LLM_USERNAME=your-username
LLM_PASSWORD=your-password

# Model config
LLM_MODEL=Llama-3.3-70B-Instruct
TEMPERATURE=0.7
MAX_TOKENS=2048
```

### **3. Install OpenAI package** (if not already)

```bash
pip install openai
```

### **4. Test**

```bash
python -m src.poc_cli generate "test patient"
```

---

## ✅ **What This Does**

1. ✅ Uses **your exact auth flow** (pil.auth)
2. ✅ Uses **OpenAI client** with your base_url
3. ✅ Handles **token refresh** automatically
4. ✅ Uses **your custom headers** (app-name, client-id)
5. ✅ Integrates with **POC's RAG system** (uses context from your documents)
6. ✅ Handles **FHIR validation** after generation

---

## 🔍 **Debug Mode**

If you have issues, add debug prints:

```python
# After line where you create response
console.print(f"[yellow]DEBUG - Response type: {type(response)}[/yellow]")
console.print(f"[yellow]DEBUG - Has choices: {hasattr(response, 'choices')}[/yellow]")
console.print(f"[yellow]DEBUG - First 200 chars: {generated_text[:200]}[/yellow]")
```

---

## 💡 **Key Points**

- **`full_prompt`** contains: System instructions + Your knowledge base context + User's patient request
- **Your LLM** gets all the RAG context automatically
- **Token refresh** happens before each call (can be adjusted)
- **All other POC features** work unchanged (vector store, FHIR validation, CLI, batch processing)

---

## 🎉 **That's It!**

Your exact LLM code is now integrated with the POC's RAG system!

**Test it:**
```bash
python -m src.poc_cli generate "45-year-old male with diabetes"
```

The LLM will receive:
- System prompt (FHIR expert instructions)
- Context from your knowledge base (PDFs, Excel files)
- Your specific patient request

And return a validated FHIR Patient resource! 🚀
