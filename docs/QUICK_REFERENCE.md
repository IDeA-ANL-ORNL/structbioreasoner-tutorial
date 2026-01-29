# StructBioReasoner Quick Reference Card

## 🚀 Quick Setup (5 minutes)

```bash
# 1. Clone and enter directory
git clone https://github.com/IDeA-ANL-ORNL/StructBioReasoner.git
cd StructBioReasoner && git checkout refactor

# 2. Create environment
python -m venv sbr_env
source sbr_env/bin/activate  # Windows: sbr_env\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Install Jnana (in parent directory)
cd .. && git clone https://github.com/acadev/Jnana.git
cd Jnana && pip install -e . && cd ../StructBioReasoner

# 5. Configure API key
cp .env.example .env
# Edit .env: OPENAI_API_KEY=sk-your-key-here

# 6. Verify
python struct_bio_reasoner.py --mode status
```

---

## 📋 Essential Commands

| Task | Command |
|------|---------|
| Check status | `python struct_bio_reasoner.py --mode status` |
| Run batch mode | `python struct_bio_reasoner.py --mode batch --goal "your goal" --count 10` |
| Interactive mode | `python struct_bio_reasoner.py --mode interactive` |
| Run ubiquitin example | `python examples/ubiquitin_thermostability_design.py` |
| Run nanobody example | `python examples/nanobody_spike_rbd_design.py` |

---

## 🔧 Common Fixes

| Problem | Solution |
|---------|----------|
| `python not found` | Use `python3` instead |
| `ModuleNotFoundError` | Check venv is activated: `source sbr_env/bin/activate` |
| API authentication error | Verify `.env` file has correct key |
| Rate limit error | Wait 60 seconds, retry |
| Memory error | Reduce `--count` to 5 |

---

## 📊 Understanding Output

### Elo Scores
- **Starting**: 1500 (baseline)
- **Good**: 1600+ (above average)
- **Excellent**: 1700+ (top tier)

### ΔΔG Values (Stability)
- **Stabilizing**: < 0 kcal/mol ✓
- **Neutral**: 0 ± 0.5 kcal/mol
- **Destabilizing**: > 1.0 kcal/mol ✗

### KD Values (Binding Affinity)
- **Excellent**: < 10 nM
- **Good**: 10-100 nM
- **Weak**: > 100 nM

---

## 🧬 Mutation Notation

`T11I` = Threonine at position 11 → Isoleucine

| Letter | Amino Acid | Property |
|--------|------------|----------|
| A | Alanine | Hydrophobic |
| R, K | Arg, Lys | Positive charge |
| D, E | Asp, Glu | Negative charge |
| W, Y, F | Trp, Tyr, Phe | Aromatic |
| I, L, V | Ile, Leu, Val | Hydrophobic |

---

## 🔗 Resources

- **Repository**: github.com/IDeA-ANL-ORNL/StructBioReasoner
- **Jnana**: github.com/acadev/Jnana
- **Co-scientist paper**: arXiv:2502.18864

---

## 💡 Tips

1. **Start small**: Use `--count 5` for quick tests
2. **Check outputs**: Look at JSON files for detailed results
3. **Visualize**: Run `visualization_scripts.py` to see plots
4. **Iterate**: Run multiple times with different goals

---

*Keep this card handy during the tutorial!*
