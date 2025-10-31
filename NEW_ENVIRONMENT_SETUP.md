# 🚀 Setup POC in New Environment

## Overview

This guide helps you set up the FHIR POC in a completely new environment without cloning the entire repository.

---

## 📦 **What You Need (Minimal Files)**

### **Required Files (8 files total, ~50KB)**

**Source Code (5 files):**
```
src/
├── poc_config.py           ← Configuration management
├── poc_loader.py           ← Document loading (PDF, Excel, CSV, etc.)
├── poc_vector_store.py     ← ChromaDB + embeddings  
├── poc_generator.py        ← Custom LLM API integration
└── poc_cli.py             ← CLI interface
```

**Configuration (2 files):**
```
requirements.txt            ← Python dependencies
.env.enterprise.example     ← Configuration template
```

**Documentation (1 file):**
```
README_ENTERPRISE.md        ← Complete setup guide
```

---

## 🎯 **Method 1: Automated Download (Windows)**

### **Step 1: Download the Script**

1. Go to: https://github.com/ShanmukhAI-Engineer/fhir-synthetic-rag/blob/feature/custom-llm-enterprise-xyz/DOWNLOAD_FILES.cmd

2. Click **"Raw"** button

3. Right-click → Save As → `DOWNLOAD_FILES.cmd`

### **Step 2: Run the Script**

```cmd
DOWNLOAD_FILES.cmd
```

This will:
- ✅ Create directory structure
- ✅ Download all required files from GitHub
- ✅ Set up project folders

---

## 🎯 **Method 2: Manual Download from GitHub**

### **Step 1: Create Directory Structure**

```cmd
mkdir fhir-poc
cd fhir-poc
mkdir src
mkdir data
mkdir data\knowledge_base
```

### **Step 2: Download Files Individually**

Visit these URLs and download (click **"Raw"** then Save As):

**Source Files (save to `src/` folder):**

1. https://github.com/ShanmukhAI-Engineer/fhir-synthetic-rag/raw/feature/custom-llm-enterprise-xyz/src/poc_config.py

2. https://github.com/ShanmukhAI-Engineer/fhir-synthetic-rag/raw/feature/custom-llm-enterprise-xyz/src/poc_loader.py

3. https://github.com/ShanmukhAI-Engineer/fhir-synthetic-rag/raw/feature/custom-llm-enterprise-xyz/src/poc_vector_store.py

4. https://github.com/ShanmukhAI-Engineer/fhir-synthetic-rag/raw/feature/custom-llm-enterprise-xyz/src/poc_generator.py

5. https://github.com/ShanmukhAI-Engineer/fhir-synthetic-rag/raw/feature/custom-llm-enterprise-xyz/src/poc_cli.py

**Configuration Files (save to root folder):**

6. https://github.com/ShanmukhAI-Engineer/fhir-synthetic-rag/raw/feature/custom-llm-enterprise-xyz/requirements.txt

7. https://github.com/ShanmukhAI-Engineer/fhir-synthetic-rag/raw/feature/custom-llm-enterprise-xyz/.env.enterprise.example

8. https://github.com/ShanmukhAI-Engineer/fhir-synthetic-rag/raw/feature/custom-llm-enterprise-xyz/README_ENTERPRISE.md

### **Step 3: Create Empty __init__.py**

```cmd
echo. > src\__init__.py
```

---

## 🎯 **Method 3: Using curl/wget**

### **Windows (Git Bash or WSL):**

```bash
mkdir -p fhir-poc/src fhir-poc/data/knowledge_base
cd fhir-poc

BASE_URL="https://raw.githubusercontent.com/ShanmukhAI-Engineer/fhir-synthetic-rag/feature/custom-llm-enterprise-xyz"

# Download source files
curl -L "$BASE_URL/src/poc_config.py" -o src/poc_config.py
curl -L "$BASE_URL/src/poc_loader.py" -o src/poc_loader.py
curl -L "$BASE_URL/src/poc_vector_store.py" -o src/poc_vector_store.py
curl -L "$BASE_URL/src/poc_generator.py" -o src/poc_generator.py
curl -L "$BASE_URL/src/poc_cli.py" -o src/poc_cli.py

# Download config files
curl -L "$BASE_URL/requirements.txt" -o requirements.txt
curl -L "$BASE_URL/.env.enterprise.example" -o .env.enterprise.example
curl -L "$BASE_URL/README_ENTERPRISE.md" -o README_ENTERPRISE.md

# Create __init__.py
touch src/__init__.py

echo "✅ All files downloaded!"
```

---

## 🔧 **Setup After Download**

### **1. Verify Files**

Your directory should look like:

```
fhir-poc/
├── src/
│   ├── __init__.py
│   ├── poc_config.py
│   ├── poc_loader.py
│   ├── poc_vector_store.py
│   ├── poc_generator.py
│   └── poc_cli.py
├── data/
│   └── knowledge_base/
├── requirements.txt
├── .env.enterprise.example
└── README_ENTERPRISE.md
```

### **2. Create Conda Environment**

```cmd
conda create -n fhir-poc python=3.10 -y
conda activate fhir-poc
```

### **3. Install Dependencies**

```cmd
pip install -r requirements.txt
```

**Dependencies installed:**
- requests (custom LLM API)
- chromadb (vector store)
- sentence-transformers (embeddings)
- fhir.resources (FHIR validation)
- pypdf, pandas, openpyxl (data loading)
- typer, rich (CLI)
- And more...

### **4. Configure Environment**

```cmd
copy .env.enterprise.example .env
notepad .env
```

**Edit `.env` with your credentials:**

```bash
# REQUIRED
LLM_API_URL=https://your-xyz-endpoint.com/api
LLM_API_KEY=your-xyz-api-key
LLM_MODEL=Llama-3.3-70B-Instruct

# OPTIONAL
LLM_TIMEOUT=120
TEMPERATURE=0.7
MAX_TOKENS=2048

# For offline HuggingFace (if needed)
HF_HUB_OFFLINE=1
TRANSFORMERS_OFFLINE=1
```

### **5. Test Configuration**

```cmd
python -m src.poc_cli stats
```

**Expected output:**
```
POC: Knowledge Base Statistics

Vector Store:
  Total chunks: 0
  Collection: fhir_poc_kb
  Embedding model: sentence-transformers/all-MiniLM-L6-v2

Configuration:
  LLM model: Llama-3.3-70B-Instruct
  Temperature: 0.7
  Max tokens: 2048
  ...
```

---

## 🎯 **Usage**

### **1. Ingest Knowledge Base**

```cmd
# Add your FHIR documents to data/knowledge_base/
copy your-fhir-guidelines.pdf data\knowledge_base\

# Ingest
python -m src.poc_cli ingest data\knowledge_base\
```

### **2. Generate Single Patient**

```cmd
python -m src.poc_cli generate "45-year-old male with diabetes"
```

### **3. Generate Multiple Patients**

Create `prompts.txt`:
```
45-year-old male with diabetes
30-year-old female with hypertension
65-year-old with COPD
```

Generate:
```cmd
python -m src.poc_cli batch prompts.txt --output-dir output
```

### **4. Check Statistics**

```cmd
python -m src.poc_cli stats
```

---

## 🐛 **Troubleshooting**

### **Issue: "No module named 'src'"**

**Solution:** Make sure `src/__init__.py` exists:
```cmd
echo. > src\__init__.py
```

---

### **Issue: "Cannot connect to HuggingFace"**

**Solution 1:** Add to `.env`:
```bash
HF_HUB_OFFLINE=1
TRANSFORMERS_OFFLINE=1
```

**Solution 2:** Download model once (on a machine with internet):
```cmd
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2', cache_folder='./data/models')"
```

Then copy `./data/models/` folder to your new environment.

---

### **Issue: "LLM API URL not found"**

**Solution:** Check your `.env` file exists and has correct format:
```cmd
type .env
```

Should show:
```
LLM_API_URL=https://...
LLM_API_KEY=...
```

---

### **Issue: "Import errors"**

**Solution:** Reinstall dependencies:
```cmd
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

---

## 📊 **File Sizes**

| File | Size | Purpose |
|------|------|---------|
| poc_config.py | ~3 KB | Configuration |
| poc_loader.py | ~7 KB | Document loading |
| poc_vector_store.py | ~5 KB | Vector store |
| poc_generator.py | ~8 KB | LLM integration |
| poc_cli.py | ~6 KB | CLI interface |
| requirements.txt | ~1 KB | Dependencies |
| .env.enterprise.example | ~2 KB | Config template |
| README_ENTERPRISE.md | ~25 KB | Documentation |
| **Total** | **~57 KB** | All source files |

---

## ✅ **Verification Checklist**

After setup, verify:

- [ ] All 5 Python files in `src/` folder
- [ ] `src/__init__.py` exists (even if empty)
- [ ] `requirements.txt` in root
- [ ] `.env` file created and configured
- [ ] `data/knowledge_base/` directory exists
- [ ] Conda environment created and activated
- [ ] Dependencies installed (`pip list` shows packages)
- [ ] `python -m src.poc_cli stats` runs without errors

---

## 🚀 **Quick Start Summary**

```cmd
REM 1. Download files (use DOWNLOAD_FILES.cmd or manual)

REM 2. Setup
cd fhir-poc
conda create -n fhir-poc python=3.10 -y
conda activate fhir-poc
pip install -r requirements.txt

REM 3. Configure
copy .env.enterprise.example .env
notepad .env  REM Add your LLM credentials

REM 4. Test
python -m src.poc_cli stats

REM 5. Use
python -m src.poc_cli generate "test patient"
```

---

## 📖 **Complete Documentation**

For detailed information, see:
- **README_ENTERPRISE.md** - Complete setup guide
- **requirements.txt** - All dependencies
- **.env.enterprise.example** - Configuration options

---

## 🔗 **GitHub Links**

- **Branch:** https://github.com/ShanmukhAI-Engineer/fhir-synthetic-rag/tree/feature/custom-llm-enterprise-xyz

- **Pull Request:** https://github.com/ShanmukhAI-Engineer/fhir-synthetic-rag/pull/2

- **Direct Downloads:** See Method 2 above

---

**That's it! You now have a fully functional FHIR POC in your new environment!** 🎉

Need help? Check README_ENTERPRISE.md or ask for support! 💪
