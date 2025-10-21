# Push Instructions for Enterprise LLM Branch

## ✅ Changes Have Been Committed Locally

All changes for custom enterprise LLM support have been committed to the local branch:
- **Branch:** `feature/custom-llm-enterprise-xyz`
- **Commit:** "feat: Add enterprise LLM support with custom API endpoint"

---

## 📤 To Push to GitHub

Run these commands on **your local machine**:

```bash
cd E:\shanmukh\AgenticAI\fhir-synthetic-rag

# Fetch latest changes
git fetch --all

# Checkout the new branch
git checkout feature/custom-llm-enterprise-xyz

# Pull the committed changes (or merge from remote workspace if you cloned separately)
git pull origin feature/custom-llm-enterprise-xyz

# Push to GitHub
git push -u origin feature/custom-llm-enterprise-xyz
```

If the branch doesn't exist yet on your local machine, you can create it and push:

```bash
cd E:\shanmukh\AgenticAI\fhir-synthetic-rag

# Make sure you're up to date
git fetch --all

# Create and checkout the new branch from remote
git checkout -b feature/custom-llm-enterprise-xyz origin/feature/custom-llm-enterprise-xyz

# Or if that doesn't work, manually push the remote branch
git push -u origin feature/custom-llm-enterprise-xyz
```

---

## 📋 What Was Changed

### Files Modified:
1. **src/poc_config.py** - Replaced OpenAI config with custom LLM API settings
2. **src/poc_generator.py** - Uses `requests` library to call custom API
3. **src/poc_vector_store.py** - Added offline embedding support

### Files Created:
4. **requirements.txt** - Python dependencies without OpenAI
5. **.env.enterprise.example** - Configuration template for your LLM
6. **README_ENTERPRISE.md** - Complete setup guide

---

## 🎯 What You Need to Do Next

### 1. Create Your `.env` File

```bash
cd E:\shanmukh\AgenticAI\fhir-synthetic-rag

# Copy template
copy .env.enterprise.example .env

# Edit .env with your details
notepad .env
```

**Required settings:**
```bash
LLM_API_URL=https://your-xyz-api-endpoint.com/v1/chat/completions
LLM_API_KEY=your-xyz-api-key
LLM_MODEL=Llama-3.3-70B-Instruct
```

### 2. Install Dependencies

```bash
# Activate your conda environment
conda activate fhir-poc

# Install packages
pip install -r requirements.txt
```

### 3. Test Configuration

```bash
python -m src.poc_cli stats
```

### 4. If You Get HuggingFace Error

Add to your `.env`:
```bash
HF_HUB_OFFLINE=1
TRANSFORMERS_OFFLINE=1
```

Or download the model once:
```bash
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2', cache_folder='./data/models')"
```

---

## 📖 Documentation

Read the complete setup guide:
```bash
type README_ENTERPRISE.md
```

Or view on GitHub after pushing!

---

## 🐛 If You Need Different API Format

The code expects your "xyz" API to use OpenAI-compatible format:

**Request:**
```json
{
  "model": "Llama-3.3-70B-Instruct",
  "messages": [{"role": "user", "content": "..."}],
  "temperature": 0.7,
  "max_tokens": 2048
}
```

**Response:**
```json
{
  "choices": [{"message": {"content": "..."}}]
}
```

If your API is different, you'll need to modify `src/poc_generator.py` lines 87-135.

---

## 📞 Next Steps

1. ✅ Push the branch to GitHub (commands above)
2. ✅ Pull changes on your local machine
3. ✅ Create `.env` file with your xyz API credentials
4. ✅ Install dependencies
5. ✅ Test with `python -m src.poc_cli stats`
6. ✅ Generate your first patient!

---

Good luck! 🚀
