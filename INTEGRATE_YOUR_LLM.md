# 🔧 Integrate Your Own LLM Code into POC

## Overview

You have your own working LLM code and want to integrate it into the POC instead of using the generic API integration.

**This is EASY!** You only need to modify ONE function in ONE file.

---

## 📍 **Where to Make Changes**

**File to modify:** `src/poc_generator.py`

**Function to change:** `generate()` method, lines 84-135

**What to replace:** The API call section with your own LLM code

---

## 🎯 **Step-by-Step Integration**

### **Step 1: Locate the Section**

Open `src/poc_generator.py` and find this section (around line 87):

```python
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
    
    response.raise_for_status()
    response_data = response.json()
    
    # Extract generated text
    if "choices" in response_data:
        generated_text = response_data["choices"][0]["message"]["content"].strip()
    elif "response" in response_data:
        generated_text = response_data["response"].strip()
    # ... etc
```

---

### **Step 2: Replace with Your LLM Code**

**Replace the entire try block** with your working LLM code.

**Important:** Your code needs to:
1. Take `full_prompt` as input (this contains the FHIR generation instructions + RAG context)
2. Return the result in `generated_text` variable

---

## 📝 **Integration Template**

Here's a template showing exactly what to replace:

```python
# Call Custom LLM API
console.print(f"[cyan]Calling {poc_config.llm_model} API...[/cyan]")
try:
    # ============================================================
    # REPLACE THIS SECTION WITH YOUR LLM CODE
    # ============================================================
    
    # YOUR LLM CODE GOES HERE
    # Input: full_prompt (contains system prompt + user instructions + RAG context)
    # Output: generated_text (the LLM's response)
    
    # Example structure (replace with your actual code):
    generated_text = your_llm_function(
        prompt=full_prompt,
        temperature=poc_config.temperature,
        max_tokens=poc_config.max_tokens
    )
    
    # ============================================================
    # END OF YOUR LLM CODE
    # ============================================================
    
    # Clean up response (keep this part)
    generated_text = self._clean_response(generated_text)
    # ... rest remains the same
```

---

## 🔍 **What is `full_prompt`?**

The `full_prompt` variable contains:

```
System Context:
You are a FHIR R4 expert. Generate synthetic patient data in valid FHIR Patient resource format.

RAG Context from Your Documents:
[Any relevant information from your PDFs, Excel files, etc.]

Task:
Generate a FHIR Patient resource for: [your prompt, e.g., "45-year-old male with diabetes"]

Output as JSON only.
```

**Just pass this entire prompt to your LLM!**

---

## 💡 **Example Integration Patterns**

### **Example 1: If You Use a Simple Function**

```python
# Call Custom LLM API
console.print(f"[cyan]Calling your LLM...[/cyan]")
try:
    # YOUR CODE - Simple function call
    from your_llm_module import call_llm  # Your import
    
    generated_text = call_llm(
        prompt=full_prompt,
        temperature=poc_config.temperature,
        max_tokens=poc_config.max_tokens
    )
    
    # Clean up response (keep this)
    generated_text = self._clean_response(generated_text)
```

---

### **Example 2: If You Use a Class/Client**

```python
# Call Custom LLM API
console.print(f"[cyan]Calling your LLM...[/cyan]")
try:
    # YOUR CODE - Using your LLM client
    from your_llm_module import YourLLMClient  # Your import
    
    client = YourLLMClient(
        api_key=self.api_key,  # Or however you initialize
        model=poc_config.llm_model
    )
    
    response = client.generate(
        prompt=full_prompt,
        temperature=poc_config.temperature,
        max_tokens=poc_config.max_tokens
    )
    
    generated_text = response  # Or however you extract the text
    
    # Clean up response (keep this)
    generated_text = self._clean_response(generated_text)
```

---

### **Example 3: If You Use Direct API Calls**

```python
# Call Custom LLM API
console.print(f"[cyan]Calling your LLM...[/cyan]")
try:
    # YOUR CODE - Direct API call with your working code
    import requests
    
    # Use YOUR actual API endpoint and auth
    response = requests.post(
        "https://your-actual-endpoint.com/api",
        headers={
            "X-API-Key": self.api_key,  # Or your auth method
            # ... your other headers
        },
        json={
            "prompt": full_prompt,  # Your API format
            "model": poc_config.llm_model,
            # ... your other parameters
        },
        timeout=poc_config.llm_timeout
    )
    
    result = response.json()
    generated_text = result["output"]  # Or however you extract it
    
    # Clean up response (keep this)
    generated_text = self._clean_response(generated_text)
```

---

## 🎯 **Minimal Change Example**

Here's the absolute minimal change you need to make:

**Before (lines 87-135):**
```python
try:
    # ... 40 lines of generic API code ...
    generated_text = response_data["choices"][0]["message"]["content"].strip()
```

**After (YOUR working code):**
```python
try:
    # YOUR WORKING LLM CODE HERE
    generated_text = your_llm_call(full_prompt)  # Replace with your actual code
    
    # That's it! Keep everything below this unchanged
```

---

## 📋 **Complete Modified Function Example**

Here's what the full function looks like after integration:

```python
def generate(
    self,
    prompt: str,
    validate: bool = True
) -> dict:
    """Generate FHIR Patient using LLM."""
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
    
    # ============================================================
    # YOUR LLM CODE GOES HERE
    # ============================================================
    console.print(f"[cyan]Calling your LLM...[/cyan]")
    try:
        # REPLACE THIS WITH YOUR WORKING LLM CODE
        from your_module import your_llm_function  # Your import
        
        generated_text = your_llm_function(
            prompt=full_prompt,
            temperature=poc_config.temperature,
            max_tokens=poc_config.max_tokens
        )
        # ============================================================
        # END OF YOUR LLM CODE
        # ============================================================
        
        # Clean up response (KEEP THIS)
        generated_text = self._clean_response(generated_text)
        
        # Parse JSON (KEEP THIS)
        patient_data = json.loads(generated_text)
        
        # Validate FHIR (KEEP THIS - optional)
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
        
    except Exception as e:
        console.print(f"[red]✗ Generation failed: {str(e)}[/red]")
        raise
```

---

## 🔧 **Configuration Changes (Optional)**

If your LLM doesn't need `LLM_API_URL` or `LLM_API_KEY`, you can:

**Option 1:** Just ignore them (leave .env empty)

**Option 2:** Remove the validation in `poc_generator.py` `__init__`:

```python
def __init__(self, vector_store: POCVectorStore):
    """Initialize generator."""
    console.print("[cyan]Initializing Custom LLM Patient Generator...[/cyan]")
    
    # REMOVE OR COMMENT OUT THESE CHECKS IF NOT NEEDED:
    # if not poc_config.llm_api_url:
    #     raise ValueError("LLM API URL not found.")
    # if not poc_config.llm_api_key:
    #     raise ValueError("LLM API key not found.")
    
    self.vector_store = vector_store
    # Store whatever you need for your LLM
    
    console.print(f"[cyan]Using model: {poc_config.llm_model}[/cyan]")
    console.print("[green]✓ Generator ready[/green]")
```

---

## 🎯 **Quick Integration Checklist**

- [ ] Open `src/poc_generator.py`
- [ ] Find line ~87: `# Call Custom LLM API`
- [ ] Replace the `try:` block with your LLM code
- [ ] Make sure your code sets `generated_text` variable
- [ ] Your code should use `full_prompt` as input
- [ ] Keep everything after `generated_text = self._clean_response(generated_text)`
- [ ] Test: `python -m src.poc_cli generate "test patient"`

---

## 🐛 **Testing Your Integration**

After modifying:

```cmd
# Test configuration
python -m src.poc_cli stats

# Test generation (this will call YOUR LLM code)
python -m src.poc_cli generate "test patient" --no-validate

# If successful, test with validation
python -m src.poc_cli generate "45-year-old male with diabetes"
```

---

## 💡 **Pro Tips**

### **Tip 1: Add Debug Prints**

```python
console.print(f"[yellow]DEBUG: Prompt length: {len(full_prompt)}[/yellow]")
console.print(f"[yellow]DEBUG: Calling your LLM...[/yellow]")
generated_text = your_llm_function(full_prompt)
console.print(f"[yellow]DEBUG: Response length: {len(generated_text)}[/yellow]")
```

### **Tip 2: Handle Errors**

```python
try:
    generated_text = your_llm_function(full_prompt)
except YourLLMException as e:
    console.print(f"[red]LLM Error: {str(e)}[/red]")
    raise
```

### **Tip 3: Use Existing Config**

You can access configuration via `poc_config`:

```python
temperature = poc_config.temperature  # 0.7
max_tokens = poc_config.max_tokens    # 2048
model = poc_config.llm_model          # "Llama-3.3-70B-Instruct"
```

---

## 📄 **Example: Complete Working Integration**

Here's a complete example showing the modified section:

```python
# Around line 87 in poc_generator.py

# Call Custom LLM API
console.print(f"[cyan]Calling {poc_config.llm_model}...[/cyan]")
try:
    # ============================================================
    # INTEGRATED USER'S LLM CODE
    # ============================================================
    
    # Import your working LLM code
    from my_llm_script import generate_with_llm
    
    # Call your function
    generated_text = generate_with_llm(
        prompt=full_prompt,
        model_name=poc_config.llm_model,
        temperature=poc_config.temperature,
        max_new_tokens=poc_config.max_tokens
    )
    
    console.print(f"[green]✓ LLM response received ({len(generated_text)} chars)[/green]")
    
    # ============================================================
    # END INTEGRATION
    # ============================================================
    
    # Clean up response (KEEP THIS PART)
    generated_text = self._clean_response(generated_text)
    
    # Parse JSON (KEEP THIS PART)
    patient_data = json.loads(generated_text)
    
    # ... rest of the function stays the same
```

---

## 🚀 **Summary**

**What to change:**
- ✅ ONE file: `src/poc_generator.py`
- ✅ ONE section: Lines 87-135 (the API call)
- ✅ Replace with: Your working LLM code

**What to keep:**
- ✅ Everything before line 87 (prompt building, RAG context)
- ✅ Everything after line 135 (JSON cleaning, FHIR validation)
- ✅ All other files unchanged

**Input to your LLM:**
- ✅ `full_prompt` variable (string with instructions + context)

**Output from your LLM:**
- ✅ Set `generated_text` variable (string with JSON response)

---

## 🆘 **Need Help?**

Share your LLM code structure and I can show you the exact integration!

Example information helpful to share:
- How do you call your LLM? (function name, parameters)
- What does your LLM code look like? (just the call structure)
- What does it return?

Then I can give you the exact code to paste! 🎯

---

**That's it! Just replace ~50 lines of API code with your working LLM code!** 🚀
