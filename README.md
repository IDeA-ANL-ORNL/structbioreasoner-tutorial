# StructBioReasoner Tutorial

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A comprehensive tutorial for **StructBioReasoner**, an AI-powered system for protein engineering that uses multi-agent reasoning and Elo-based hypothesis evaluation.

## 🎯 What You'll Learn

- How to use AI for protein engineering hypothesis generation
- Elo tournament-based evaluation of design candidates
- Integration with computational validation tools
- Setting up MCP servers for bioinformatics workflows
- Molecular dynamics validation of stability predictions

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/your-org/structbioreasoner-tutorial.git
cd structbioreasoner-tutorial
```

### 2. Set Up Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure LLM Backend

Choose ONE of the following:

```bash
# Option A: OpenAI (recommended for beginners)
export OPENAI_API_KEY="sk-your-key-here"

# Option B: Google Gemini (free tier available)
export GOOGLE_API_KEY="your-gemini-key"

# Option C: Local with Ollama (free, no API needed)
# Install Ollama from https://ollama.ai, then:
ollama pull llama3.1:8b
ollama serve
```

### 4. Run Your First Example

```bash
# Check your LLM backend is working
python scripts/llm_backends.py --list

# Run the ubiquitin thermostability example
python examples/ubiquitin_thermostability_multibackend.py --hypotheses 5
```

## 📁 Repository Structure

```
structbioreasoner-tutorial/
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── setup.py                  # Package setup
├── .env.example              # Environment variable template
│
├── examples/                 # Tutorial examples
│   ├── ubiquitin_thermostability_multibackend.py  # Main example (multi-backend)
│   ├── ubiquitin_thermostability_MOCK.py          # Offline demo version
│   ├── nanobody_spike_rbd_real.py                 # Nanobody design example
│   ├── nanobody_spike_rbd_MOCK.py                 # Offline nanobody demo
│   └── end_to_end_protein_engineering.py          # Advanced workflow
│
├── scripts/                  # Utility scripts
│   ├── llm_backends.py       # Multi-backend LLM client
│   ├── bioinformatics_mcp_server.py  # MCP server for bio tools
│   └── visualization_scripts.py       # Plotting utilities
│
├── docs/                     # Documentation
│   ├── INSTALLATION_GUIDE.md
│   ├── LLM_BACKEND_SETUP.md
│   ├── PRESENTERS_GUIDE.md
│   ├── ADVANCED_WORKFLOW_GUIDE.md
│   └── QUICK_REFERENCE.md
│
└── figures/                  # Generated figures (output)
```

## 📚 Tutorial Examples

### Example 1: Ubiquitin Thermostabilization

Design mutations to increase the thermal stability of human ubiquitin.

```bash
# Real version with LLM (requires API key or local model)
python examples/ubiquitin_thermostability_multibackend.py

# Offline demo version (no API needed)
python examples/ubiquitin_thermostability_MOCK.py
```

**What it demonstrates:**
- LLM-powered hypothesis generation
- Elo tournament evaluation
- Computational ΔΔG validation

### Example 2: Nanobody Design

Design nanobodies targeting the SARS-CoV-2 Spike RBD.

```bash
# Real version
python examples/nanobody_spike_rbd_real.py --designs 10 --epitope AS1

# Offline demo
python examples/nanobody_spike_rbd_MOCK.py
```

**What it demonstrates:**
- CDR-focused mutation design
- Binding affinity optimization
- Multi-strategy comparison

### Example 3: End-to-End Workflow (Advanced)

Complete protein engineering workflow with MCP integration and MD validation.

```bash
python examples/end_to_end_protein_engineering.py

# Skip MD if OpenMM not installed
python examples/end_to_end_protein_engineering.py --skip-md

# Mock mode (no API calls)
python examples/end_to_end_protein_engineering.py --mock
```

**What it demonstrates:**
- Scientific prompt construction
- Multi-agent analysis pipeline
- MCP server tool integration
- Molecular dynamics validation
- Publication-quality visualization

## 🔧 LLM Backend Options

| Backend | Setup | Cost | Best For |
|---------|-------|------|----------|
| **OpenAI** | `export OPENAI_API_KEY=...` | ~$0.15/1M tokens | Best quality |
| **Gemini** | `export GOOGLE_API_KEY=...` | Free tier | Budget/free |
| **vLLM** | Run vLLM server | Free (local) | HPC/research |
| **Ollama** | `ollama serve` | Free (local) | Easy local setup |

See [docs/LLM_BACKEND_SETUP.md](docs/LLM_BACKEND_SETUP.md) for detailed instructions.

## 📊 Example Output

Running the ubiquitin example produces ranked hypotheses:

```
RESULTS - Top Hypotheses
======================================================================

Rank 1 | Elo: 1612 | H003
──────────────────────────────────────────────────
Mutation:   V5I
Strategy:   hydrophobic_core_packing
Predicted:  ΔTm = 1.8°C, ΔΔG = -1.2 kcal/mol
Validated:  ΔTm ≈ 1.6°C
Confidence: high
Rationale:  Position 5 in β-strand 1, adding methyl group fills cavity...

Rank 2 | Elo: 1589 | H007
...
```

## 🛠️ MCP Server (Bioinformatics Tools)

The tutorial includes an MCP server exposing bioinformatics tools:

```bash
# Demo the tools
python scripts/bioinformatics_mcp_server.py --demo

# Run as MCP server (for Claude Desktop integration)
python scripts/bioinformatics_mcp_server.py --stdio
```

**Available tools:**
- `blast_search` - Sequence database search
- `structure_contacts` - Analyze residue contacts
- `ddg_prediction` - Predict stability changes
- `conservation_score` - Sequence conservation
- `md_setup` - Generate MD input files

## 📖 Documentation

| Document | Description |
|----------|-------------|
| [Installation Guide](docs/INSTALLATION_GUIDE.md) | Complete setup instructions |
| [LLM Backend Setup](docs/LLM_BACKEND_SETUP.md) | Configure OpenAI/Gemini/vLLM/Ollama |
| [Presenter's Guide](docs/PRESENTERS_GUIDE.md) | For workshop facilitators |
| [Advanced Workflow](docs/ADVANCED_WORKFLOW_GUIDE.md) | End-to-end tutorial docs |
| [Quick Reference](docs/QUICK_REFERENCE.md) | One-page command reference |

## 🎓 Workshop Usage

This repository is designed for workshops and tutorials. Key features:

- **Multiple LLM backends** - Works with or without cloud API keys
- **Mock versions** - Every example has an offline demo version
- **Presenter guide** - Minute-by-minute facilitation instructions
- **Troubleshooting** - Common issues and solutions documented

## 🔬 Related Projects

- [Jnana Framework](https://github.com/your-org/jnana) - The underlying reasoning framework
- [ProtoGnosis](https://github.com/your-org/protognosis) - Protein-specific reasoning tools

## 📄 Citation

If you use StructBioReasoner in your research, please cite:

```bibtex
@article{structbioreasoner2025,
  title={StructBioReasoner: Multi-Agent AI for Protein Engineering},
  author={...},
  journal={...},
  year={2025}
}
```

## 🤝 Contributing

Contributions welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📜 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

- Argonne National Laboratory
- DOE Office of Science
- Workshop participants and beta testers

---

**Questions?** Open an issue or contact the maintainers.
