# Git Setup Guide - Push to Your Repository

Follow these steps to push this project to your own Git repository.

## 🎯 **Option A: Push to GitHub (Recommended)**

### **1. Create a GitHub Repository**

1. Go to https://github.com/new
2. Repository name: `fhir-synthetic-rag` (or your preferred name)
3. Description: "RAG-based synthetic FHIR patient data generator"
4. **Choose:** Public or Private
5. **Don't check:** "Initialize with README" (we already have files)
6. Click **"Create repository"**

You'll see a page with setup instructions. **Copy the repository URL**, it looks like:
```
https://github.com/YOUR_USERNAME/fhir-synthetic-rag.git
```

### **2. Add Remote Repository**

In the **remote workspace terminal**, run:

```bash
cd /project/workspace/fhir-synthetic-rag

# Add your repository as remote
git remote add origin https://github.com/YOUR_USERNAME/fhir-synthetic-rag.git

# Verify it was added
git remote -v
```

You should see:
```
origin  https://github.com/YOUR_USERNAME/fhir-synthetic-rag.git (fetch)
origin  https://github.com/YOUR_USERNAME/fhir-synthetic-rag.git (push)
```

### **3. Push Your Code**

```bash
# Push the feature branch
git push -u origin feature/fhir-synthetic-rag-implementation

# Also push main branch (optional)
git checkout main
git push -u origin main
```

**If prompted for credentials:**
- Username: Your GitHub username
- Password: Use a **Personal Access Token** (not your password)
  - Get token at: https://github.com/settings/tokens
  - Select: `repo` scope
  - Copy and paste the token when prompted

### **4. Create Pull Request on GitHub**

1. Go to your repository on GitHub
2. You'll see a banner: "Compare & pull request" - **Click it**
3. Or go to: **Pull Requests** tab → **New pull request**
4. Base: `main` ← Compare: `feature/fhir-synthetic-rag-implementation`
5. Add title: "Add FHIR Synthetic RAG Implementation"
6. Add description (see template below)
7. Click **"Create pull request"**

### **5. Clone to Your Local Machine**

On your **local computer**:

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/fhir-synthetic-rag.git
cd fhir-synthetic-rag

# Checkout the feature branch
git checkout feature/fhir-synthetic-rag-implementation

# Or if you merged the PR, just use main:
# git checkout main
```

**Done!** You now have the project locally.

---

## 🎯 **Option B: Push to GitLab**

### **1. Create a GitLab Repository**

1. Go to https://gitlab.com/projects/new
2. Project name: `fhir-synthetic-rag`
3. Choose visibility level
4. **Uncheck:** "Initialize repository with a README"
5. Click **"Create project"**

### **2. Add Remote and Push**

```bash
cd /project/workspace/fhir-synthetic-rag

# Add GitLab remote
git remote add origin https://gitlab.com/YOUR_USERNAME/fhir-synthetic-rag.git

# Push
git push -u origin feature/fhir-synthetic-rag-implementation
git checkout main
git push -u origin main
```

### **3. Clone to Local**

```bash
git clone https://gitlab.com/YOUR_USERNAME/fhir-synthetic-rag.git
cd fhir-synthetic-rag
git checkout feature/fhir-synthetic-rag-implementation
```

---

## 🎯 **Option C: Use SSH (If You Have SSH Keys)**

If you have SSH keys set up with GitHub/GitLab:

```bash
cd /project/workspace/fhir-synthetic-rag

# Use SSH URL instead
git remote add origin git@github.com:YOUR_USERNAME/fhir-synthetic-rag.git

# Push (no password needed with SSH)
git push -u origin feature/fhir-synthetic-rag-implementation
```

---

## 📝 **Pull Request Description Template**

Use this when creating your PR:

```markdown
# FHIR Synthetic RAG Implementation

## Overview
Complete implementation of a RAG-based synthetic FHIR Patient data generator using LangChain, Ollama (local LLM), and ChromaDB.

## Features
- ✅ RAG architecture with ChromaDB vector store
- ✅ Local LLM support via Ollama (privacy-preserving)
- ✅ Auto-fetch FHIR R4 specifications from hl7.org
- ✅ FHIR validation using fhir.resources library
- ✅ Custom rules and guidelines support
- ✅ CLI interface with multiple commands
- ✅ Python API for programmatic use
- ✅ Batch generation support
- ✅ Comprehensive tests and documentation

## What's Included
- 16 Python source files (production-ready)
- Comprehensive documentation (README, QUICKSTART, LOCAL_SETUP guides)
- FHIR spec fetcher script
- Custom rules templates
- Unit tests with pytest
- Example prompts and batch files
- Full dependency management with pyproject.toml

## Code Quality
- ✅ Linted with ruff
- ✅ Code formatted
- ✅ Type hints included
- ✅ Comprehensive docstrings
- ✅ Dependencies verified and installed

## Testing
- Unit tests for validator
- Unit tests for document loader
- All syntax checks passed

## Documentation
- README.md - Full documentation
- QUICKSTART.md - 5-minute setup guide
- LOCAL_SETUP.md - Detailed setup instructions
- DOWNLOAD_INSTRUCTIONS.md - Download options
- GIT_SETUP.md - Git setup guide

## Next Steps
1. Follow QUICKSTART.md to set up locally
2. Install Ollama and pull llama3 model
3. Run `python scripts/fetch_fhir_specs.py`
4. Run `python -m src.cli ingest`
5. Start generating!

## Commits
- Initial commit: FHIR Synthetic RAG implementation
- Fix linting issues
- Add setup guides and documentation
- Add download instructions
```

---

## ✅ **Verification Steps**

After pushing, verify on GitHub/GitLab:

1. **Check Files**: All 30+ files should be visible
2. **Check Branches**: Both `main` and `feature/fhir-synthetic-rag-implementation` exist
3. **Check Commits**: 4 commits visible
4. **Check README**: Should render nicely with formatting

---

## 🐛 **Troubleshooting**

### **Problem: Authentication Failed**

**For HTTPS:**
```bash
# Use Personal Access Token instead of password
# GitHub: https://github.com/settings/tokens
# GitLab: https://gitlab.com/-/profile/personal_access_tokens
```

**Or switch to SSH:**
```bash
# Remove HTTPS remote
git remote remove origin

# Add SSH remote
git remote add origin git@github.com:YOUR_USERNAME/fhir-synthetic-rag.git
```

### **Problem: "Remote origin already exists"**

```bash
# Remove existing remote
git remote remove origin

# Add your remote
git remote add origin YOUR_REPO_URL
```

### **Problem: Push Rejected**

```bash
# Force push (if you're sure)
git push -u origin feature/fhir-synthetic-rag-implementation --force
```

### **Problem: Large Files Warning**

The project is small, but if you get warnings:
```bash
# Check repository size
du -sh .git

# Should be under 10MB (project is ~5MB)
```

---

## 🎉 **Success!**

Once pushed, you can:

1. ✅ View code on GitHub/GitLab
2. ✅ Clone to any machine
3. ✅ Share with others
4. ✅ Track changes with version control
5. ✅ Collaborate with team members

---

## 📥 **Clone Command (Save This)**

After pushing, save this command to clone anywhere:

```bash
# HTTPS
git clone https://github.com/YOUR_USERNAME/fhir-synthetic-rag.git

# SSH
git clone git@github.com:YOUR_USERNAME/fhir-synthetic-rag.git
```

---

**Ready to push? Follow the steps above!** 🚀
