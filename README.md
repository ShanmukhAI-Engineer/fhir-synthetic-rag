# FHIR Synthetic RAG

A RAG (Retrieval Augmented Generation) based application for generating synthetic FHIR Patient resources using local LLMs, LangChain, and ChromaDB. The system uses your custom rules, guidelines, and HL7/FHIR standards to generate valid, realistic synthetic patient data.

## Features

- 🤖 **Local LLM Support**: Uses Ollama for privacy-preserving local generation
- 📚 **RAG Architecture**: Retrieves relevant context from FHIR specs, HL7 standards, and custom rules
- ✅ **FHIR R4 Validation**: Automatic validation using `fhir.resources` library
- 🎯 **Customizable**: Bring your own rules, guidelines, and business logic
- 🔄 **Auto-fetch Specs**: Script to download official FHIR R4 specifications
- 💾 **Vector Store**: ChromaDB for efficient semantic search
- 🎨 **Rich CLI**: Beautiful command-line interface with progress indicators
- 📦 **Batch Processing**: Generate multiple patients from a single file

## Architecture

```
User Prompt → RAG Retrieval (ChromaDB) → LLM Generation (Ollama) → FHIR Validation → Valid Patient JSON
                     ↑
    FHIR Specs + HL7 Standards + Your Custom Rules
```

## Installation

### Prerequisites

1. **Python 3.10+**
2. **Ollama** (for local LLM):
   ```bash
   # Install Ollama: https://ollama.ai/
   curl -fsSL https://ollama.ai/install.sh | sh
   
   # Pull a model (e.g., llama3)
   ollama pull llama3
   ```

### Install Dependencies

```bash
# Clone the repository
cd fhir-synthetic-rag

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"
```

## Quick Start

### 1. Fetch FHIR Specifications

```bash
python scripts/fetch_fhir_specs.py
```

This downloads official FHIR R4 specifications from hl7.org into `data/knowledge_base/fhir_specs/`.

### 2. Add Your Custom Data (Optional)

Place your custom rules and guidelines in `data/knowledge_base/`:

- Copy `custom_rules_template.md` to `my_custom_rules.md` and customize it
- Copy `hl7_guidelines_template.md` to `my_hl7_guidelines.md` and add specifics
- Copy `reference_urls_template.json` to `my_references.json` and add your URLs

### 3. Ingest Documents

```bash
python -m src.cli ingest
```

This processes all documents in `data/knowledge_base/` and creates vector embeddings.

### 4. Generate Your First Patient

```bash
python -m src.cli generate "Generate a 45-year-old male patient with type 2 diabetes"
```

## Usage

### CLI Commands

#### Generate a Single Patient

```bash
# Basic generation
python -m src.cli generate "Create a 55-year-old female patient with hypertension"

# Save to file
python -m src.cli generate "Generate elderly patient" --output patient.json

# Skip validation (faster but not recommended)
python -m src.cli generate "Generate patient" --no-validate
```

#### Batch Generation

```bash
# Generate multiple patients from a JSON array of prompts
python -m src.cli batch examples/batch_prompts.json --output-dir output/
```

#### Re-ingest Documents

```bash
# Re-ingest all documents (use after adding new rules)
python -m src.cli ingest --force
```

#### Fetch FHIR Specs

```bash
# Download/update FHIR R4 specifications
python -m src.cli fetch-specs
```

#### Show Statistics

```bash
# Display system statistics
python -m src.cli stats
```

### Python API

```python
from src.generation.patient_generator import PatientGenerator

# Initialize generator
generator = PatientGenerator()

# Generate a patient
result = generator.generate(
    prompt="Generate a 35-year-old male patient with diabetes",
    validate=True
)

if result["success"]:
    patient_json = result["patient_json"]
    patient_dict = result["patient_dict"]
    print(patient_json)
else:
    print(f"Error: {result['error']}")
```

## Project Structure

```
fhir-synthetic-rag/
├── data/
│   ├── knowledge_base/          # Your knowledge base
│   │   ├── fhir_specs/          # Auto-fetched FHIR specs
│   │   ├── custom_rules_template.md
│   │   ├── hl7_guidelines_template.md
│   │   └── reference_urls_template.json
│   └── vector_store/            # ChromaDB persistence
├── src/
│   ├── config.py                # Configuration
│   ├── cli.py                   # Command-line interface
│   ├── ingestion/               # Document loading & embedding
│   │   ├── document_loader.py
│   │   └── embeddings.py
│   ├── rag/                     # RAG components
│   │   ├── retriever.py
│   │   └── chain.py
│   └── generation/              # Patient generation & validation
│       ├── patient_generator.py
│       └── validator.py
├── scripts/
│   └── fetch_fhir_specs.py      # FHIR spec fetcher
├── tests/                       # Unit tests
├── examples/                    # Example prompts
└── pyproject.toml               # Dependencies
```

## Configuration

Configuration can be set via environment variables or by modifying `src/config.py`:

```bash
# LLM settings
export LLM_MODEL="llama3"
export LLM_BASE_URL="http://localhost:11434"

# Embedding settings
export EMBEDDING_MODEL="sentence-transformers/all-MiniLM-L6-v2"
```

## Customization

### Adding Custom Rules

1. Copy the template:
   ```bash
   cp data/knowledge_base/custom_rules_template.md data/knowledge_base/my_rules.md
   ```

2. Edit `my_rules.md` with your specific requirements

3. Re-ingest:
   ```bash
   python -m src.cli ingest --force
   ```

### Example Custom Rule

```markdown
## Clinical Rules

### Diabetes Patients
- If patient has diabetes in prompt:
  - Age must be >= 10 years
  - Should include HbA1c observation reference
  - May reference endocrinologist as general practitioner
```

The RAG system will retrieve and use these rules during generation!

## Example Prompts

See `examples/sample_prompts.txt` for inspiration:

- "Generate a 45-year-old male patient with type 2 diabetes"
- "Create a pregnant female patient aged 28"
- "Generate an elderly patient aged 75, widowed, with multiple chronic conditions"
- "Create a pediatric patient aged 8 with asthma, including guardian information"
- "Generate a Hispanic male patient with Spanish as preferred language"

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_validator.py
```

## Code Quality

```bash
# Format code
black src/ tests/

# Lint
ruff src/ tests/

# Type checking
mypy src/
```

## Troubleshooting

### Ollama Connection Error

**Problem**: `Connection refused to http://localhost:11434`

**Solution**:
```bash
# Start Ollama service
ollama serve

# In another terminal, pull a model if needed
ollama pull llama3
```

### No Documents Found

**Problem**: `Warning: No documents found in knowledge base`

**Solution**:
1. Run `python scripts/fetch_fhir_specs.py` to download FHIR specs
2. Ensure `data/knowledge_base/` contains at least the template files
3. Check that files are not being ignored by .gitignore

### Validation Failures

**Problem**: Generated resources fail FHIR validation

**Solutions**:
- Add more detailed custom rules
- Include more FHIR examples in knowledge base
- Increase `retrieval_top_k` in config for more context
- Try a different/larger LLM model

### Out of Memory

**Problem**: System runs out of memory during embedding

**Solutions**:
- Use a smaller embedding model
- Reduce `chunk_size` in config
- Process documents in batches
- Increase system swap space

## Roadmap

- [ ] Support for additional FHIR resources (Observation, Condition, etc.)
- [ ] Web UI for generation
- [ ] Support for other LLM providers (OpenAI, Anthropic, etc.)
- [ ] Fine-tuning capabilities
- [ ] FHIR Bundle generation
- [ ] Advanced validation with FHIRPath
- [ ] Integration with FHIR servers
- [ ] Export to various formats (CSV, Parquet, etc.)

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Run code quality checks
6. Submit a pull request

## License

MIT License - see LICENSE file for details

## Acknowledgments

- **HL7 FHIR**: For the FHIR standard and specifications
- **LangChain**: For the RAG framework
- **ChromaDB**: For vector storage
- **Ollama**: For local LLM inference
- **fhir.resources**: For FHIR validation

## Support

- 📖 Documentation: See this README and code comments
- 🐛 Issues: https://github.com/your-org/fhir-synthetic-rag/issues
- 💬 Discussions: https://github.com/your-org/fhir-synthetic-rag/discussions

## Citation

If you use this project in your research, please cite:

```bibtex
@software{fhir_synthetic_rag,
  title = {FHIR Synthetic RAG},
  author = {Factory AI},
  year = {2024},
  url = {https://github.com/your-org/fhir-synthetic-rag}
}
```

---

**Made with ❤️ by Factory AI**
