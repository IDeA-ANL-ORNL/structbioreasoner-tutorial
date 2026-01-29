# StructBioReasoner Tutorial: Presenter's Guide

## How to Lead This Tutorial Effectively

**Total Duration**: 1 hour 15 minutes to 1 hour 30 minutes

---

## Pre-Tutorial Preparation (Day Before)

### Technical Setup

- [ ] Test all code examples on a clean environment
- [ ] Verify API keys are working and have sufficient credits
- [ ] Pre-download any large models (ESM) to avoid delays
- [ ] Prepare backup slides/screenshots in case of network issues
- [ ] Set up a shared document or Slack channel for Q&A

### Attendee Preparation

Send this message to attendees **48 hours before**:

```
Subject: StructBioReasoner Tutorial - Pre-Workshop Setup

Hello!

To make the most of our tutorial time, please complete these steps BEFORE the workshop:

1. Install Python 3.8+ (we recommend 3.10)
2. Install Git
3. Clone the repository:
   git clone https://github.com/IDeA-ANL-ORNL/StructBioReasoner.git
   cd StructBioReasoner && git checkout refactor

4. Create a virtual environment:
   python -m venv sbr_env
   source sbr_env/bin/activate  # Linux/Mac
   
5. Install basic requirements:
   pip install -r requirements_minimal.txt

6. Get an OpenAI API key from https://platform.openai.com/

If you encounter issues, don't worry - we'll have troubleshooting time at the start!

See you there!
```

---

## Tutorial Flow with Presenter Notes

### Opening (0:00 - 0:05) - 5 minutes

**What to say:**
> "Welcome to the StructBioReasoner tutorial! Today we'll learn how to use AI for protein engineering - specifically, how to generate and validate design hypotheses computationally."

**Quick poll (hands or chat):**
- "How many have experience with protein engineering?"
- "How many have used LLMs like ChatGPT for research?"
- "How many have their environment set up already?"

**Set expectations:**
> "By the end of this session, you'll have run two complete design workflows and understand how to extend the system for your own projects."

**Important note about example files:**
> "We have two versions of each example: REAL and MOCK. The REAL versions make actual API calls and take 5-15 minutes. The MOCK versions run instantly but don't use real AI. We'll use the REAL versions today so you can see the actual LLM reasoning in action."

---

### Installation Check-In (0:05 - 0:15) - 10 minutes

**For those already set up:**
> "If you've completed the pre-workshop setup, please help your neighbors who might be having issues."

**For those still setting up:**

Walk through these commands on screen:

```bash
# Quick setup for those starting fresh
git clone https://github.com/IDeA-ANL-ORNL/StructBioReasoner.git
cd StructBioReasoner
git checkout refactor
python -m venv sbr_env
source sbr_env/bin/activate
pip install -r requirements_minimal.txt
```

**🚨 Common Issues to Address Live:**

| Issue | Quick Fix |
|-------|-----------|
| "python not found" | Try `python3` instead |
| "git not found" | Direct them to install Git or use GitHub download |
| "permission denied" | Use `pip install --user` or check venv is activated |
| "branch not found" | Run `git fetch --all` first |

**Presenter tip:** Have a helper circulate the room during this time.

---

### Architecture Overview (0:15 - 0:25) - 10 minutes

**Key slide**: System Architecture diagram

**What to emphasize:**

1. **The "Generate → Validate → Iterate" paradigm**
   > "Traditional co-scientist systems stop at language. We go further by calling actual computational tools."

2. **Elo tournament system**
   > "Just like chess rankings - hypotheses compete, and quality rises to the top."

3. **Tool integration**
   > "PyMOL, BioPython, ESM - these aren't just for show. They provide quantitative validation."

**Interactive moment:**
> "Can someone give me an example of when you'd want quantitative validation instead of just LLM reasoning?"

Expected answers: binding affinity prediction, stability calculations, structure visualization

---

### Example 1: Ubiquitin (0:25 - 0:45) - 20 minutes

#### Part A: Introduction (3 min)

**What to say:**
> "Ubiquitin is the 'lab rat' of protein engineering - small, well-studied, and great for benchmarking. We'll design mutations to make it more thermostable."

**Show the protein:**
```bash
# If PyMOL available, show structure
pymol -d "fetch 1UBQ; cartoon; color palegreen"
```

Or show a pre-rendered image.

#### Part B: Run the Example (7 min)

**Live coding - type this with attendees:**

```bash
cd ~/structbioreasoner_workshop/StructBioReasoner
source sbr_env/bin/activate

# Run the REAL example (makes actual API calls)
python examples/ubiquitin_thermostability_real.py --hypotheses 5 --rounds 3
```

**⚠️ Important**: Use the `_real.py` version, NOT the `_MOCK.py` version!

**While it runs (this takes 3-5 minutes), explain:**
> "Watch the output - you'll see actual API calls being made. The 'Tokens used' counter shows we're really using GPT-4. Each hypothesis generation and tournament match is a separate LLM call."

**If someone accidentally runs the MOCK version:**
> "Notice how that finished instantly? That's the simulated version. Let's run the real one to see actual AI reasoning."

**🚨 If API errors occur:**
```bash
# Quick fix: check API key
echo $OPENAI_API_KEY

# Or set it directly
export OPENAI_API_KEY="sk-your-key"

# Fallback: run mock version to show workflow
python examples/ubiquitin_thermostability_MOCK.py
```

#### Part C: Interpret Results (5 min)

**Walk through the output table:**

```
Rank  Mutation  ΔΔG       Strategy
1     T11I      -1.3      Hydrophobic packing
2     Q48E      -0.9      Surface electrostatics
```

**Explain each column:**
- **Mutation**: Standard notation (wild-type, position, mutant)
- **ΔΔG**: Negative = stabilizing (this is what we want!)
- **Elo**: Higher = better quality hypothesis
- **Strategy**: Which reasoning approach generated it

**Key teaching moment:**
> "Notice how different strategies contribute - this is the power of multi-agent systems. One agent might miss something another catches."

#### Part D: Hands-On Modification (5 min)

**Challenge the attendees:**
> "Let's modify the goal. Open the example file and change the target from 'thermostability' to 'protease resistance'. What happens?"

```python
# In the example file, change:
goal="thermostability enhancement"
# To:
goal="protease resistance enhancement"
```

---

### Example 2: Nanobody Design (0:45 - 1:05) - 20 minutes

#### Part A: Context Setting (5 min)

**Why this matters:**
> "Nanobodies are a hot topic - they're smaller than antibodies, easier to engineer, and incredibly useful for therapeutics and diagnostics."

**Show the target:**
> "We're targeting the SARS-CoV-2 Spike RBD - the same region that vaccines target. A well-designed nanobody could neutralize the virus."

**Explain CDRs:**
> "CDR stands for Complementarity-Determining Region - these are the loops that actually contact the target. CDR3 is usually the most important for binding."

#### Part B: Run the Example (7 min)

```bash
# Run the REAL version (makes actual API calls)
python examples/nanobody_spike_rbd_real.py --designs 5 --rounds 3 --epitope AS1
```

**⚠️ Important**: Use the `_real.py` version for live demos!

**Talking points while running:**
- "Notice we're using different strategies now - electrostatic complementarity, aromatic stacking"
- "The KD predictions tell us binding affinity - lower is better"
- "Each tournament match is an LLM call comparing two designs"
- "Watch the Elo scores update in real-time"

**If time is short, use mock version:**
```bash
python examples/nanobody_spike_rbd_MOCK.py
```

#### Part C: Interpret Binding Results (5 min)

**Key output to explain:**

```
Best Design: Nb010
- Predicted KD: 3.5 nM (excellent!)
- Binding ΔΔG: -1.58 kcal/mol
- MM/GBSA: -57.64 kcal/mol total
  - van der Waals: -28.93 kcal/mol
  - Electrostatic: -21.32 kcal/mol
```

**What these numbers mean:**
> "A KD of 3.5 nM is really good - that's in the range of therapeutic antibodies. The MM/GBSA breakdown shows us WHY it binds well."

#### Part D: Compare Strategies (3 min)

**Discussion prompt:**
> "Why do you think electrostatic complementarity dominated the top results?"

Expected insight: The Spike RBD has charged patches, so matching charges work well.

---

### Tool Integration Deep Dive (1:05 - 1:15) - 10 minutes

#### Show the Tool Pipeline

**Code walkthrough:**

```python
# Show how tools are called
validated = system.validate_hypotheses(
    hypotheses,
    tools=["foldx_ddg", "pymol_visualization", "mm_gbsa"]
)
```

**Explain each tool:**

| Tool | What it does | Why it matters |
|------|--------------|----------------|
| `foldx_ddg` | Predicts stability change | Quantifies mutation effect |
| `pymol_visualization` | Creates structure images | Visual verification |
| `mm_gbsa` | Calculates binding energy | Validates binding design |
| `esm_embedding` | Protein language model | Evolutionary plausibility |

#### Live Demo: Adding a Custom Tool

```python
# Show the tool interface
from struct_bio_reasoner.tools.base import BaseTool

class MyCustomTool(BaseTool):
    name = "my_tool"
    
    def execute(self, pdb_file, mutations):
        # Your analysis here
        return {"result": "analysis output"}
```

**Teaching point:**
> "The system is extensible. If your lab has a favorite analysis tool, you can wrap it and plug it in."

---

### Comparison with Google Co-scientist (1:15 - 1:20) - 5 minutes

**Show the comparison slide**

**Key differentiators to emphasize:**

| Point | Google Co-scientist | StructBioReasoner |
|-------|---------------------|-------------------|
| **Validation** | Human expert review | Computational tools |
| **Output** | Qualitative hypotheses | Quantitative predictions |
| **Best for** | Drug repurposing | Protein engineering |

**The key insight:**
> "Both use Elo tournaments - that's proven to work. But we add computational validation, which gives you numbers you can act on before going to the lab."

**When to use which:**
> "Use Google Co-scientist for literature synthesis and target discovery. Use StructBioReasoner when you need specific mutations with predicted effects."

---

### Visualization & Results (1:20 - 1:25) - 5 minutes

**Show the generated plots:**

1. **Elo Progression**: "See how quality improves over iterations"
2. **Tool Validation Impact**: "See how rankings change with computational validation"
3. **System Comparison**: "Radar chart showing complementary strengths"

**Run the visualization script:**

```bash
python visualization_scripts.py
```

**Point out:**
- Top hypotheses pull away from the pack
- Tool validation can reorder rankings
- Different systems have different strengths

---

### Q&A and Wrap-Up (1:25 - 1:30) - 5 minutes

**Summary points:**
1. "You've now run two complete protein design workflows"
2. "You understand the generate → tournament → validate pipeline"
3. "You know how this compares to other co-scientist approaches"

**Resources to share:**
- GitHub repository link
- Tutorial materials (share the files)
- Relevant papers

**Common Q&A topics to prepare for:**

**Q: How much does the API cost?**
> "A typical run with 15 hypotheses costs about $0.50-1.00 in API calls."

**Q: Can this replace wet lab experiments?**
> "No - it helps prioritize what to test. Think of it as computational triage."

**Q: How do I cite this?**
> "Cite the GitHub repository for now; paper forthcoming."

**Q: Can I use my own LLM?**
> "Yes, the system is designed to be model-agnostic. You can swap in Claude, local models, etc."

---

## Troubleshooting During Tutorial

### If Everything Breaks

Have these fallback options ready:

1. **MOCK versions** - Run `*_MOCK.py` instead of `*_real.py` (works offline, instant)
2. **Pre-recorded demo video** of the real examples running
3. **Static screenshots** of expected output
4. **Google Colab notebook** as cloud backup

### Quick Fixes Reference

| Problem | Solution |
|---------|----------|
| API rate limit | Wait 60 seconds, or use `--hypotheses 3` for fewer calls |
| API authentication | Check `echo $OPENAI_API_KEY`, re-export if needed |
| Runs too fast (mock) | Switch to `*_real.py` version |
| Takes too long | Use `--hypotheses 5 --rounds 3` for faster demo |
| Memory error | Use `--hypotheses 3` to reduce memory usage |
| Import error | Check virtual environment is activated |
| PyMOL not found | Skip visualization, show pre-rendered images |
| Git issues | Download ZIP from GitHub instead |
| No internet | Use `*_MOCK.py` versions (work completely offline) |

### Real vs Mock Quick Reference

```bash
# REAL versions (use for live demos)
python ubiquitin_thermostability_real.py     # 5-15 min, costs ~$1
python nanobody_spike_rbd_real.py            # 5-15 min, costs ~$1

# MOCK versions (use for offline/testing)
python ubiquitin_thermostability_MOCK.py     # 3 seconds, free
python nanobody_spike_rbd_MOCK.py            # 3 seconds, free
```

---

## Post-Tutorial

### Follow-Up Email Template

```
Subject: StructBioReasoner Tutorial - Materials & Next Steps

Hello everyone!

Thank you for attending the StructBioReasoner tutorial! Here are your follow-up materials:

📁 Tutorial Materials:
- GitHub: https://github.com/IDeA-ANL-ORNL/StructBioReasoner
- Slides: [link]
- Example code: [link]

📚 Further Reading:
- Google Co-scientist paper: arXiv:2502.18864
- ProtAgents paper: [link]

🔧 Getting Help:
- GitHub Issues: [link]
- Email: [contact]

We'd love your feedback! Please fill out this quick survey: [link]

Happy engineering!
```

### Feedback Survey Questions

1. Was the installation process clear? (1-5)
2. Were the examples relevant to your work? (1-5)
3. What would you change about the tutorial?
4. What topics would you like covered in a follow-up?

---

## Timing Flexibility

### If Running Short on Time

- Skip the custom tool demo (saves 3 min)
- Show pre-run results instead of live execution (saves 5 min)
- Condense comparison section to key points only (saves 3 min)

### If Running Ahead of Schedule

- Add hands-on modification challenges
- Deep dive into one example
- Show additional visualization options
- Extended Q&A

---

*Presenter's Guide Version 1.0 | StructBioReasoner Tutorial*
