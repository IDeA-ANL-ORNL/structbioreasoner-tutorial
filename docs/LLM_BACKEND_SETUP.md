# LLM Backend Setup Guide

## Choose Your LLM Provider

The StructBioReasoner tutorials support multiple LLM backends. Choose the one that works best for your situation:

| Provider | Pros | Cons | Best For |
|----------|------|------|----------|
| **OpenAI** | High quality, easy setup | Requires API key, costs money | Quick start, best results |
| **Google Gemini** | Free tier available, good quality | Rate limits on free tier | Free access, good quality |
| **vLLM + Llama** | Free, runs locally, no data sharing | Requires GPU, setup complexity | HPC users, privacy-conscious |
| **Ollama** | Easiest local setup, free | Lower quality on small models | Laptops, offline use |

---

## Option 1: OpenAI (Recommended for beginners)

### Setup

```bash
# Install
pip install openai

# Get API key from: https://platform.openai.com/api-keys
export OPENAI_API_KEY="sk-your-key-here"
```

### Test

```bash
python llm_backends.py --provider openai --prompt "What is ubiquitin?"
```

### Available Models

| Model | Context | Quality | Cost |
|-------|---------|---------|------|
| `gpt-4o` | 128K | Highest | ~$5/1M tokens |
| `gpt-4o-mini` | 128K | High | ~$0.15/1M tokens |
| `gpt-4-turbo` | 128K | High | ~$10/1M tokens |

### Usage in Scripts

```python
from llm_backends import get_llm_client

client = get_llm_client(provider="openai", model="gpt-4o-mini")
response = client.generate("Design a stabilizing mutation for ubiquitin")
```

---

## Option 2: Google Gemini (Free tier available)

### Setup

```bash
# Install
pip install google-generativeai

# Get API key from: https://makersuite.google.com/app/apikey
export GOOGLE_API_KEY="your-gemini-api-key"
```

### Test

```bash
python llm_backends.py --provider gemini --prompt "What is ubiquitin?"
```

### Available Models

| Model | Context | Quality | Cost |
|-------|---------|---------|------|
| `gemini-1.5-pro` | 1M | Highest | Free tier + paid |
| `gemini-1.5-flash` | 1M | High | Free tier + paid |
| `gemini-2.0-flash-exp` | 1M | High | Free tier |

### Free Tier Limits

- 15 requests per minute
- 1 million tokens per minute
- 1,500 requests per day

### Usage in Scripts

```python
from llm_backends import get_llm_client

client = get_llm_client(provider="gemini", model="gemini-1.5-flash")
response = client.generate("Design a stabilizing mutation for ubiquitin")
```

---

## Option 3: vLLM with Llama Models (Local/HPC)

### What is vLLM?

vLLM is a high-throughput inference engine for LLMs. It provides an OpenAI-compatible API, making it easy to use with existing code.

### Hardware Requirements

| Model | GPU Memory | Recommended GPU |
|-------|------------|-----------------|
| Llama 3.1 8B | 16GB | RTX 4090, A100 |
| Llama 3.1 70B | 140GB | 2-4x A100 80GB |
| Llama 3.3 70B | 140GB | 2-4x A100 80GB |
| Llama 4 Scout 17B | 35GB | A100 40GB |

### Installation

```bash
# Install vLLM (requires CUDA)
pip install vllm

# For AMD GPUs (ROCm)
pip install vllm --extra-index-url https://download.pytorch.org/whl/rocm6.0
```

### Download Llama Models

You need to accept the license on Hugging Face first:
1. Go to https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct
2. Accept the license agreement
3. Generate a Hugging Face token at https://huggingface.co/settings/tokens

```bash
# Login to Hugging Face
pip install huggingface_hub
huggingface-cli login

# Models will be downloaded automatically when you start vLLM
```

### Start vLLM Server

#### Llama 3.1 8B (Single GPU)

```bash
python -m vllm.entrypoints.openai.api_server \
    --model meta-llama/Llama-3.1-8B-Instruct \
    --port 8000 \
    --host 0.0.0.0
```

#### Llama 3.1 70B (Multi-GPU)

```bash
python -m vllm.entrypoints.openai.api_server \
    --model meta-llama/Llama-3.1-70B-Instruct \
    --port 8000 \
    --host 0.0.0.0 \
    --tensor-parallel-size 4  # Number of GPUs
```

#### Llama 3.3 70B (Latest)

```bash
python -m vllm.entrypoints.openai.api_server \
    --model meta-llama/Llama-3.3-70B-Instruct \
    --port 8000 \
    --host 0.0.0.0 \
    --tensor-parallel-size 4
```

#### Llama 4 Scout (Mixture of Experts)

```bash
python -m vllm.entrypoints.openai.api_server \
    --model meta-llama/Llama-4-Scout-17B-16E-Instruct \
    --port 8000 \
    --host 0.0.0.0 \
    --tensor-parallel-size 2
```

### Configure Environment

```bash
# Point to your vLLM server
export VLLM_API_BASE="http://localhost:8000/v1"

# Or if running on a different machine
export VLLM_API_BASE="http://gpu-server.local:8000/v1"
```

### Test

```bash
# Check server is running
curl http://localhost:8000/v1/models

# Test with our client
python llm_backends.py --provider vllm --model meta-llama/Llama-3.1-8B-Instruct
```

### HPC/SLURM Setup

```bash
#!/bin/bash
#SBATCH --job-name=vllm-server
#SBATCH --nodes=1
#SBATCH --gres=gpu:4
#SBATCH --time=24:00:00
#SBATCH --partition=gpu

module load cuda/12.1
module load python/3.10

source ~/vllm_env/bin/activate

python -m vllm.entrypoints.openai.api_server \
    --model meta-llama/Llama-3.1-70B-Instruct \
    --port 8000 \
    --host 0.0.0.0 \
    --tensor-parallel-size 4
```

### Usage in Scripts

```python
from llm_backends import get_llm_client

# Llama 3.1
client = get_llm_client(
    provider="vllm",
    model="meta-llama/Llama-3.1-8B-Instruct",
    api_base="http://localhost:8000/v1"
)

# Llama 3.3
client = get_llm_client(
    provider="vllm",
    model="meta-llama/Llama-3.3-70B-Instruct"
)

# Llama 4
client = get_llm_client(
    provider="vllm",
    model="meta-llama/Llama-4-Scout-17B-16E-Instruct"
)

response = client.generate("Design a stabilizing mutation for ubiquitin")
```

---

## Option 4: Ollama (Easiest Local Setup)

### What is Ollama?

Ollama makes it incredibly easy to run LLMs locally. One command to install, one command to run.

### Installation

#### macOS

```bash
brew install ollama
```

#### Linux

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

#### Windows

Download from https://ollama.com/download

### Download Models

```bash
# Llama 3.1 8B (recommended for most laptops)
ollama pull llama3.1:8b

# Llama 3.1 70B (requires 64GB+ RAM or GPU)
ollama pull llama3.1:70b

# Llama 3.3 70B
ollama pull llama3.3:70b

# Smaller models for low-memory systems
ollama pull llama3.2:3b
ollama pull phi3:mini
```

### Start Server

```bash
# Start Ollama server (if not auto-started)
ollama serve
```

### Test

```bash
# Quick test
ollama run llama3.1:8b "What is ubiquitin?"

# Test with our client
python llm_backends.py --provider ollama --model llama3.1:8b
```

### Configure Environment

```bash
# Default is localhost:11434
export OLLAMA_API_BASE="http://localhost:11434"
```

### Usage in Scripts

```python
from llm_backends import get_llm_client

client = get_llm_client(provider="ollama", model="llama3.1:8b")
response = client.generate("Design a stabilizing mutation for ubiquitin")
```

### Memory Requirements

| Model | RAM (CPU) | VRAM (GPU) |
|-------|-----------|------------|
| llama3.2:3b | 4GB | 4GB |
| llama3.1:8b | 8GB | 8GB |
| llama3.1:70b | 64GB | 48GB |

---

## Quick Configuration Summary

### Environment Variables

Add to your `.env` file or shell profile:

```bash
# Choose ONE provider and set its API key/URL

# Option 1: OpenAI
export OPENAI_API_KEY="sk-..."
export LLM_PROVIDER="openai"
export LLM_MODEL="gpt-4o-mini"

# Option 2: Google Gemini
export GOOGLE_API_KEY="..."
export LLM_PROVIDER="gemini"
export LLM_MODEL="gemini-1.5-flash"

# Option 3: vLLM
export VLLM_API_BASE="http://localhost:8000/v1"
export LLM_PROVIDER="vllm"
export LLM_MODEL="meta-llama/Llama-3.1-8B-Instruct"

# Option 4: Ollama
export OLLAMA_API_BASE="http://localhost:11434"
export LLM_PROVIDER="ollama"
export LLM_MODEL="llama3.1:8b"
```

### Auto-Detection

If you set the appropriate API key, the client will auto-detect:

```python
from llm_backends import get_llm_client

# Will automatically use whichever provider has credentials set
client = get_llm_client()
```

---

## Running Tutorial Examples

All tutorial examples now support multiple backends:

```bash
# With OpenAI (default if OPENAI_API_KEY is set)
python ubiquitin_thermostability_real.py

# With Gemini
LLM_PROVIDER=gemini python ubiquitin_thermostability_real.py

# With vLLM
LLM_PROVIDER=vllm LLM_MODEL=meta-llama/Llama-3.1-8B-Instruct \
    python ubiquitin_thermostability_real.py

# With Ollama
LLM_PROVIDER=ollama LLM_MODEL=llama3.1:8b \
    python ubiquitin_thermostability_real.py
```

Or configure in the script:

```python
# At the top of any example script
import os
os.environ["LLM_PROVIDER"] = "gemini"
os.environ["LLM_MODEL"] = "gemini-1.5-flash"
```

---

## Troubleshooting

### OpenAI

| Error | Solution |
|-------|----------|
| `AuthenticationError` | Check API key is correct and has credits |
| `RateLimitError` | Reduce request frequency or upgrade plan |
| `Model not found` | Check model name spelling |

### Gemini

| Error | Solution |
|-------|----------|
| `Invalid API key` | Regenerate key at makersuite.google.com |
| `Quota exceeded` | Wait for rate limit reset (1 min) or reduce requests |
| `Safety filter` | Rephrase prompt to avoid trigger words |

### vLLM

| Error | Solution |
|-------|----------|
| `Connection refused` | Start vLLM server first |
| `CUDA out of memory` | Use smaller model or add `--tensor-parallel-size` |
| `Model not found` | Check model path and HF login |

### Ollama

| Error | Solution |
|-------|----------|
| `Connection refused` | Run `ollama serve` |
| `Model not found` | Run `ollama pull <model>` |
| `Out of memory` | Use smaller model (llama3.2:3b) |

---

## Model Comparison for Protein Engineering Tasks

We tested each backend on protein engineering prompts. Results (subjective quality 1-5):

| Model | Hypothesis Quality | Scientific Accuracy | Response Speed |
|-------|-------------------|---------------------|----------------|
| GPT-4o | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | Medium |
| GPT-4o-mini | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | Fast |
| Gemini 1.5 Pro | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | Medium |
| Gemini 1.5 Flash | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | Fast |
| Llama 3.3 70B | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | Slow |
| Llama 3.1 70B | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | Slow |
| Llama 3.1 8B | ⭐⭐⭐ | ⭐⭐⭐ | Fast |

**Recommendation**: For best results, use GPT-4o or Gemini 1.5 Pro. For budget/local use, Llama 3.3 70B or Llama 3.1 70B work well.

---

## Need Help?

1. Check the error message carefully
2. Verify environment variables are set: `env | grep -E "(OPENAI|GOOGLE|VLLM|OLLAMA)"`
3. Test the provider directly: `python llm_backends.py --list`
4. Ask during the workshop Q&A session

---

*LLM Backend Setup Guide v1.0 | StructBioReasoner Workshop*
