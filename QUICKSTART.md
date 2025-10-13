# Quick Start - FHIR Synthetic RAG

Get up and running in 5 minutes! ⚡

## 1️⃣ Install Prerequisites

```bash
# Install Ollama (if not already installed)
curl -fsSL https://ollama.ai/install.sh | sh

# Pull a model
ollama pull llama3
```

## 2️⃣ Setup Project

```bash
# Navigate to project
cd fhir-synthetic-rag

# Create & activate virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"
```

## 3️⃣ Download FHIR Specs

```bash
python scripts/fetch_fhir_specs.py
```

## 4️⃣ Ingest Documents

```bash
python -m src.cli ingest
```

## 5️⃣ Generate!

In one terminal, start Ollama:
```bash
ollama serve
```

In another terminal, generate:
```bash
python -m src.cli generate "Generate a 45-year-old male patient with diabetes"
```

## 📚 Common Commands

```bash
# Generate and save to file
python -m src.cli generate "your prompt" -o output.json

# Batch generation
python -m src.cli batch examples/batch_prompts.json

# View stats
python -m src.cli stats

# Re-ingest after adding custom rules
python -m src.cli ingest --force

# Run tests
pytest
```

## 🎯 Next Steps

- See `LOCAL_SETUP.md` for detailed setup instructions
- Check `README.md` for full documentation
- Explore `examples/sample_prompts.txt` for prompt ideas
- Customize `data/knowledge_base/` templates with your rules

## 💡 Tips

1. **First run is slow**: Downloads embedding model and processes documents
2. **Keep Ollama running**: Start `ollama serve` in a separate terminal
3. **Add custom rules**: Copy and edit templates in `data/knowledge_base/`
4. **Try different models**: `ollama pull mistral` or `ollama pull phi3`

## 🆘 Troubleshooting

| Problem | Solution |
|---------|----------|
| Connection refused | Start Ollama: `ollama serve` |
| No documents found | Run: `python scripts/fetch_fhir_specs.py` |
| Import errors | Install: `pip install -e ".[dev]"` |
| Slow generation | Normal on first run, caches after |

---

**That's it!** You're ready to generate synthetic FHIR patient data. 🎉
