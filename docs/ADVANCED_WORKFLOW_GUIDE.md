# Advanced Tutorial: End-to-End Protein Engineering Workflow

## Overview

This advanced tutorial demonstrates a complete, realistic protein engineering workflow as a scientist would perform it. Unlike the basic examples that focus on single aspects, this covers the entire pipeline from problem formulation to computational validation.

**Duration**: 45-60 minutes
**Level**: Advanced (assumes familiarity with basic examples)
**Prerequisites**: Completed ubiquitin and nanobody basic tutorials

---

## What This Tutorial Covers

### 1. Scientific Problem Formulation
How to write effective prompts that leverage domain knowledge

### 2. Multi-Agent Analysis Pipeline
Running specialized agents for structural, evolutionary, and energetic analysis

### 3. MCP Server Integration
Setting up a Model Context Protocol server for bioinformatics tools

### 4. Molecular Dynamics Validation
Using OpenMM to validate stability predictions through simulation

### 5. Publication-Quality Visualization
Creating figures that summarize thermostability improvements

---

## Files Included

```
code/
├── end_to_end_protein_engineering.py    # Main workflow script
├── bioinformatics_mcp_server.py         # Standalone MCP server
└── visualization_scripts.py             # Plotting utilities
```

---

## Stage 1: Scientific Problem Formulation

### The Art of Prompting for Biology

Effective prompts for protein engineering include:

1. **Structural Context** - PDB ID, fold description, key residues
2. **Success Criteria** - Specific, measurable goals (e.g., +5°C ΔTm)
3. **Constraints** - Functional residues to avoid
4. **Literature Knowledge** - Known successful approaches
5. **Output Format** - Structured JSON for downstream processing

### Example Comprehensive Prompt

```python
prompt = f"""You are an expert protein engineer tasked with designing 
thermostability-enhancing mutations.

## Target Protein: Human Ubiquitin

### Structural Information
- **PDB ID**: 1UBQ
- **Fold**: β-grasp fold with 5 antiparallel β-strands and 1 α-helix
- **Wild-type Tm**: 85°C

### Residue Classifications
- **Hydrophobic core**: [3, 5, 13, 15, 17, 23, 26, 30, 43, 44, 50, 70]
- **Surface charged**: [6, 11, 16, 27, 29, 33, 48, 52, 54, 63]

### Design Goal
Increase Tm by 5-10°C while maintaining ubiquitination function.

### Constraints (DO NOT MUTATE)
- K6, K11, K27, K29, K33, K48, K63 - Ubiquitination sites
- I44 - Critical hydrophobic patch for recognition
- G75-G76 - Required for conjugation

### Literature Context
- V26I: +1.2°C ΔTm (improved core packing)
- F45W: +2.1°C ΔTm (aromatic network enhancement)

Generate 10 mutation hypotheses with scientific rationale...
"""
```

### Why This Matters

Compare these prompts:

**Weak prompt:**
> "Make ubiquitin more stable"

**Strong prompt:**
> "Design mutations to increase ubiquitin Tm by 5-10°C. Focus on hydrophobic 
> core positions [3,5,13,15] avoiding functional lysines. Consider V→I 
> substitutions for cavity filling. Return mutations with predicted ΔΔG."

The strong prompt yields actionable, scientifically grounded suggestions.

---

## Stage 2: Multi-Agent Analysis Pipeline

### Agent Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Hypothesis Generator                      │
│  (Combines insights from all agents to propose mutations)    │
└─────────────────────────────────────────────────────────────┘
                              ▲
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
┌───────▼───────┐   ┌────────▼────────┐   ┌───────▼───────┐
│   Structural   │   │   Evolutionary   │   │   Energetic    │
│     Agent      │   │      Agent       │   │     Agent      │
├───────────────┤   ├─────────────────┤   ├───────────────┤
│ • Cavities     │   │ • Conservation   │   │ • ΔΔG predict  │
│ • Contacts     │   │ • Thermophiles   │   │ • Salt bridges │
│ • SASA         │   │ • Consensus      │   │ • H-bonds      │
│ • B-factors    │   │ • Coevolution    │   │ • Hydrophobic  │
└───────────────┘   └─────────────────┘   └───────────────┘
```

### Running the Analysis

```python
from end_to_end_protein_engineering import MultiAgentDesigner, ScientificPromptBuilder

# Get comprehensive context
context = ScientificPromptBuilder.get_ubiquitin_context()

# Run multi-agent analysis
designer = MultiAgentDesigner(model="gpt-4o")
results = designer.run_full_analysis(context)

# Results include:
# - Structural analysis (cavities, contacts, flexible regions)
# - Evolutionary analysis (conservation, thermophilic insights)
# - Ranked hypotheses with rationales
```

### Example Output

```json
{
  "structural_analysis": {
    "cavities": [
      {"position": 30, "volume": 45, "suggestion": "I30L to fill cavity"}
    ],
    "flexible_loops": [
      {"region": "51-64", "avg_bfactor": 35.2}
    ]
  },
  "hypotheses": [
    {
      "id": "H001",
      "mutations": ["V5I"],
      "strategy": "hydrophobic_core_packing",
      "structural_rationale": "Position 5 is in β-strand 1, packed against I3 and L15...",
      "predicted_ddG": -1.2,
      "confidence": "high"
    }
  ]
}
```

---

## Stage 3: MCP Server for Bioinformatics Tools

### What is MCP?

The **Model Context Protocol (MCP)** is an open standard for connecting AI models to external tools and data sources. Our bioinformatics MCP server exposes:

| Tool | Description |
|------|-------------|
| `blast_search` | Search sequence databases |
| `structure_contacts` | Analyze residue contacts |
| `calculate_sasa` | Solvent accessible surface area |
| `conservation_score` | Sequence conservation |
| `ddg_prediction` | Predict stability changes |
| `secondary_structure` | SS element analysis |
| `md_setup` | Generate MD input files |

### Setting Up the MCP Server

#### Option 1: Standalone Python Usage

```python
from bioinformatics_mcp_server import BioinformaticsMCP

mcp = BioinformaticsMCP()

# List available tools
tools = mcp.list_tools()

# Call a tool
result = mcp.call_tool("ddg_prediction", {
    "pdb_id": "1UBQ",
    "mutations": ["V5I", "N25D", "S57P"]
})

print(result)
# {
#   "predictions": [
#     {"mutation": "V5I", "ddG_kcal_mol": -1.2, "dTm_celsius": 1.6},
#     ...
#   ]
# }
```

#### Option 2: Claude Desktop Integration

Add to `~/.claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "bioinformatics": {
      "command": "python",
      "args": ["/path/to/bioinformatics_mcp_server.py", "--stdio"]
    }
  }
}
```

Now Claude can call bioinformatics tools directly:

> User: "Predict the stability effect of V5I mutation in ubiquitin"
> 
> Claude: [calls ddg_prediction tool]
> "The V5I mutation in ubiquitin is predicted to be stabilizing with 
> ΔΔG = -1.2 kcal/mol, corresponding to approximately +1.6°C increase in Tm."

#### Option 3: HTTP Server (for remote access)

```bash
# Start server
python bioinformatics_mcp_server.py --http --port 8080

# Call from anywhere
curl -X POST http://localhost:8080/tools/call \
  -H "Content-Type: application/json" \
  -d '{"name": "ddg_prediction", "arguments": {"pdb_id": "1UBQ", "mutations": ["V5I"]}}'
```

### Adding Custom Tools

```python
# In bioinformatics_mcp_server.py

def my_custom_analysis(pdb_id: str, parameter: float) -> Dict:
    """My custom bioinformatics analysis."""
    # Your code here
    return {"result": "..."}

# Register the tool
TOOL_DEFINITIONS.append({
    "name": "my_custom_analysis",
    "description": "Description of what it does",
    "inputSchema": {
        "type": "object",
        "properties": {
            "pdb_id": {"type": "string"},
            "parameter": {"type": "number"}
        },
        "required": ["pdb_id"]
    }
})
```

---

## Stage 4: Molecular Dynamics Validation

### Why MD Simulation?

Static predictions (ΔΔG) don't capture dynamics. MD simulation reveals:

- **Thermal stability** - At what temperature does the protein unfold?
- **Flexibility changes** - Do mutations rigidify flexible loops?
- **Structural integrity** - Does the fold remain intact?

### Running MD with OpenMM

```python
from end_to_end_protein_engineering import MDSimulator

# Initialize simulator
md = MDSimulator(use_gpu=True)

# Run thermal stability simulation
results = md.run_stability_simulation(
    pdb_id="1UBQ",
    mutations=["V5I", "N25D"],
    temperature_range=(300, 400),  # 27°C to 127°C
    duration_ns=10.0,
    output_dir="md_output"
)

# Results include:
# - RMSD vs temperature (unfolding curve)
# - RMSF by residue (flexibility)
# - Estimated Tm for WT and mutant
# - ΔTm (stabilization)
```

### Understanding the Output

```
MD Simulation Results:
  Wild-type Tm: 85°C
  Mutant Tm: 90°C
  ΔTm: +5°C
  Flexibility reduction: 12%
```

### Interpreting RMSD vs Temperature

```
RMSD (nm)
   │
 2.0│                              ××××
    │                          ××××
    │                       ×××  ← Mutant unfolds later
 1.5│                    ×××
    │                 ×××
    │              ×××
 1.0│           ×××
    │        ×××○○○○○
    │     ×××○○○○
 0.5│  ×××○○○○   ← WT unfolds
    │×××○○
    │○○
    └──────────────────────────────
      40   60   80  100  120  Temperature (°C)
      
    ○ = Wild-type
    × = Mutant (stabilized)
```

### MD Without GPU

If no GPU available, use simulated results:

```bash
python end_to_end_protein_engineering.py --mock
# or
python end_to_end_protein_engineering.py --skip-md
```

---

## Stage 5: Results Visualization

### Generated Figures

The workflow produces publication-quality figures:

#### A. Thermal Unfolding Curve
- RMSD vs temperature for WT and mutant
- Tm values marked
- ΔTm highlighted

#### B. Per-Residue Flexibility (RMSF)
- Flexibility by residue position
- Secondary structure annotation
- WT vs mutant comparison

#### C. ΔΔG Predictions
- Bar chart of predicted stability changes
- Sorted by effect size
- Color-coded (green=stabilizing, red=destabilizing)

#### D. Summary Panel
- Key metrics in one view
- Top mutations listed
- Simulation parameters

### Generating Figures

```python
from end_to_end_protein_engineering import ThermostabilityVisualizer

viz = ThermostabilityVisualizer(output_dir="figures")

# Main figure with all panels
viz.plot_thermal_stability(md_results, hypotheses)

# Elo progression through tournament
viz.plot_elo_progression(tournament_history)
```

---

## Running the Complete Workflow

### Quick Start

```bash
# Full workflow with API calls
python end_to_end_protein_engineering.py

# With specific model
python end_to_end_protein_engineering.py --model gpt-4o

# Mock mode (no API calls, instant)
python end_to_end_protein_engineering.py --mock

# Skip MD (if OpenMM not installed)
python end_to_end_protein_engineering.py --skip-md
```

### Expected Output

```
======================================================================
END-TO-END PROTEIN ENGINEERING WORKFLOW
Target: Human Ubiquitin Thermostabilization
======================================================================

✓ API key configured
  Model: gpt-4o-mini

======================================================================
STAGE 1: Scientific Problem Formulation
======================================================================

Target: Human Ubiquitin (1UBQ)
Wild-type Tm: 85.0°C
Goal: Increase Tm by 5-10°C

📝 Demonstrating effective prompt construction...
   Example prompt saved to: e2e_results/example_prompt.txt

======================================================================
STAGE 2: Multi-Agent Hypothesis Generation
======================================================================

🤖 Running agents:
   1. Structural Agent - Analyzing 3D structure
   2. Evolutionary Agent - Analyzing conservation
   3. Hypothesis Generator - Creating mutations

✓ Generated 10 hypotheses
   - H001: ['V5I'] (hydrophobic_core_packing)
   - H002: ['N25D'] (surface_electrostatic_optimization)
   - H003: ['S57P'] (proline_substitution)

======================================================================
STAGE 3: MCP Server for Bioinformatics Tools
======================================================================

🔧 Available MCP Tools:
   - blast_search: Search sequence databases
   - ddg_prediction: Predict stability changes
   - md_setup: Generate MD input files

📊 Executing ΔΔG prediction tool...

   ΔΔG Predictions:
   - V5I: ΔΔG = -1.20 kcal/mol, ΔTm ≈ 1.6°C
   - N25D: ΔΔG = -0.85 kcal/mol, ΔTm ≈ 1.1°C
   - S57P: ΔΔG = -0.92 kcal/mol, ΔTm ≈ 1.2°C

======================================================================
STAGE 4: Molecular Dynamics Validation
======================================================================

🔬 Running thermal stability simulation...
   Temperature range: 300-400 K (27-127°C)
   Mutations: ['V5I', 'N25D', 'S57P']

✓ MD Simulation Complete
   Wild-type Tm: 85.0°C
   Mutant Tm: 90.0°C
   ΔTm: +5.0°C

======================================================================
STAGE 5: Results Visualization
======================================================================

📈 Generating figures...
   - Thermal stability analysis: figures/thermal_stability.png
   - Elo progression: figures/elo_progression.png

======================================================================
WORKFLOW COMPLETE
======================================================================

📁 Output directory: e2e_results
   - example_prompt.txt
   - mcp_server_config.json
   - full_results.json
   - figures/

⏱️  Total runtime: 342.1 seconds
📊 API calls: 5
🔤 Tokens used: 12847

🎯 Key Results:
   - Predicted ΔTm: +5.0°C
   - Top mutation: ['V5I']
   - Best ΔΔG: -1.20 kcal/mol
```

---

## Key Takeaways

1. **Prompts matter** - Well-structured prompts with domain knowledge yield better results

2. **Multi-agent analysis** - Different perspectives (structural, evolutionary, energetic) complement each other

3. **MCP enables tool use** - AI can call bioinformatics tools directly through standardized protocols

4. **Validation is critical** - MD simulation validates static predictions

5. **Visualization communicates** - Clear figures help interpret and share results

---

## Next Steps

After completing this tutorial, you can:

1. **Apply to your protein** - Replace ubiquitin with your target
2. **Add custom tools** - Extend the MCP server with your lab's tools
3. **Scale up MD** - Run longer simulations on HPC clusters
4. **Integrate with experiments** - Use predictions to guide wet lab work

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "OpenMM not found" | `pip install openmm` or use `--skip-md` |
| "API rate limit" | Reduce hypotheses count or wait |
| "CUDA not available" | MD will use CPU (slower but works) |
| "BioPython errors" | `pip install biopython` |
| "No figures generated" | Check matplotlib: `pip install matplotlib` |

---

*Advanced Tutorial v1.0 | StructBioReasoner Workshop*
