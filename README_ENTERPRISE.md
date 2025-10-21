# Enterprise LLM Integration Guide

## Overview

This POC has been adapted to work with **custom enterprise LLM providers** instead of OpenAI. It now supports:

- ✅ Custom LLM API endpoints (xyz, Azure OpenAI, AWS Bedrock, etc.)
- ✅ Llama-3.3-70B-Instruct and other enterprise models
- ✅ Offline embeddings (for air-gapped or proxy-restricted environments)
- ✅ No OpenAI dependency

---

## Quick Start

### 1. Install Dependencies

```bash
# Using conda (recommended for enterprise)
conda create -n fhir-poc python=3.10 -y
conda activate fhir-poc
pip install -r requirements.txt

# OR using venv
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate.bat  # Windows CMD
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy template
cp .env.enterprise.example .env

# Edit .env with your enterprise LLM details
# Required: LLM_API_URL, LLM_API_KEY, LLM_MODEL
```

**Example `.env` file:**

```bash
LLM_API_URL=https://api.xyz.company.com/v1/chat/completions
LLM_API_KEY=your-enterprise-api-key
LLM_MODEL=Llama-3.3-70B-Instruct
LLM_TIMEOUT=120
TEMPERATURE=0.7
MAX_TOKENS=2048
```

### 3. Test Configuration

```bash
python -m src.poc_cli stats
```

### 4. Generate FHIR Patient

```bash
python -m src.poc_cli generate "45-year-old male with type 2 diabetes"
```

---

## Supported LLM Providers

### Custom Enterprise API (like xyz)

If your company has a custom LLM endpoint:

```bash
LLM_API_URL=https://your-internal-api.com/generate
LLM_API_KEY=your-auth-token
LLM_MODEL=Llama-3.3-70B-Instruct
```

**API Format Expected:**
```json
POST /your-endpoint
Headers: {
  "Authorization": "Bearer YOUR_KEY",
  "Content-Type": "application/json"
}
Body: {
  "model": "Llama-3.3-70B-Instruct",
  "messages": [
    {"role": "system", "content": "..."},
    {"role": "user", "content": "..."}
  ],
  "temperature": 0.7,
  "max_tokens": 2048
}
```

**Response Format Expected:**
```json
{
  "choices": [
    {
      "message": {
        "content": "generated text here"
      }
    }
  ]
}
```

### Azure OpenAI

```bash
LLM_API_URL=https://your-resource.openai.azure.com/openai/deployments/your-deployment/chat/completions?api-version=2024-02-01
LLM_API_KEY=your-azure-key
LLM_MODEL=gpt-35-turbo
```

### AWS Bedrock

For Bedrock, you may need to modify `poc_generator.py` to use boto3 instead of requests.

### Other Providers

The code is designed to be flexible. If your API format differs:
1. Open `src/poc_generator.py`
2. Find the `# Call Custom LLM API` section
3. Adjust the request/response parsing logic

---

## Fixing HuggingFace Connection Errors

If you see `OSError: Could not connect to HuggingFace`, you have several options:

### Option 1: Use Offline Mode (Recommended for Enterprise)

Set these in your `.env`:

```bash
HF_HUB_OFFLINE=1
TRANSFORMERS_OFFLINE=1
```

**First-time setup:**
```bash
# Download the model once (on a machine with internet)
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"

# Copy the cache to your enterprise machine
# Cache location: ~/.cache/huggingface/ (Linux/Mac)
# or: C:\Users\USERNAME\.cache\huggingface (Windows)
```

### Option 2: Use Corporate Proxy

If behind a proxy:

```bash
HTTP_PROXY=http://proxy.company.com:8080
HTTPS_PROXY=http://proxy.company.com:8080
NO_PROXY=localhost,127.0.0.1
```

### Option 3: Pre-download Model to Local Path

```bash
# Download model to project directory
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2', cache_folder='./data/models')"
```

The code is already configured to use `./data/models` as a cache folder.

---

## Usage Examples

### Check Statistics

```bash
python -m src.poc_cli stats
```

### Ingest Knowledge Base

```bash
# From directory
python -m src.poc_cli ingest data/knowledge_base/

# From specific file
python -m src.poc_cli ingest path/to/your/fhir_guidelines.pdf

# From URL
python -m src.poc_cli ingest https://www.hl7.org/fhir/patient.html
```

### Generate Single Patient

```bash
python -m src.poc_cli generate "65-year-old female with hypertension" --output patient.json
```

### Generate Multiple Patients

Create `prompts.txt`:
```
45-year-old male with diabetes
30-year-old pregnant female
75-year-old with COPD and heart failure
```

Generate:
```bash
python -m src.poc_cli batch prompts.txt --output-dir output/
```

---

## Troubleshooting

### Issue: "LLM API URL not found"

**Solution:** Set `LLM_API_URL` in your `.env` file.

```bash
echo "LLM_API_URL=https://your-api.com/endpoint" >> .env
```

### Issue: "LLM API key not found"

**Solution:** Set `LLM_API_KEY` in your `.env` file.

```bash
echo "LLM_API_KEY=your-key-here" >> .env
```

### Issue: API returns different response format

**Solution:** Modify `src/poc_generator.py` lines 120-135:

```python
# Current code tries multiple formats:
if "choices" in response_data:
    generated_text = response_data["choices"][0]["message"]["content"]
elif "response" in response_data:
    generated_text = response_data["response"]
elif "text" in response_data:
    generated_text = response_data["text"]

# Add your custom format here
elif "your_field" in response_data:
    generated_text = response_data["your_field"]
```

### Issue: Timeout errors

**Solution:** Increase timeout in `.env`:

```bash
LLM_TIMEOUT=300  # 5 minutes
```

### Issue: Authentication errors

**Solution:** Check if your API requires different auth format:

```python
# In poc_generator.py, modify headers:
headers = {
    "Authorization": f"Bearer {self.api_key}",  # Current
    # OR try:
    # "X-API-Key": self.api_key,
    # "api-key": self.api_key,
    "Content-Type": "application/json"
}
```

---

## API Response Format Adjustments

If your LLM API returns a different format, here's how to modify the code:

### Example: Simple Response

If your API returns: `{"text": "generated content"}`

**Modify `src/poc_generator.py` line ~120:**

```python
response_data = response.json()
generated_text = response_data["text"].strip()
```

### Example: Nested Response

If your API returns: `{"result": {"output": "generated content"}}`

```python
response_data = response.json()
generated_text = response_data["result"]["output"].strip()
```

### Example: Different Message Format

If your API expects different message format, modify the payload:

```python
payload = {
    "prompt": full_prompt,  # Instead of messages
    "model": poc_config.llm_model,
    "temperature": poc_config.temperature,
    "max_length": poc_config.max_tokens
}
```

---

## Project Structure

```
.
├── src/
│   ├── poc_config.py          # Configuration (LLM endpoint, model, etc.)
│   ├── poc_generator.py       # Custom LLM API integration
│   ├── poc_loader.py          # Document loading (PDF, Excel, CSV, etc.)
│   ├── poc_vector_store.py   # ChromaDB + embeddings
│   └── poc_cli.py            # CLI commands
├── data/
│   ├── knowledge_base/        # Your documents go here
│   ├── models/                # Cached embedding models
│   └── vector_store_poc/      # ChromaDB storage
├── requirements.txt           # Python dependencies
├── .env.enterprise.example    # Template for configuration
└── README_ENTERPRISE.md       # This file
```

---

## Next Steps

1. ✅ **Test with your LLM:** Verify connectivity and response format
2. ✅ **Ingest your data:** Add FHIR guidelines, HL7 standards, etc.
3. ✅ **Generate patients:** Test with various prompts
4. ✅ **Validate FHIR:** Ensure generated data is valid
5. ✅ **Scale up:** Use batch generation for larger datasets

---

## Support

If you encounter issues:

1. Check `.env` configuration is correct
2. Test API endpoint manually with `curl` or Postman
3. Review `src/poc_generator.py` for API format mismatches
4. Check logs for detailed error messages
5. Verify network connectivity and proxy settings

---

## Security Notes

- ✅ Never commit `.env` to version control (already in `.gitignore`)
- ✅ Use environment-specific API keys
- ✅ Rotate keys regularly
- ✅ Use least-privilege access for API keys
- ✅ Monitor API usage and costs

---

**Happy FHIR Patient Generation! 🚀**
