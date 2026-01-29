# StructBioReasoner Installation Guide

## Complete Setup Instructions with Troubleshooting

**Estimated Setup Time**: 20-30 minutes (first-time setup)

---

## Table of Contents

1. [System Requirements](#system-requirements)
2. [Pre-Installation Checklist](#pre-installation-checklist)
3. [Step-by-Step Installation](#step-by-step-installation)
4. [Environment Configuration](#environment-configuration)
5. [Verification Steps](#verification-steps)
6. [Tutorial Files Explained](#tutorial-files-explained)
7. [Common Pitfalls & Solutions](#common-pitfalls--solutions)
8. [Platform-Specific Notes](#platform-specific-notes)
9. [Quick Reference Commands](#quick-reference-commands)

---

## Tutorial Files Explained

### ⚠️ IMPORTANT: Real vs Mock Versions

The tutorial includes **two versions** of each example script:

| File | Type | API Calls | Runtime | Cost | Use For |
|------|------|-----------|---------|------|---------|
| `*_real.py` | **REAL** | Yes | 5-15 min | $0.50-2.00 | Live demos, actual results |
| `*_MOCK.py` | **Mock** | No | 2-3 sec | Free | Offline demos, testing setup |

### Ubiquitin Thermostabilization Examples

```
ubiquitin_thermostability_real.py   ← USE THIS for actual LLM-powered design
ubiquitin_thermostability_MOCK.py   ← Simulated version (no API calls)
```

**REAL version** (`ubiquitin_thermostability_real.py`):
- Makes actual OpenAI API calls
- Uses LLM for hypothesis generation
- Runs Elo tournament with LLM-as-judge
- Takes 5-15 minutes to complete
- Costs approximately $0.50-2.00 per run

```bash
# Run the real version
python ubiquitin_thermostability_real.py --hypotheses 10 --rounds 5

# With different model
python ubiquitin_thermostability_real.py --model gpt-4o --hypotheses 5
```

**MOCK version** (`ubiquitin_thermostability_MOCK.py`):
- No API calls, completely offline
- Uses hardcoded rules and random selection
- Runs in 2-3 seconds
- Useful for testing setup or offline demos

```bash
# Run the mock version (no API needed)
python ubiquitin_thermostability_MOCK.py
```

### Nanobody Design Examples

```
nanobody_spike_rbd_real.py   ← USE THIS for actual LLM-powered design
nanobody_spike_rbd_MOCK.py   ← Simulated version (no API calls)
```

**REAL version** (`nanobody_spike_rbd_real.py`):
- Generates nanobody designs using LLM reasoning
- Evaluates designs through Elo tournament
- Provides scientifically-grounded CDR mutations

```bash
# Run the real version
python nanobody_spike_rbd_real.py --designs 10 --rounds 5 --epitope AS1

# Target different epitope
python nanobody_spike_rbd_real.py --epitope CA1 --designs 8
```

**MOCK version** (`nanobody_spike_rbd_MOCK.py`):
- Simulated design generation
- No API costs
- For workflow demonstration only

### How to Tell Which Version You're Running

**REAL version output** (takes minutes, shows API activity):
```
⚠️  Estimated API calls: ~25
⚠️  Estimated runtime: 50-125 seconds
⚠️  Estimated cost: $0.25-$1.25

--- Checking Environment ---
✓ OpenAI API key configured (ends with ...abc1)

Calling gpt-4o-mini for hypothesis generation...
API call completed in 8.3s
Tokens used: 2847
```

**MOCK version output** (runs instantly, no API messages):
```
Generated 15 hypotheses
Tournament Round 1/5
Tournament Round 2/5
...
Results saved to: ubiquitin_results.json
```

### Which Version Should I Use?

| Scenario | Recommended Version |
|----------|---------------------|
| **Live tutorial with attendees** | REAL - they should see actual LLM calls |
| **Testing your setup works** | MOCK - quick verification |
| **No internet connection** | MOCK - works offline |
| **Demonstrating workflow structure** | MOCK - fast iteration |
| **Getting actual design suggestions** | REAL - scientifically meaningful |
| **Avoiding API costs during practice** | MOCK - free |

### Visualization Scripts

The visualization scripts work with output from **either** version:

```bash
# Generate visualizations from any results file
python visualization_scripts.py
```

These create:
- `elo_progression.png` - Hypothesis quality over iterations
- `tool_validation_impact.png` - How tools reorder rankings
- `system_comparison.png` - StructBioReasoner vs Google Co-scientist
- `tutorial_summary.png` - Combined results overview

---

## System Requirements

### Minimum Requirements

| Component | Requirement |
|-----------|-------------|
| **Python** | 3.8+ (3.10 recommended) |
| **RAM** | 8 GB minimum, 16 GB recommended |
| **Disk Space** | 5 GB for full installation |
| **OS** | Linux, macOS, Windows (WSL2 recommended) |
| **Internet** | Required for API calls and package downloads |

### Required Software

```
✓ Python 3.8+
✓ Git
✓ pip (Python package manager)
✓ conda (recommended but optional)
✓ PyMOL (for visualization)
```

---

## Pre-Installation Checklist

Before starting, verify you have:

### 1. Python Version Check

```bash
python --version
# or
python3 --version
```

**Expected output**: `Python 3.8.x` or higher

⚠️ **Common Issue**: System shows Python 2.x
```bash
# Solution: Use python3 explicitly or set up alias
alias python=python3
alias pip=pip3
```

### 2. Git Installation Check

```bash
git --version
```

**If not installed**:
```bash
# Ubuntu/Debian
sudo apt-get install git

# macOS
brew install git

# Windows - download from https://git-scm.com/
```

### 3. pip Check

```bash
pip --version
# or
pip3 --version
```

**If outdated**:
```bash
python -m pip install --upgrade pip
```

---

## Step-by-Step Installation

### Step 1: Create Project Directory

```bash
# Create a dedicated workspace
mkdir -p ~/structbioreasoner_workshop
cd ~/structbioreasoner_workshop
```

### Step 2: Clone Repositories

```bash
# Clone StructBioReasoner (refactor branch)
git clone https://github.com/IDeA-ANL-ORNL/StructBioReasoner.git
cd StructBioReasoner
git checkout refactor

# Verify you're on the correct branch
git branch
# Should show: * refactor
```

⚠️ **Common Issue**: `fatal: repository not found`
```bash
# Solution: Check your internet connection and GitHub access
# Try with HTTPS explicitly:
git clone https://github.com/IDeA-ANL-ORNL/StructBioReasoner.git
```

⚠️ **Common Issue**: `error: pathspec 'refactor' did not match`
```bash
# Solution: Fetch all branches first
git fetch --all
git checkout refactor
```

### Step 3: Clone Jnana Framework

```bash
# Navigate back to workspace
cd ~/structbioreasoner_workshop

# Clone Jnana
git clone https://github.com/acadev/Jnana.git
```

### Step 4: Create Virtual Environment

**Option A: Using venv (Recommended for simplicity)**

```bash
cd ~/structbioreasoner_workshop/StructBioReasoner

# Create virtual environment
python -m venv sbr_env

# Activate it
# Linux/macOS:
source sbr_env/bin/activate

# Windows (Command Prompt):
sbr_env\Scripts\activate.bat

# Windows (PowerShell):
sbr_env\Scripts\Activate.ps1
```

**Option B: Using conda (Recommended for complex dependencies)**

```bash
# Create conda environment
conda create -n sbr_env python=3.10 -y

# Activate it
conda activate sbr_env
```

⚠️ **Common Issue**: `conda: command not found`
```bash
# Solution: Install Miniconda
# Download from: https://docs.conda.io/en/latest/miniconda.html
# Then restart your terminal
```

⚠️ **Common Issue**: PowerShell execution policy error on Windows
```powershell
# Solution: Run PowerShell as Administrator
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Step 5: Install Dependencies

```bash
# Ensure you're in StructBioReasoner directory with env activated
cd ~/structbioreasoner_workshop/StructBioReasoner

# Install main requirements
pip install -r requirements.txt
```

⚠️ **Common Issue**: `ERROR: Could not build wheels for...`
```bash
# Solution: Install build tools first

# Ubuntu/Debian:
sudo apt-get install python3-dev build-essential

# macOS:
xcode-select --install

# Then retry:
pip install -r requirements.txt
```

⚠️ **Common Issue**: Specific package fails to install
```bash
# Solution: Try installing minimal requirements first
pip install -r requirements_minimal.txt

# Then install problematic packages one by one:
pip install biopython
pip install torch  # May need special handling, see below
```

### Step 6: Install Jnana

```bash
cd ~/structbioreasoner_workshop/Jnana
pip install -e .
```

The `-e` flag installs in "editable" mode, useful for development.

⚠️ **Common Issue**: `ModuleNotFoundError` after installation
```bash
# Solution: Verify installation
pip show jnana

# If not showing, try:
pip install -e . --force-reinstall
```

### Step 7: Install PyMOL

PyMOL installation varies by platform:

**Option A: Conda (Easiest)**
```bash
conda install -c conda-forge pymol-open-source
```

**Option B: pip (Open-source version)**
```bash
pip install pymol-open-source
```

**Option C: Homebrew (macOS)**
```bash
brew install pymol
```

**Option D: System Package (Ubuntu/Debian)**
```bash
sudo apt-get install pymol
```

⚠️ **Common Issue**: PyMOL not found in Python
```bash
# Solution: Check if PyMOL is in PATH
which pymol

# For programmatic access, you may need:
pip install pymol-open-source

# Or add to PYTHONPATH:
export PYTHONPATH=$PYTHONPATH:/path/to/pymol
```

### Step 8: Install Optional Dependencies

```bash
# ESM (Protein Language Models) - requires PyTorch
pip install fair-esm

# For GPU support (if CUDA available):
pip install torch --index-url https://download.pytorch.org/whl/cu118

# Visualization
pip install matplotlib seaborn plotly

# Structural analysis
pip install mdanalysis prody
```

---

## Environment Configuration

### Step 1: Create Environment File

```bash
cd ~/structbioreasoner_workshop/StructBioReasoner

# Copy example environment file
cp .env.example .env

# Edit the file
nano .env  # or use your preferred editor
```

### Step 2: Configure API Keys

Edit `.env` with your credentials:

```bash
# Required: OpenAI API Key
OPENAI_API_KEY=sk-your-key-here

# Optional: For different models
ANTHROPIC_API_KEY=your-anthropic-key

# Optional: HuggingFace for ESM models
HF_TOKEN=your-huggingface-token

# Optional: Logging level
LOG_LEVEL=INFO
```

⚠️ **Common Issue**: API key not recognized
```bash
# Solution 1: Verify .env file is in correct location
ls -la .env

# Solution 2: Export manually for testing
export OPENAI_API_KEY="sk-your-key-here"

# Solution 3: Check for extra whitespace in .env file
cat -A .env  # Shows hidden characters
```

⚠️ **Common Issue**: `openai.error.AuthenticationError`
```bash
# Solution: Verify your API key is valid
# - Check at https://platform.openai.com/api-keys
# - Ensure billing is set up
# - Check for rate limits
```

### Step 3: Configure Python Path (if needed)

```bash
# Add to your shell profile (~/.bashrc, ~/.zshrc, etc.)
export PYTHONPATH="${PYTHONPATH}:~/structbioreasoner_workshop/StructBioReasoner"
export PYTHONPATH="${PYTHONPATH}:~/structbioreasoner_workshop/Jnana"

# Reload shell
source ~/.bashrc  # or ~/.zshrc
```

---

## Verification Steps

### Test 1: Check System Status

```bash
cd ~/structbioreasoner_workshop/StructBioReasoner
python struct_bio_reasoner.py --mode status
```

**Expected output**:
```
System Status Check
==================
✓ pymol          # PyMOL visualization available
✓ biopython      # Structural analysis available
✓ esm            # Protein language models available
✓ jnana          # Hypothesis generation available
✓ openai         # API connection working
```

### Test 2: Verify Individual Components

```python
# Run in Python interpreter
python -c "
import sys
print(f'Python: {sys.version}')

# Test imports
try:
    import Bio
    print('✓ BioPython installed')
except ImportError:
    print('✗ BioPython missing')

try:
    import pymol
    print('✓ PyMOL installed')
except ImportError:
    print('✗ PyMOL missing (may still work as CLI)')

try:
    import torch
    print(f'✓ PyTorch installed (CUDA: {torch.cuda.is_available()})')
except ImportError:
    print('✗ PyTorch missing')

try:
    import openai
    print('✓ OpenAI package installed')
except ImportError:
    print('✗ OpenAI package missing')

try:
    from jnana import ProtoGnosis
    print('✓ Jnana installed')
except ImportError:
    print('✗ Jnana missing')
"
```

### Test 3: Run Minimal Example

```bash
# Quick test
python -c "
from struct_bio_reasoner.core import ProteinEngineeringSystem
print('✓ StructBioReasoner core imports successfully')
"
```

### Test 4: Test API Connection

```python
python -c "
import openai
import os
from dotenv import load_dotenv

load_dotenv()
client = openai.OpenAI()

response = client.chat.completions.create(
    model='gpt-4o-mini',
    messages=[{'role': 'user', 'content': 'Say hello'}],
    max_tokens=10
)
print('✓ OpenAI API connection working')
print(f'  Response: {response.choices[0].message.content}')
"
```

---

## Common Pitfalls & Solutions

### Pitfall 1: Version Conflicts

**Symptom**: `ImportError` or `AttributeError` after installation

**Solution**:
```bash
# Create fresh environment
conda deactivate  # or deactivate
rm -rf sbr_env
python -m venv sbr_env
source sbr_env/bin/activate
pip install -r requirements.txt
```

### Pitfall 2: PyTorch/CUDA Issues

**Symptom**: `CUDA out of memory` or CUDA not detected

**Solution**:
```bash
# Check CUDA version
nvidia-smi

# Install matching PyTorch version
# For CUDA 11.8:
pip install torch --index-url https://download.pytorch.org/whl/cu118

# For CUDA 12.1:
pip install torch --index-url https://download.pytorch.org/whl/cu121

# For CPU only:
pip install torch --index-url https://download.pytorch.org/whl/cpu
```

### Pitfall 3: Memory Issues with ESM Models

**Symptom**: Process killed or memory error when loading ESM

**Solution**:
```python
# Use smaller ESM model
import esm
model, alphabet = esm.pretrained.esm2_t6_8M_UR50D()  # Small model

# Or limit batch size
batch_size = 1  # Process sequences one at a time
```

### Pitfall 4: PyMOL Display Issues

**Symptom**: PyMOL window doesn't open or crashes

**Solution**:
```bash
# Use headless mode for servers
pymol -c script.pml  # Command-line only

# Or set display variable
export DISPLAY=:0

# For WSL2:
export DISPLAY=$(cat /etc/resolv.conf | grep nameserver | awk '{print $2}'):0
```

### Pitfall 5: SSL Certificate Errors

**Symptom**: `SSL: CERTIFICATE_VERIFY_FAILED`

**Solution**:
```bash
# macOS - run certificate installer
/Applications/Python\ 3.x/Install\ Certificates.command

# Or set environment variable (less secure)
export SSL_CERT_FILE=$(python -c "import certifi; print(certifi.where())")

# Or disable verification (not recommended for production)
export PYTHONHTTPSVERIFY=0
```

### Pitfall 6: Import Errors After Installation

**Symptom**: `ModuleNotFoundError` despite package showing in `pip list`

**Solution**:
```bash
# Verify you're using the right Python
which python
which pip

# Ensure they match
python -m pip install package_name  # Use this instead of just pip

# Check if package is in current environment
python -c "import sys; print(sys.executable)"
```

### Pitfall 7: Rate Limiting from OpenAI

**Symptom**: `RateLimitError` during tournament evaluation

**Solution**:
```python
# Add retry logic with exponential backoff
import time
from openai import RateLimitError

def call_with_retry(func, max_retries=5):
    for attempt in range(max_retries):
        try:
            return func()
        except RateLimitError:
            wait_time = 2 ** attempt
            print(f"Rate limited. Waiting {wait_time}s...")
            time.sleep(wait_time)
    raise Exception("Max retries exceeded")
```

### Pitfall 8: Git Checkout Issues

**Symptom**: Can't switch to refactor branch, local changes conflict

**Solution**:
```bash
# Stash local changes
git stash

# Fetch and checkout
git fetch origin
git checkout refactor

# If branch doesn't exist locally
git checkout -b refactor origin/refactor

# Apply stashed changes if needed
git stash pop
```

---

## Platform-Specific Notes

### macOS

```bash
# Install Xcode command line tools (required for compilation)
xcode-select --install

# Use Homebrew for system dependencies
brew install python@3.10 git cmake

# PyMOL via Homebrew
brew install pymol

# Fix potential OpenSSL issues
brew install openssl
export LDFLAGS="-L$(brew --prefix openssl)/lib"
export CPPFLAGS="-I$(brew --prefix openssl)/include"
```

### Ubuntu/Debian Linux

```bash
# Install system dependencies
sudo apt-get update
sudo apt-get install -y \
    python3-dev \
    python3-pip \
    python3-venv \
    build-essential \
    git \
    cmake \
    libffi-dev \
    libssl-dev

# PyMOL
sudo apt-get install pymol

# For GUI applications
sudo apt-get install python3-tk
```

### Windows (WSL2 Recommended)

```powershell
# Install WSL2
wsl --install

# Then follow Linux instructions inside WSL2
```

**Native Windows Notes**:
- Use Anaconda/Miniconda for easier dependency management
- Some packages may not have Windows wheels
- Consider using Windows Subsystem for Linux (WSL2)

### HPC/Cluster Environments

```bash
# Load modules (example for ALCF/OLCF)
module load python/3.10
module load cuda/11.8
module load cmake

# Create environment in project space (not home)
cd /path/to/project
python -m venv ./sbr_env
source ./sbr_env/bin/activate

# Install with no-cache to avoid quota issues
pip install --no-cache-dir -r requirements.txt
```

---

## Quick Reference Commands

### Environment Management

```bash
# Activate environment
source sbr_env/bin/activate  # venv
conda activate sbr_env       # conda

# Deactivate
deactivate                   # venv
conda deactivate             # conda

# List installed packages
pip list

# Check specific package
pip show package_name
```

### Troubleshooting Commands

```bash
# Check Python path
python -c "import sys; print('\n'.join(sys.path))"

# Verify environment variables
env | grep -E "(OPENAI|PYTHON|PATH)"

# Check GPU availability
python -c "import torch; print(f'CUDA: {torch.cuda.is_available()}')"

# Test import chain
python -c "from struct_bio_reasoner.core import ProteinEngineeringSystem; print('OK')"
```

### Reset Environment

```bash
# Nuclear option - complete reset
deactivate 2>/dev/null
rm -rf sbr_env
python -m venv sbr_env
source sbr_env/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cd ../Jnana && pip install -e . && cd ../StructBioReasoner
```

---

## Getting Help

### During the Tutorial

1. **Check the error message carefully** - Python errors often tell you exactly what's wrong
2. **Search the error** - Copy/paste into Google or Stack Overflow
3. **Ask neighbors** - Someone else may have solved it
4. **Flag the instructor** - We're here to help!

### After the Tutorial

- **GitHub Issues**: https://github.com/IDeA-ANL-ORNL/StructBioReasoner/issues
- **Documentation**: See `docs/` folder in repository
- **Email**: [Project contact information]

---

## Verification Checklist

Before starting the tutorial exercises, confirm:

- [ ] Python 3.8+ installed and accessible
- [ ] Virtual environment created and activated
- [ ] StructBioReasoner repository cloned (refactor branch)
- [ ] Jnana framework installed
- [ ] All requirements installed without errors
- [ ] `.env` file configured with API key
- [ ] `--mode status` shows all green checkmarks
- [ ] PyMOL accessible (either GUI or command-line)

**If any items fail, refer to the troubleshooting section above or ask for help!**

---

*Installation Guide Version 1.0 | StructBioReasoner Tutorial*
