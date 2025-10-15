# 🚀 POC: Lightweight FHIR Patient Generator

**OpenAI + RAG + Your Custom Data**

A proof-of-concept for generating synthetic FHIR R4 Patient resources using OpenAI with retrieval-augmented generation (RAG) from your own documents.

---

## ✨ Features

- **Direct OpenAI Integration** - Uses GPT-3.5-turbo or GPT-4
- **Multi-Format Data Loading** - PDF, Excel, CSV, TXT, JSON, URLs
- **RAG with ChromaDB** - Semantic search over your knowledge base
- **FHIR R4 Validation** - Ensures valid output
- **Simple CLI** - Easy to use commands
- **Minimal Dependencies** - Lightweight and fast

---

## 🎯 Use Cases

- Testing EHR/FHIR systems
- Populating test databases
- Proof-of-concept demonstrations
- Learning FHIR and RAG

---

## 📦 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/ShanmukhAI-Engineer/fhir-synthetic-rag.git
cd fhir-synthetic-rag
git checkout poc/lightweight-openai-patient-generator
```

### 2. Install Dependencies

```bash
pip install -e .
```

### 3. Configure OpenAI

```bash
# Copy example config
cp .env.poc.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=sk-your-actual-key-here
```

Get your API key from: https://platform.openai.com/api-keys

---

## 🚀 Quick Start

### Step 1: Ingest Your Data

Add your documents to `data/knowledge_base/` then:

```bash
# Ingest all files from knowledge base
python -m src.poc_cli ingest data/knowledge_base/

# Ingest a single file
python -m src.poc_cli ingest path/to/your/document.pdf

# Ingest from URL
python -m src.poc_cli ingest https://www.hl7.org/fhir/patient.html
```

**Supported Formats:**
- PDF files (`.pdf`)
- Excel files (`.xlsx`, `.xls`)
- CSV files (`.csv`)
- Text files (`.txt`)
- JSON files (`.json`)
- Web URLs (http/https)

### Step 2: Generate Patients

```bash
# Generate a single patient
python -m src.poc_cli generate "45-year-old male patient with type 2 diabetes"

# Save to file
python -m src.poc_cli generate "pediatric patient with asthma" --output patient.json

# Skip validation (faster)
python -m src.poc_cli generate "elderly female with hypertension" --no-validate
```

### Step 3: Batch Generation

Create a file with prompts (one per line):

```bash
# prompts.txt
45-year-old male with diabetes
30-year-old female with hypertension
65-year-old male with COPD
```

Generate all:

```bash
python -m src.poc_cli batch prompts.txt --output-dir output/
```

---

## 📁 Project Structure

```
fhir-synthetic-rag/
├── src/
│   ├── poc_config.py         # Configuration
│   ├── poc_loader.py          # Document loaders
│   ├── poc_vector_store.py   # ChromaDB vector store
│   ├── poc_generator.py      # OpenAI + RAG generator
│   └── poc_cli.py            # CLI interface
├── data/
│   ├── knowledge_base/       # Your documents go here
│   └── vector_store_poc/     # Vector DB (auto-created)
├── .env                      # Your configuration
└── README_POC.md            # This file
```

---

## 🔧 Configuration

Edit `.env` file:

```bash
# Required
OPENAI_API_KEY=sk-your-key-here

# Optional (defaults shown)
OPENAI_MODEL=gpt-3.5-turbo    # or gpt-4, gpt-4-turbo-preview
TEMPERATURE=0.7                # 0.0-1.0 (higher = more creative)
MAX_TOKENS=2048               # Max response length
```

---

## 💡 Usage Examples

### Example 1: Basic Generation

```bash
python -m src.poc_cli generate "Generate a patient with diabetes and hypertension"
```

**Output:**
```json
{
  "resourceType": "Patient",
  "id": "example-001",
  "name": [{"family": "Smith", "given": ["John"]}],
  "gender": "male",
  "birthDate": "1978-05-15",
  ...
}
```

### Example 2: Load Custom Rules

```bash
# 1. Create a rules file
echo "All patients must include insurance information" > data/knowledge_base/my_rules.txt
echo "Use SNOMED CT codes for conditions" >> data/knowledge_base/my_rules.txt

# 2. Ingest it
python -m src.poc_cli ingest data/knowledge_base/ --clear

# 3. Generate (now uses your rules)
python -m src.poc_cli generate "patient with diabetes"
```

### Example 3: Load from URL

```bash
# Ingest FHIR specification directly
python -m src.poc_cli ingest https://www.hl7.org/fhir/patient.html

# Generate using that context
python -m src.poc_cli generate "FHIR-compliant patient"
```

### Example 4: Batch with Excel Data

```bash
# 1. Create Excel with your data specifications
# data/knowledge_base/patient_templates.xlsx

# 2. Ingest
python -m src.poc_cli ingest data/knowledge_base/patient_templates.xlsx

# 3. Generate batch
python -m src.poc_cli batch prompts.txt
```

---

## 📊 CLI Commands

### `ingest` - Load Data

```bash
python -m src.poc_cli ingest <source> [--clear]

Arguments:
  source       Path to file/directory or URL

Options:
  --clear      Clear existing vector store first
```

### `generate` - Generate Patient

```bash
python -m src.poc_cli generate <prompt> [--output FILE] [--no-validate]

Arguments:
  prompt           Description of patient to generate

Options:
  --output, -o     Save to file
  --no-validate    Skip FHIR validation
```

### `batch` - Batch Generation

```bash
python -m src.poc_cli batch <prompts_file> [--output-dir DIR] [--no-validate]

Arguments:
  prompts_file     File with prompts (one per line)

Options:
  --output-dir, -o   Output directory (default: output/)
  --no-validate      Skip FHIR validation
```

### `stats` - Show Statistics

```bash
python -m src.poc_cli stats
```

Shows:
- Total chunks in vector store
- Embedding model
- OpenAI model
- Configuration settings

---

## 🎨 Customization

### Adjust Generation Settings

In `.env`:

```bash
# More deterministic (consistent)
TEMPERATURE=0.2

# More creative (varied)
TEMPERATURE=0.9

# Longer responses
MAX_TOKENS=4096

# Different model
OPENAI_MODEL=gpt-4
```

### Modify Prompt Template

Edit `src/poc_generator.py`, line ~18:

```python
PROMPT_TEMPLATE = """Your custom prompt here...
Use {context} and {prompt} variables
"""
```

### Adjust RAG Settings

Edit `src/poc_config.py`:

```python
retrieval_top_k: int = Field(default=5)    # More context chunks
chunk_size: int = Field(default=1000)      # Larger chunks
chunk_overlap: int = Field(default=200)    # More overlap
```

---

## 💰 Cost Estimation

**OpenAI API costs** (approximate):

| Model | Cost per Patient | 100 Patients |
|-------|------------------|--------------|
| GPT-3.5-turbo | ~$0.001 | ~$0.10 |
| GPT-4 | ~$0.03-0.06 | ~$3-6 |
| GPT-4-turbo | ~$0.01-0.03 | ~$1-3 |

*Based on ~2K tokens per generation*

**Recommendation:** Start with GPT-3.5-turbo for testing.

---

## 🔍 How It Works

```
1. Your Documents (PDF, Excel, CSV, TXT, JSON, URLs)
   ↓
2. Document Loader (poc_loader.py)
   ↓
3. Text Chunking (1000 chars with 200 overlap)
   ↓
4. Embedding Generation (sentence-transformers)
   ↓
5. Vector Store (ChromaDB)
   ↓
6. User Prompt → Semantic Search
   ↓
7. Retrieve Top 5 Relevant Chunks
   ↓
8. Build Context + Prompt
   ↓
9. Send to OpenAI (GPT-3.5/GPT-4)
   ↓
10. Parse & Validate FHIR JSON
    ↓
11. Return Valid FHIR Patient Resource
```

---

## 🐛 Troubleshooting

### Error: "OpenAI API key not found"

**Solution:** Set your API key in `.env`:
```bash
OPENAI_API_KEY=sk-your-actual-key-here
```

### Error: "No documents loaded"

**Solution:** Check file path and format:
```bash
# Verify file exists
ls data/knowledge_base/

# Supported: .pdf, .xlsx, .xls, .csv, .txt, .json
```

### Error: "Invalid JSON generated"

**Solution:** 
1. Try lowering temperature: `TEMPERATURE=0.3`
2. Use GPT-4 for better quality
3. Add more context to knowledge base

### Error: "FHIR validation failed"

**Solution:**
1. Check generated JSON structure
2. Add FHIR specification to knowledge base
3. Skip validation for testing: `--no-validate`

---

## 📈 Performance Tips

1. **Reuse vector store** - Ingest once, generate many times
2. **Adjust chunk size** - Larger chunks = more context per retrieval
3. **Increase top-k** - More context chunks = better quality (but slower)
4. **Use GPT-3.5-turbo** - Faster and cheaper for testing
5. **Batch processing** - More efficient than one-by-one

---

## 🔐 Security

- API keys are stored in `.env` (not committed to Git)
- Generated data is synthetic (not real patient data)
- No PHI/PII is stored or transmitted beyond OpenAI API

---

## 📝 License

MIT License - See LICENSE file

---

## 🤝 Contributing

This is a POC. For production use, consider:
- Template-based generation for deterministic output
- Local LLM with Ollama for privacy
- Synthea for realistic patient journeys
- Comprehensive FHIR validation pipeline

---

## 📚 Resources

- **FHIR R4 Specification:** https://www.hl7.org/fhir/
- **OpenAI API Docs:** https://platform.openai.com/docs
- **ChromaDB Docs:** https://docs.trychroma.com/
- **FHIR Python Library:** https://github.com/nazrulworld/fhir.resources

---

## 🎯 Next Steps

1. ✅ Install and configure
2. ✅ Ingest your custom data
3. ✅ Generate test patients
4. ✅ Iterate and refine prompts
5. 🔄 Evaluate output quality
6. 🔄 Adjust configuration as needed

---

**Happy Generating!** 🚀

For questions or issues, check the main README or create an issue on GitHub.
