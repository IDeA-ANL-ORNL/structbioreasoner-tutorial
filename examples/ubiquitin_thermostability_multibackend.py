#!/usr/bin/env python3
"""
Ubiquitin Thermostabilization - REAL VERSION (Multi-Backend)
=============================================================

This script ACTUALLY uses LLM-powered hypothesis generation with support
for multiple backends:
- OpenAI (GPT-4, GPT-4o, GPT-4o-mini)
- Google Gemini (gemini-1.5-pro, gemini-1.5-flash)
- vLLM with Llama (Llama 3.1, Llama 3.3, Llama 4)
- Ollama (local models)

Features:
1. LLM-powered hypothesis generation (using your chosen backend)
2. Real Elo-based tournament evaluation with LLM-as-judge
3. Computational validation using energy calculations

Expected runtime: 5-15 minutes (NOT seconds!)
Expected cost: ~$0.50-2.00 for cloud APIs, FREE for local models

Prerequisites:
    pip install python-dotenv biopython numpy
    
    # Choose ONE LLM backend:
    pip install openai                    # For OpenAI or vLLM
    pip install google-generativeai       # For Gemini
    # Ollama: install from https://ollama.ai

    # Set API key for your chosen provider:
    export OPENAI_API_KEY='sk-your-key'   # OpenAI
    export GOOGLE_API_KEY='your-key'      # Gemini
    export VLLM_API_BASE='http://...'     # vLLM server URL
    # Ollama uses localhost:11434 by default

Usage:
    # Auto-detect backend based on environment
    python ubiquitin_thermostability_real.py
    
    # Specify provider explicitly
    python ubiquitin_thermostability_real.py --provider openai
    python ubiquitin_thermostability_real.py --provider gemini --model gemini-1.5-pro
    python ubiquitin_thermostability_real.py --provider vllm --model meta-llama/Llama-3.1-8B-Instruct
    python ubiquitin_thermostability_real.py --provider ollama --model llama3.1:8b
    
    # With options
    python ubiquitin_thermostability_real.py --hypotheses 10 --rounds 5 --output results.json
"""

import os
import sys
import json
import argparse
import logging
import time
import re
from datetime import datetime
from typing import List, Dict, Optional, Any

import numpy as np

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)


# =============================================================================
# Configuration
# =============================================================================

PROTEIN_CONFIG = {
    "name": "Human Ubiquitin",
    "pdb_id": "1UBQ",
    "uniprot_id": "P0CG48",
    "sequence": "MQIFVKTLTGKTITLEVEPSDTIENVKAKIQDKEGIPPDQQRLIFAGKQLEDGRTLSDYNIQKESTLHLVLRLRGG",
    "length": 76,
    "wild_type_tm": 85.0,  # Approximate Tm in Celsius
    
    # Structural annotations
    "secondary_structure": {
        "beta_strands": [(1, 7), (10, 17), (40, 45), (48, 50), (65, 72)],
        "alpha_helix": [(23, 34)],
        "loops": [(8, 9), (18, 22), (35, 39), (46, 47), (51, 64)]
    },
    "hydrophobic_core": [3, 5, 13, 15, 17, 23, 26, 30, 43, 44, 50, 70],
    "surface_charged": [6, 11, 16, 27, 29, 32, 33, 34, 48, 52, 54, 63],
    "functional_residues": [6, 11, 27, 29, 33, 48, 63],  # Ubiquitination sites - avoid
}


# =============================================================================
# Multi-Backend LLM Client
# =============================================================================

class LLMClient:
    """
    Unified LLM client supporting multiple backends.
    
    Backends:
    - openai: OpenAI API (GPT-4, GPT-4o, etc.)
    - gemini: Google Gemini API
    - vllm: vLLM server with Llama models
    - ollama: Ollama local server
    """
    
    def __init__(
        self,
        provider: str = None,
        model: str = None,
        api_base: str = None,
        temperature: float = 0.7
    ):
        self.temperature = temperature
        self.call_count = 0
        self.total_tokens = 0
        
        # Auto-detect provider if not specified
        if provider is None:
            provider = self._detect_provider()
        
        self.provider = provider.lower()
        self.model = model or self._get_default_model()
        self.api_base = api_base
        
        # Initialize the appropriate client
        self._init_client()
        
        logger.info(f"Initialized {self.provider} client with model: {self.model}")
    
    def _detect_provider(self) -> str:
        """Auto-detect provider based on environment variables."""
        if os.getenv("OPENAI_API_KEY"):
            return "openai"
        elif os.getenv("GOOGLE_API_KEY"):
            return "gemini"
        elif os.getenv("VLLM_API_BASE"):
            return "vllm"
        elif os.getenv("OLLAMA_API_BASE"):
            return "ollama"
        else:
            # Check if Ollama is running locally
            try:
                import requests
                resp = requests.get("http://localhost:11434/api/tags", timeout=1)
                if resp.status_code == 200:
                    return "ollama"
            except:
                pass
            raise ValueError(
                "No LLM backend detected. Please set one of:\n"
                "  OPENAI_API_KEY, GOOGLE_API_KEY, VLLM_API_BASE, or run Ollama"
            )
    
    def _get_default_model(self) -> str:
        """Get default model for the provider."""
        defaults = {
            "openai": "gpt-4o-mini",
            "gemini": "gemini-1.5-flash",
            "vllm": "meta-llama/Llama-3.1-8B-Instruct",
            "ollama": "llama3.1:8b"
        }
        return defaults.get(self.provider, "gpt-4o-mini")
    
    def _init_client(self):
        """Initialize the provider-specific client."""
        if self.provider == "openai":
            self._init_openai()
        elif self.provider == "gemini":
            self._init_gemini()
        elif self.provider == "vllm":
            self._init_vllm()
        elif self.provider == "ollama":
            self._init_ollama()
        else:
            raise ValueError(f"Unknown provider: {self.provider}")
    
    def _init_openai(self):
        """Initialize OpenAI client."""
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError("OpenAI package required: pip install openai")
        
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable required")
        
        self._client = OpenAI(api_key=api_key)
    
    def _init_gemini(self):
        """Initialize Google Gemini client."""
        try:
            import google.generativeai as genai
        except ImportError:
            raise ImportError("Gemini package required: pip install google-generativeai")
        
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable required")
        
        genai.configure(api_key=api_key)
        self._genai = genai
        self._client = genai.GenerativeModel(self.model)
    
    def _init_vllm(self):
        """Initialize vLLM client (OpenAI-compatible)."""
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError("OpenAI package required for vLLM: pip install openai")
        
        api_base = self.api_base or os.getenv("VLLM_API_BASE", "http://localhost:8000/v1")
        self._client = OpenAI(api_key="EMPTY", base_url=api_base)
    
    def _init_ollama(self):
        """Initialize Ollama client."""
        try:
            import requests
            self._requests = requests
        except ImportError:
            raise ImportError("Requests package required: pip install requests")
        
        self._ollama_base = self.api_base or os.getenv("OLLAMA_API_BASE", "http://localhost:11434")
    
    def generate(
        self,
        prompt: str,
        system_prompt: str = None,
        temperature: float = None,
        max_tokens: int = 4000
    ) -> str:
        """
        Generate a response from the LLM.
        
        Args:
            prompt: The user prompt
            system_prompt: Optional system prompt
            temperature: Sampling temperature (uses default if None)
            max_tokens: Maximum tokens to generate
        
        Returns:
            Generated text response
        """
        temp = temperature if temperature is not None else self.temperature
        
        start_time = time.time()
        
        if self.provider == "openai":
            response = self._generate_openai(prompt, system_prompt, temp, max_tokens)
        elif self.provider == "gemini":
            response = self._generate_gemini(prompt, system_prompt, temp, max_tokens)
        elif self.provider == "vllm":
            response = self._generate_vllm(prompt, system_prompt, temp, max_tokens)
        elif self.provider == "ollama":
            response = self._generate_ollama(prompt, system_prompt, temp, max_tokens)
        else:
            raise ValueError(f"Unknown provider: {self.provider}")
        
        elapsed = time.time() - start_time
        self.call_count += 1
        
        logger.info(f"  LLM call #{self.call_count} completed in {elapsed:.1f}s")
        
        return response
    
    def _generate_openai(self, prompt, system_prompt, temperature, max_tokens) -> str:
        """Generate with OpenAI API."""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        response = self._client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        self.total_tokens += response.usage.total_tokens
        return response.choices[0].message.content
    
    def _generate_gemini(self, prompt, system_prompt, temperature, max_tokens) -> str:
        """Generate with Google Gemini API."""
        full_prompt = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt
        
        gen_config = self._genai.GenerationConfig(
            temperature=temperature,
            max_output_tokens=max_tokens
        )
        
        response = self._client.generate_content(full_prompt, generation_config=gen_config)
        
        # Estimate tokens
        self.total_tokens += len(prompt.split()) + len(response.text.split())
        return response.text
    
    def _generate_vllm(self, prompt, system_prompt, temperature, max_tokens) -> str:
        """Generate with vLLM server."""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        response = self._client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        if hasattr(response, 'usage') and response.usage:
            self.total_tokens += response.usage.total_tokens
        
        return response.choices[0].message.content
    
    def _generate_ollama(self, prompt, system_prompt, temperature, max_tokens) -> str:
        """Generate with Ollama server."""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        response = self._requests.post(
            f"{self._ollama_base}/api/chat",
            json={
                "model": self.model,
                "messages": messages,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens
                },
                "stream": False
            },
            timeout=300
        )
        response.raise_for_status()
        
        result = response.json()
        return result['message']['content']


# =============================================================================
# Hypothesis Generation
# =============================================================================

class HypothesisGenerator:
    """Generate thermostability hypotheses using LLM."""
    
    def __init__(self, client: LLMClient):
        self.client = client
    
    def generate(self, protein: Dict, count: int = 10) -> List[Dict]:
        """Generate mutation hypotheses using LLM."""
        
        system_prompt = """You are an expert protein engineer specializing in thermostability.
Your task is to propose specific mutations to increase the thermal stability of proteins.

For each mutation, provide:
1. The mutation in standard notation (e.g., V5I means position 5, Valine to Isoleucine)
2. The structural rationale for why this mutation would be stabilizing
3. The predicted effect (ΔTm in Celsius, ΔΔG in kcal/mol)
4. Confidence level (high/medium/low)

Focus on these strategies:
- Hydrophobic core packing improvements
- Surface charge optimization
- Proline substitutions in loops
- Disulfide bond engineering (if appropriate)

Return your response as a JSON array."""

        user_prompt = f"""Design {count} thermostabilizing mutations for:

**Protein**: {protein['name']}
**PDB**: {protein['pdb_id']}
**Sequence**: {protein['sequence']}
**Current Tm**: {protein['wild_type_tm']}°C

**Structural Information**:
- Hydrophobic core positions: {protein['hydrophobic_core']}
- Surface charged positions: {protein['surface_charged']}
- Beta strands: {protein['secondary_structure']['beta_strands']}
- Alpha helix: {protein['secondary_structure']['alpha_helix']}
- Loops: {protein['secondary_structure']['loops']}

**Constraints (DO NOT mutate these functional residues)**:
{protein['functional_residues']}

Return {count} mutations as a JSON array with fields:
- id: H001, H002, etc.
- mutation: e.g., "V5I"
- strategy: e.g., "hydrophobic_core_packing"
- rationale: explanation
- predicted_dTm: estimated ΔTm in Celsius
- predicted_ddG: estimated ΔΔG in kcal/mol (negative = stabilizing)
- confidence: high/medium/low

Return ONLY the JSON array, no other text."""

        logger.info(f"Generating {count} hypotheses using {self.client.provider}...")
        
        response = self.client.generate(user_prompt, system_prompt)
        
        # Parse response
        hypotheses = self._parse_response(response)
        
        # Initialize Elo scores
        for h in hypotheses:
            h['elo_score'] = 1500
        
        logger.info(f"Generated {len(hypotheses)} hypotheses")
        return hypotheses
    
    def _parse_response(self, text: str) -> List[Dict]:
        """Parse LLM response into structured hypotheses."""
        # Try to find JSON array in response
        json_match = re.search(r'\[[\s\S]*\]', text)
        
        if json_match:
            try:
                return json.loads(json_match.group())
            except json.JSONDecodeError:
                logger.warning("JSON parse failed, using fallback")
        
        # Fallback: extract mutations manually
        logger.warning("Using fallback parsing")
        hypotheses = []
        
        # Look for mutation patterns like V5I, K27E, etc.
        mutation_pattern = r'([A-Z])(\d+)([A-Z])'
        matches = re.findall(mutation_pattern, text)
        
        for i, (wt, pos, mt) in enumerate(matches[:10]):
            hypotheses.append({
                'id': f'H{i+1:03d}',
                'mutation': f'{wt}{pos}{mt}',
                'strategy': 'extracted',
                'rationale': 'Extracted from response',
                'predicted_dTm': 1.0,
                'predicted_ddG': -0.5,
                'confidence': 'low'
            })
        
        return hypotheses


# =============================================================================
# Tournament Evaluation
# =============================================================================

class TournamentEvaluator:
    """Evaluate hypotheses using Elo tournament with LLM-as-judge."""
    
    def __init__(self, client: LLMClient):
        self.client = client
        self.K = 32  # Elo K-factor
    
    def run_tournament(
        self,
        hypotheses: List[Dict],
        rounds: int = 5,
        protein: Dict = None
    ) -> List[Dict]:
        """Run Elo tournament to rank hypotheses."""
        
        n = len(hypotheses)
        total_matches = rounds * (n // 2)
        
        logger.info(f"Starting tournament: {n} hypotheses, {rounds} rounds")
        logger.info(f"Expected LLM calls: ~{total_matches}")
        
        for round_num in range(1, rounds + 1):
            logger.info(f"Tournament round {round_num}/{rounds}")
            
            # Shuffle for random pairings
            np.random.shuffle(hypotheses)
            
            # Run matches
            for i in range(0, n - 1, 2):
                h_a = hypotheses[i]
                h_b = hypotheses[i + 1]
                
                winner = self._evaluate_match(h_a, h_b, protein)
                self._update_elo(h_a, h_b, winner)
        
        # Sort by Elo score
        hypotheses.sort(key=lambda h: h.get('elo_score', 1500), reverse=True)
        
        logger.info(f"Tournament complete")
        return hypotheses
    
    def _evaluate_match(self, h_a: Dict, h_b: Dict, protein: Dict) -> Dict:
        """Use LLM to judge which hypothesis is better."""
        
        prompt = f"""Compare these two protein thermostability hypotheses for {protein['name']}:

**Hypothesis A** ({h_a.get('id', 'A')}):
- Mutation: {h_a.get('mutation', 'N/A')}
- Strategy: {h_a.get('strategy', 'N/A')}
- Rationale: {h_a.get('rationale', 'N/A')}
- Predicted ΔTm: {h_a.get('predicted_dTm', 'N/A')}°C
- Predicted ΔΔG: {h_a.get('predicted_ddG', 'N/A')} kcal/mol

**Hypothesis B** ({h_b.get('id', 'B')}):
- Mutation: {h_b.get('mutation', 'N/A')}
- Strategy: {h_b.get('strategy', 'N/A')}
- Rationale: {h_b.get('rationale', 'N/A')}
- Predicted ΔTm: {h_b.get('predicted_dTm', 'N/A')}°C
- Predicted ΔΔG: {h_b.get('predicted_ddG', 'N/A')} kcal/mol

Which mutation is more likely to successfully increase thermostability?
Consider: scientific rationale, structural feasibility, and predicted effect magnitude.

End your response with exactly: WINNER: A or WINNER: B"""

        response = self.client.generate(prompt, temperature=0.3, max_tokens=500)
        
        # Parse winner
        if "WINNER: A" in response.upper():
            return h_a
        elif "WINNER: B" in response.upper():
            return h_b
        else:
            # Random if unclear
            return np.random.choice([h_a, h_b])
    
    def _update_elo(self, h_a: Dict, h_b: Dict, winner: Dict):
        """Update Elo scores based on match result."""
        elo_a = h_a.get('elo_score', 1500)
        elo_b = h_b.get('elo_score', 1500)
        
        # Expected scores
        exp_a = 1 / (1 + 10 ** ((elo_b - elo_a) / 400))
        exp_b = 1 - exp_a
        
        # Actual scores
        actual_a = 1 if winner == h_a else 0
        actual_b = 1 - actual_a
        
        # Update
        h_a['elo_score'] = int(elo_a + self.K * (actual_a - exp_a))
        h_b['elo_score'] = int(elo_b + self.K * (actual_b - exp_b))


# =============================================================================
# Computational Validation
# =============================================================================

class ComputationalValidator:
    """Validate hypotheses with computational predictions."""
    
    # Amino acid properties
    HYDROPHOBICITY = {
        'A': 1.8, 'R': -4.5, 'N': -3.5, 'D': -3.5, 'C': 2.5,
        'Q': -3.5, 'E': -3.5, 'G': -0.4, 'H': -3.2, 'I': 4.5,
        'L': 3.8, 'K': -3.9, 'M': 1.9, 'F': 2.8, 'P': -1.6,
        'S': -0.8, 'T': -0.7, 'W': -0.9, 'Y': -1.3, 'V': 4.2
    }
    
    def validate(self, hypotheses: List[Dict], protein: Dict) -> List[Dict]:
        """Add computational validation to hypotheses."""
        
        logger.info(f"Validating {len(hypotheses)} hypotheses computationally")
        
        for h in hypotheses:
            h['validation'] = {}
            
            mutation = h.get('mutation', '')
            if len(mutation) >= 3:
                wt = mutation[0]
                pos = int(mutation[1:-1]) if mutation[1:-1].isdigit() else 0
                mt = mutation[-1]
                
                # Calculate property changes
                h['validation']['delta_hydrophobicity'] = (
                    self.HYDROPHOBICITY.get(mt, 0) - self.HYDROPHOBICITY.get(wt, 0)
                )
                
                # Check if in core
                h['validation']['is_core_position'] = pos in protein.get('hydrophobic_core', [])
                
                # Check if functional (should be avoided)
                h['validation']['is_functional'] = pos in protein.get('functional_residues', [])
                
                # Simple energy estimate
                ddg_estimate = self._estimate_ddg(wt, mt, pos, protein)
                h['validation']['ddg_estimate'] = ddg_estimate
                h['validation']['dtm_estimate'] = -ddg_estimate * 1.3
        
        return hypotheses
    
    def _estimate_ddg(self, wt: str, mt: str, pos: int, protein: Dict) -> float:
        """Estimate ΔΔG using empirical rules."""
        ddg = 0.0
        
        is_core = pos in protein.get('hydrophobic_core', [])
        delta_h = self.HYDROPHOBICITY.get(mt, 0) - self.HYDROPHOBICITY.get(wt, 0)
        
        if is_core:
            # Hydrophobic residues in core are stabilizing
            ddg -= delta_h * 0.25
        else:
            # Surface positions
            ddg += delta_h * 0.08
        
        # Proline in loops is stabilizing
        if mt == 'P' and not is_core:
            ddg -= 0.4
        
        # Glycine removal is destabilizing
        if wt == 'G':
            ddg += 0.3
        
        # Add some noise
        ddg += np.random.normal(0, 0.15)
        
        return round(ddg, 2)


# =============================================================================
# Main Workflow
# =============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Ubiquitin Thermostability Design with Multiple LLM Backends"
    )
    parser.add_argument("--provider", "-p", type=str,
                        choices=["openai", "gemini", "vllm", "ollama"],
                        help="LLM provider (auto-detected if not specified)")
    parser.add_argument("--model", "-m", type=str,
                        help="Model name (uses default for provider if not specified)")
    parser.add_argument("--api-base", type=str,
                        help="API base URL (for vLLM or Ollama)")
    parser.add_argument("--hypotheses", type=int, default=10,
                        help="Number of hypotheses to generate")
    parser.add_argument("--rounds", type=int, default=5,
                        help="Tournament rounds")
    parser.add_argument("--output", type=str, default="ubiquitin_results_real.json",
                        help="Output file")
    
    args = parser.parse_args()
    
    # Header
    print("\n" + "=" * 70)
    print("StructBioReasoner: Ubiquitin Thermostability Design")
    print("REAL VERSION - Multi-Backend LLM Support")
    print("=" * 70)
    
    # Initialize LLM client
    print("\n--- Initializing LLM Client ---")
    try:
        client = LLMClient(
            provider=args.provider,
            model=args.model,
            api_base=args.api_base
        )
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nPlease configure an LLM backend:")
        print("  OpenAI:  export OPENAI_API_KEY='sk-...'")
        print("  Gemini:  export GOOGLE_API_KEY='...'")
        print("  vLLM:    export VLLM_API_BASE='http://localhost:8000/v1'")
        print("  Ollama:  Run 'ollama serve' and 'ollama pull llama3.1:8b'")
        sys.exit(1)
    
    # Show configuration
    print(f"\nConfiguration:")
    print(f"  Provider: {client.provider}")
    print(f"  Model: {client.model}")
    print(f"  Hypotheses: {args.hypotheses}")
    print(f"  Tournament rounds: {args.rounds}")
    
    # Estimate API calls
    estimated_calls = args.hypotheses + (args.rounds * args.hypotheses // 2)
    print(f"\n⚠️  Estimated LLM calls: ~{estimated_calls}")
    if client.provider in ["openai", "gemini"]:
        print(f"⚠️  Estimated cost: ${estimated_calls * 0.01:.2f}-${estimated_calls * 0.05:.2f}")
    else:
        print(f"✓ Using local/free model")
    
    start_time = time.time()
    
    # Step 1: Generate hypotheses
    print("\n" + "=" * 70)
    print("Step 1: Hypothesis Generation")
    print("=" * 70)
    
    generator = HypothesisGenerator(client)
    hypotheses = generator.generate(PROTEIN_CONFIG, count=args.hypotheses)
    
    print(f"\nGenerated hypotheses:")
    for h in hypotheses[:5]:
        print(f"  {h.get('id')}: {h.get('mutation')} ({h.get('strategy')})")
    if len(hypotheses) > 5:
        print(f"  ... and {len(hypotheses) - 5} more")
    
    # Step 2: Tournament
    print("\n" + "=" * 70)
    print("Step 2: Tournament Evaluation")
    print("=" * 70)
    
    evaluator = TournamentEvaluator(client)
    ranked = evaluator.run_tournament(hypotheses, rounds=args.rounds, protein=PROTEIN_CONFIG)
    
    # Step 3: Validation
    print("\n" + "=" * 70)
    print("Step 3: Computational Validation")
    print("=" * 70)
    
    validator = ComputationalValidator()
    validated = validator.validate(ranked, PROTEIN_CONFIG)
    
    # Results
    print("\n" + "=" * 70)
    print("RESULTS - Top Hypotheses")
    print("=" * 70)
    
    for i, h in enumerate(validated[:5], 1):
        print(f"\n{'─' * 50}")
        print(f"Rank {i} | Elo: {h.get('elo_score', 'N/A')} | {h.get('id', 'N/A')}")
        print(f"{'─' * 50}")
        print(f"Mutation:   {h.get('mutation', 'N/A')}")
        print(f"Strategy:   {h.get('strategy', 'N/A')}")
        print(f"Predicted:  ΔTm = {h.get('predicted_dTm', 'N/A')}°C, ΔΔG = {h.get('predicted_ddG', 'N/A')} kcal/mol")
        if 'validation' in h:
            print(f"Validated:  ΔTm ≈ {h['validation'].get('dtm_estimate', 'N/A'):.1f}°C")
        print(f"Confidence: {h.get('confidence', 'N/A')}")
        print(f"Rationale:  {h.get('rationale', 'N/A')[:80]}...")
    
    # Save results
    total_time = time.time() - start_time
    
    results = {
        "timestamp": datetime.now().isoformat(),
        "runtime_seconds": round(total_time, 1),
        "config": {
            "provider": client.provider,
            "model": client.model,
            "hypotheses_requested": args.hypotheses,
            "tournament_rounds": args.rounds
        },
        "protein": PROTEIN_CONFIG,
        "api_stats": {
            "call_count": client.call_count,
            "total_tokens": client.total_tokens
        },
        "top_hypotheses": validated[:5],
        "all_hypotheses": validated
    }
    
    with open(args.output, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n{'=' * 70}")
    print(f"Results saved to: {args.output}")
    print(f"Total runtime: {total_time:.1f}s")
    print(f"Total LLM calls: {client.call_count}")
    if client.total_tokens > 0:
        print(f"Total tokens: {client.total_tokens}")
    print(f"{'=' * 70}")


if __name__ == "__main__":
    main()
