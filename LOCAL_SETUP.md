# Local Setup Guide - FHIR Synthetic RAG

This guide will help you set up and run the FHIR Synthetic RAG project on your local machine.

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

### 1. Python 3.10 or higher
```bash
# Check your Python version
python --version  # or python3 --version
```

If you need to install Python: https://www.python.org/downloads/

### 2. Ollama (Local LLM)
This project uses Ollama to run local language models.

**Installation:**
```bash
# macOS/Linux
curl -fsSL https://ollama.ai/install.sh | sh

# Windows: Download from https://ollama.ai/download
```

**Pull a model:**
```bash
# Pull llama3 (recommended)
ollama pull llama3

# Or try other models:
# ollama pull mistral
# ollama pull phi3
```

### 3. Git (to clone the repository)
```bash
git --version
```

---

## 🚀 Quick Start

### Step 1: Get the Project Files

If you have access to the remote workspace, copy the entire `fhir-synthetic-rag` directory to your local machine.

Or if it's in a Git repository:
```bash
git clone <repository-url>
cd fhir-synthetic-rag
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt.

### Step 3: Install Dependencies

```bash
# Install the project and all dependencies
pip install -e ".[dev]"

# This will install:
# - langchain, langchain-community
# - chromadb
# - sentence-transformers
# - fhir.resources
# - pytest, black, ruff, mypy
# - and all other dependencies
```

### Step 4: Start Ollama

In a **separate terminal window**, start the Ollama service:

```bash
ollama serve
```

Keep this terminal running while using the application.

### Step 5: Fetch FHIR Specifications

Download official FHIR R4 specifications:

```bash
python scripts/fetch_fhir_specs.py
```

This downloads FHIR Patient resource specs, value sets, and data types into `data/knowledge_base/fhir_specs/`.

### Step 6: (Optional) Add Your Custom Data

Customize the templates in `data/knowledge_base/`:

```bash
# Copy templates and customize them
cp data/knowledge_base/custom_rules_template.md data/knowledge_base/my_custom_rules.md
cp data/knowledge_base/hl7_guidelines_template.md data/knowledge_base/my_guidelines.md
cp data/knowledge_base/reference_urls_template.json data/knowledge_base/my_references.json

# Edit the files with your specific rules and guidelines
```

### Step 7: Ingest Documents

Process all documents and create vector embeddings:

```bash
python -m src.cli ingest
```

This will:
- Load all documents from `data/knowledge_base/`
- Split them into chunks
- Create embeddings using sentence-transformers
- Store in ChromaDB vector store

**Expected output:**
```
Loading documents from: data/knowledge_base
  Loaded: custom_rules_template.md
  Loaded: hl7_guidelines_template.md
  Loaded: reference_urls_template.json
  ...
✓ Loaded X documents
Splitting documents into chunks...
✓ Created Y chunks
Initializing embedding model: sentence-transformers/all-MiniLM-L6-v2
Creating vector store with Y chunks...
✓ Vector store created successfully
```

### Step 8: Generate Your First Patient!

```bash
python -m src.cli generate "Generate a 45-year-old male patient with type 2 diabetes"
```

---

## 🎯 Usage Examples

### Generate a Single Patient

```bash
# Basic generation
python -m src.cli generate "Create a 55-year-old female patient with hypertension"

# Save to file
python -m src.cli generate "Generate elderly patient with COPD" --output patient_001.json

# Skip validation (faster, but not recommended)
python -m src.cli generate "Generate patient" --no-validate
```

### Batch Generation

```bash
# Generate multiple patients from prompts file
python -m src.cli batch examples/batch_prompts.json --output-dir output/

# This creates:
# output/patient_001.json
# output/patient_002.json
# ...
# output/batch_output.json
```

### View Statistics

```bash
python -m src.cli stats
```

### Re-ingest After Adding Custom Rules

```bash
# Add your custom rules to data/knowledge_base/
# Then force re-ingestion:
python -m src.cli ingest --force
```

---

## 🐍 Python API Usage

You can also use the package programmatically:

```python
from src.generation.patient_generator import PatientGenerator

# Initialize generator (first time will take a moment)
generator = PatientGenerator()

# Generate a patient
result = generator.generate(
    prompt="Generate a 35-year-old male patient with diabetes and hypertension",
    validate=True  # Validates against FHIR R4 schema
)

if result["success"]:
    # Access the generated patient
    patient_json = result["patient_json"]      # JSON string
    patient_dict = result["patient_dict"]      # Python dict
    patient_obj = result["patient_object"]     # FHIR Patient object
    
    print(patient_json)
    
    # Metadata
    print(f"Sources used: {result['sources']}")
    print(f"Attempts: {result['attempts']}")
else:
    print(f"Error: {result['error']}")
```

---

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root:

```bash
# LLM settings
LLM_MODEL=llama3
LLM_BASE_URL=http://localhost:11434

# Embedding settings
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# Optional: Use GPU if available
# EMBEDDING_DEVICE=cuda
```

### Modify Config Directly

Edit `src/config.py` to change default settings:

```python
# RAG settings
retrieval_top_k: int = 5        # Number of context documents to retrieve
chunk_size: int = 1000          # Document chunk size
chunk_overlap: int = 200        # Overlap between chunks

# LLM settings
llm_temperature: float = 0.7    # Generation temperature (0.0-1.0)
llm_max_tokens: int = 2048      # Max tokens to generate
```

---

## ✅ Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_validator.py -v

# Run with verbose output
pytest -v
```

---

## 🎨 Code Quality

Format and lint your code:

```bash
# Format code
black src/ tests/

# Lint
ruff check src/ tests/

# Type checking
mypy src/
```

---

## 🐛 Troubleshooting

### Problem: "Connection refused to http://localhost:11434"

**Solution:** Ollama is not running. Start it in a separate terminal:
```bash
ollama serve
```

### Problem: "No documents found in knowledge base"

**Solutions:**
1. Run `python scripts/fetch_fhir_specs.py` to download FHIR specs
2. Ensure `data/knowledge_base/` contains template files
3. Check `.gitignore` isn't excluding your files

### Problem: Slow first run

**Expected:** The first time you run the application, it needs to:
- Download the embedding model (~90MB)
- Process and embed all documents
- Create the vector store

Subsequent runs will be much faster as everything is cached.

### Problem: Import errors

**Solution:** Make sure you installed in editable mode:
```bash
pip install -e ".[dev]"
```

### Problem: FHIR validation errors

**Solutions:**
- The LLM might need better context. Add more detailed custom rules.
- Try a larger/better model: `ollama pull llama3:70b`
- Increase `retrieval_top_k` in config for more context
- Check the generated JSON manually and add examples to knowledge base

### Problem: Out of memory

**Solutions:**
- Use a smaller embedding model
- Reduce `chunk_size` in config
- Close other applications
- Use CPU instead of GPU if having GPU memory issues

---

## 📂 Project Structure

```
fhir-synthetic-rag/
├── data/
│   ├── knowledge_base/          # Your knowledge base files
│   │   ├── fhir_specs/          # Auto-downloaded FHIR specs
│   │   ├── custom_rules_template.md
│   │   ├── hl7_guidelines_template.md
│   │   └── reference_urls_template.json
│   └── vector_store/            # ChromaDB vector store (auto-created)
├── src/
│   ├── config.py                # Configuration
│   ├── cli.py                   # CLI commands
│   ├── ingestion/               # Document loading & embedding
│   ├── rag/                     # RAG retrieval & generation
│   └── generation/              # Patient generation & validation
├── scripts/
│   └── fetch_fhir_specs.py      # FHIR spec fetcher
├── tests/                       # Unit tests
├── examples/                    # Example prompts
├── pyproject.toml               # Dependencies & config
└── README.md                    # Main documentation
```

---

## 🔄 Workflow

1. **Setup** (one time):
   - Install Python, Ollama, dependencies
   - Fetch FHIR specs
   - Add custom rules (optional)
   - Ingest documents

2. **Generate**:
   - Write your prompt
   - Run: `python -m src.cli generate "your prompt"`
   - Get validated FHIR Patient JSON

3. **Iterate**:
   - Add more custom rules to improve generation
   - Re-ingest: `python -m src.cli ingest --force`
   - Generate again

---

## 📖 Next Steps

1. **Explore Examples:**
   - Check `examples/sample_prompts.txt` for prompt ideas
   - Try batch generation with `examples/batch_prompts.json`

2. **Customize Rules:**
   - Edit the templates in `data/knowledge_base/`
   - Add your organization's specific requirements
   - Include clinical guidelines, value set preferences, etc.

3. **Experiment with Models:**
   ```bash
   # Try different Ollama models
   ollama pull mistral
   ollama pull phi3
   
   # Update config or set env var
   export LLM_MODEL=mistral
   ```

4. **Integrate:**
   - Use the Python API in your applications
   - Export to FHIR servers
   - Build custom workflows

---

## 🆘 Need Help?

- **Documentation:** See README.md
- **Examples:** Check `examples/` directory
- **Code:** Well-commented source in `src/`
- **Tests:** See `tests/` for usage examples

---

## 🎉 Success!

If you see output like this, you're all set:

```
======================================================================
Initializing FHIR Synthetic RAG Patient Generator
======================================================================
Initializing embedding model: sentence-transformers/all-MiniLM-L6-v2
Loading existing vector store: fhir_knowledge_base
✓ Loaded vector store with 150 documents
Initializing LLM: llama3
✓ Initialization complete
======================================================================

Retrieving relevant context for query...
✓ Retrieved 5 relevant documents
Generating FHIR Patient resource...
✓ Generation complete
✓ FHIR validation passed
✓ Generated valid FHIR Patient resource
```

Happy generating! 🚀
