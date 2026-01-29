#!/usr/bin/env python3
"""
Visualization Scripts for StructBioReasoner Tutorial
=====================================================

This module provides visualization functions for:
1. Elo rating progression over tournament iterations
2. Tool validation impact comparison
3. Hypothesis quality distribution
4. Comparison with Google Co-scientist architecture

These visualizations help understand how the system improves
hypothesis quality over time and how tool integration enhances
the ranking process.

Run with:
    python visualization_scripts.py
"""

import json
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
from dataclasses import dataclass
from typing import List, Dict, Optional
import os

# Set style
plt.style.use('seaborn-v0_8-whitegrid')


# =============================================================================
# Data Structures
# =============================================================================

@dataclass
class TournamentData:
    """Tournament progression data."""
    iterations: List[int]
    hypothesis_elos: Dict[str, List[int]]  # hypothesis_id -> elo history
    best_elo_history: List[int]
    avg_top10_history: List[int]


# =============================================================================
# Sample Data Generation
# =============================================================================

def generate_sample_elo_progression(n_hypotheses: int = 15, iterations: int = 10) -> TournamentData:
    """Generate sample Elo progression data for visualization."""
    
    np.random.seed(42)
    
    iterations_list = list(range(iterations + 1))
    hypothesis_elos = {}
    
    # Generate different trajectories for hypotheses
    for i in range(n_hypotheses):
        start_elo = 1500
        
        # Some hypotheses improve, some decline
        if i < 5:  # Top performers
            trend = np.random.uniform(8, 15)
            noise = np.random.normal(0, 5, iterations + 1)
        elif i < 10:  # Middle performers
            trend = np.random.uniform(-2, 5)
            noise = np.random.normal(0, 8, iterations + 1)
        else:  # Lower performers
            trend = np.random.uniform(-10, -3)
            noise = np.random.normal(0, 6, iterations + 1)
        
        elos = [start_elo]
        for j in range(iterations):
            new_elo = elos[-1] + trend + noise[j+1]
            elos.append(int(max(1200, min(2000, new_elo))))
        
        hypothesis_elos[f"H{i:03d}"] = elos
    
    # Calculate best and average top 10
    best_history = []
    avg_top10_history = []
    
    for t in range(iterations + 1):
        elos_at_t = [hypothesis_elos[h][t] for h in hypothesis_elos]
        elos_at_t.sort(reverse=True)
        best_history.append(elos_at_t[0])
        avg_top10_history.append(int(np.mean(elos_at_t[:10])))
    
    return TournamentData(
        iterations=iterations_list,
        hypothesis_elos=hypothesis_elos,
        best_elo_history=best_history,
        avg_top10_history=avg_top10_history
    )


def generate_tool_validation_impact():
    """Generate data comparing Elo-only vs tool-validated rankings."""
    
    np.random.seed(123)
    
    # Hypothesis IDs
    hypotheses = [f"H{i:03d}" for i in range(10)]
    
    # Elo-only rankings (1-10)
    elo_ranks = list(range(1, 11))
    
    # Tool-validated rankings (shuffled due to structural insights)
    tool_ranks = [1, 3, 2, 5, 4, 8, 6, 7, 10, 9]
    
    # Elo scores
    elo_scores = [1720, 1685, 1650, 1620, 1590, 1560, 1540, 1520, 1500, 1480]
    
    # Tool validation scores (MM/GBSA binding energy)
    tool_scores = [-78.5, -65.2, -72.1, -58.3, -62.7, -45.1, -55.8, -52.3, -38.2, -42.5]
    
    return {
        "hypotheses": hypotheses,
        "elo_ranks": elo_ranks,
        "tool_ranks": tool_ranks,
        "elo_scores": elo_scores,
        "tool_scores": tool_scores
    }


# =============================================================================
# Visualization Functions
# =============================================================================

def plot_elo_progression(
    data: TournamentData,
    output_file: str = "elo_progression.png",
    show_top_n: int = 5,
    title: str = "Hypothesis Quality Improvement Over Tournament Iterations"
):
    """
    Plot Elo rating progression over tournament iterations.
    
    This visualization shows:
    - Individual hypothesis trajectories
    - Best hypothesis Elo over time
    - Average of top-10 hypotheses
    """
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Color palette
    colors = plt.cm.viridis(np.linspace(0.2, 0.8, show_top_n))
    
    # Left plot: Individual trajectories
    ax1 = axes[0]
    
    # Sort hypotheses by final Elo
    sorted_hypotheses = sorted(
        data.hypothesis_elos.keys(),
        key=lambda h: data.hypothesis_elos[h][-1],
        reverse=True
    )
    
    # Plot top N hypotheses
    for i, h_id in enumerate(sorted_hypotheses[:show_top_n]):
        elos = data.hypothesis_elos[h_id]
        ax1.plot(data.iterations, elos, 
                label=f"{h_id} (Final: {elos[-1]})",
                color=colors[i], linewidth=2, marker='o', markersize=4)
    
    # Plot remaining as gray
    for h_id in sorted_hypotheses[show_top_n:]:
        elos = data.hypothesis_elos[h_id]
        ax1.plot(data.iterations, elos, color='lightgray', 
                linewidth=1, alpha=0.5)
    
    ax1.axhline(y=1500, color='red', linestyle='--', alpha=0.3, label='Baseline (1500)')
    ax1.set_xlabel('Tournament Iteration', fontsize=12)
    ax1.set_ylabel('Elo Rating', fontsize=12)
    ax1.set_title('Individual Hypothesis Trajectories', fontsize=14)
    ax1.legend(loc='upper left', fontsize=9)
    ax1.set_xlim(-0.5, len(data.iterations) - 0.5)
    ax1.set_ylim(1300, 1900)
    
    # Right plot: Best and average Elo
    ax2 = axes[1]
    
    ax2.fill_between(data.iterations, 1500, data.avg_top10_history, 
                     alpha=0.3, color='blue', label='Improvement Zone')
    ax2.plot(data.iterations, data.best_elo_history, 
            color='green', linewidth=3, marker='s', markersize=6,
            label='Best Hypothesis')
    ax2.plot(data.iterations, data.avg_top10_history,
            color='blue', linewidth=2, marker='o', markersize=4,
            label='Top-10 Average')
    ax2.axhline(y=1500, color='red', linestyle='--', alpha=0.5, label='Baseline')
    
    ax2.set_xlabel('Tournament Iteration', fontsize=12)
    ax2.set_ylabel('Elo Rating', fontsize=12)
    ax2.set_title('Overall Quality Improvement', fontsize=14)
    ax2.legend(loc='lower right', fontsize=10)
    ax2.set_xlim(-0.5, len(data.iterations) - 0.5)
    
    # Add annotation for improvement
    improvement = data.best_elo_history[-1] - data.best_elo_history[0]
    ax2.annotate(f'+{improvement} Elo\nimprovement',
                xy=(len(data.iterations)-1, data.best_elo_history[-1]),
                xytext=(len(data.iterations)-3, data.best_elo_history[-1] + 80),
                fontsize=10, color='green',
                arrowprops=dict(arrowstyle='->', color='green'))
    
    plt.suptitle(title, fontsize=16, y=1.02)
    plt.tight_layout()
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"Saved: {output_file}")
    plt.close()


def plot_tool_validation_impact(
    data: Dict,
    output_file: str = "tool_validation_impact.png"
):
    """
    Plot comparison of Elo-only vs tool-validated rankings.
    
    Shows how computational tools can reorder hypotheses
    based on structural validation.
    """
    
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    
    # Left: Rank comparison (bump chart style)
    ax1 = axes[0]
    
    for i, h in enumerate(data["hypotheses"]):
        elo_rank = data["elo_ranks"][i]
        tool_rank = data["tool_ranks"][i]
        
        # Color based on rank change
        if tool_rank < elo_rank:
            color = 'green'
            alpha = 0.8
        elif tool_rank > elo_rank:
            color = 'red'
            alpha = 0.8
        else:
            color = 'gray'
            alpha = 0.5
        
        ax1.plot([0, 1], [elo_rank, tool_rank], color=color, 
                linewidth=2, alpha=alpha)
        ax1.scatter([0], [elo_rank], color='blue', s=100, zorder=5)
        ax1.scatter([1], [tool_rank], color='purple', s=100, zorder=5)
        ax1.text(-0.15, elo_rank, h, fontsize=9, va='center')
        ax1.text(1.08, tool_rank, h, fontsize=9, va='center')
    
    ax1.set_xlim(-0.3, 1.3)
    ax1.set_ylim(11, 0)
    ax1.set_xticks([0, 1])
    ax1.set_xticklabels(['Elo-only\nRanking', 'Tool-validated\nRanking'], fontsize=11)
    ax1.set_ylabel('Rank (1 = Best)', fontsize=12)
    ax1.set_title('Ranking Changes with Tool Validation', fontsize=14)
    
    # Add legend
    green_patch = mpatches.Patch(color='green', label='Improved')
    red_patch = mpatches.Patch(color='red', label='Declined')
    gray_patch = mpatches.Patch(color='gray', label='Unchanged')
    ax1.legend(handles=[green_patch, red_patch, gray_patch], loc='lower left')
    
    # Middle: Elo scores bar chart
    ax2 = axes[1]
    
    x = np.arange(len(data["hypotheses"]))
    bars = ax2.barh(x, data["elo_scores"], color='steelblue', alpha=0.8)
    ax2.axvline(x=1500, color='red', linestyle='--', alpha=0.5, label='Baseline')
    ax2.set_yticks(x)
    ax2.set_yticklabels(data["hypotheses"])
    ax2.set_xlabel('Elo Score', fontsize=12)
    ax2.set_title('Tournament Elo Scores', fontsize=14)
    ax2.invert_yaxis()
    ax2.legend()
    
    # Right: Tool validation scores
    ax3 = axes[2]
    
    colors = ['darkgreen' if s < -60 else 'orange' if s < -50 else 'red' 
              for s in data["tool_scores"]]
    ax3.barh(x, data["tool_scores"], color=colors, alpha=0.8)
    ax3.axvline(x=-50, color='orange', linestyle='--', alpha=0.5, label='Moderate')
    ax3.axvline(x=-60, color='green', linestyle='--', alpha=0.5, label='Strong')
    ax3.set_yticks(x)
    ax3.set_yticklabels(data["hypotheses"])
    ax3.set_xlabel('MM/GBSA Binding Energy (kcal/mol)', fontsize=12)
    ax3.set_title('Tool Validation: Binding Energy', fontsize=14)
    ax3.invert_yaxis()
    ax3.legend()
    
    plt.suptitle('Impact of Computational Tool Validation on Hypothesis Ranking', 
                fontsize=16, y=1.02)
    plt.tight_layout()
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"Saved: {output_file}")
    plt.close()


def plot_system_comparison(output_file: str = "system_comparison.png"):
    """
    Create a comparison visualization between StructBioReasoner and 
    Google Co-scientist architectures.
    """
    
    fig = plt.figure(figsize=(16, 10))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1, 1])
    
    # Top left: Agent comparison
    ax1 = fig.add_subplot(gs[0, 0])
    
    google_agents = ['Generation', 'Reflection', 'Ranking', 'Evolution', 'Proximity', 'Meta-review']
    sbr_agents = ['Structural', 'Evolutionary', 'Energetic', 'Design', 'Validation', 'Visualization']
    
    y = np.arange(len(google_agents))
    width = 0.35
    
    ax1.barh(y - width/2, [1]*6, width, label='Google Co-scientist', color='#4285F4', alpha=0.8)
    ax1.barh(y + width/2, [1]*6, width, label='StructBioReasoner', color='#EA4335', alpha=0.8)
    
    ax1.set_yticks(y)
    ax1.set_yticklabels([f'{g} / {s}' for g, s in zip(google_agents, sbr_agents)], fontsize=10)
    ax1.set_xlabel('Agent Type Comparison')
    ax1.set_title('Multi-Agent Architecture Comparison', fontsize=14)
    ax1.legend(loc='lower right')
    ax1.set_xlim(0, 1.5)
    ax1.set_xticklabels([])
    
    # Top right: Capability comparison
    ax2 = fig.add_subplot(gs[0, 1])
    
    capabilities = ['Literature\nSynthesis', 'Hypothesis\nGeneration', 'Tournament\nRanking', 
                   'Structural\nAnalysis', 'Quantitative\nPrediction', 'Tool\nIntegration']
    google_caps = [5, 5, 5, 2, 1, 3]  # Scale 1-5
    sbr_caps = [4, 5, 5, 5, 5, 5]
    
    angles = np.linspace(0, 2*np.pi, len(capabilities), endpoint=False).tolist()
    angles += angles[:1]
    google_caps += google_caps[:1]
    sbr_caps += sbr_caps[:1]
    
    ax2 = fig.add_subplot(gs[0, 1], projection='polar')
    ax2.plot(angles, google_caps, 'o-', linewidth=2, label='Google Co-scientist', color='#4285F4')
    ax2.fill(angles, google_caps, alpha=0.25, color='#4285F4')
    ax2.plot(angles, sbr_caps, 'o-', linewidth=2, label='StructBioReasoner', color='#EA4335')
    ax2.fill(angles, sbr_caps, alpha=0.25, color='#EA4335')
    
    ax2.set_xticks(angles[:-1])
    ax2.set_xticklabels(capabilities, fontsize=9)
    ax2.set_ylim(0, 5)
    ax2.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
    ax2.set_title('Capability Comparison', fontsize=14, y=1.1)
    
    # Bottom left: Workflow stages
    ax3 = fig.add_subplot(gs[1, 0])
    
    stages = ['Input', 'Generation', 'Evaluation', 'Refinement', 'Validation', 'Output']
    
    # Draw workflow boxes
    for i, stage in enumerate(stages):
        rect = plt.Rectangle((i * 1.5, 0.6), 1.3, 0.3, 
                             facecolor='#4285F4', alpha=0.6, edgecolor='black')
        ax3.add_patch(rect)
        ax3.text(i * 1.5 + 0.65, 0.75, f'{stage}\n(Co-sci)', ha='center', va='center', fontsize=8)
        
        rect2 = plt.Rectangle((i * 1.5, 0.1), 1.3, 0.3,
                              facecolor='#EA4335', alpha=0.6, edgecolor='black')
        ax3.add_patch(rect2)
        ax3.text(i * 1.5 + 0.65, 0.25, f'{stage}\n(SBR)', ha='center', va='center', fontsize=8)
        
        # Arrows
        if i < len(stages) - 1:
            ax3.annotate('', xy=(i*1.5 + 1.4, 0.75), xytext=(i*1.5 + 1.5, 0.75),
                        arrowprops=dict(arrowstyle='->', color='#4285F4'))
            ax3.annotate('', xy=(i*1.5 + 1.4, 0.25), xytext=(i*1.5 + 1.5, 0.25),
                        arrowprops=dict(arrowstyle='->', color='#EA4335'))
    
    ax3.set_xlim(-0.3, 9.3)
    ax3.set_ylim(-0.1, 1.1)
    ax3.set_aspect('equal')
    ax3.axis('off')
    ax3.set_title('Workflow Stage Comparison', fontsize=14)
    
    # Bottom right: Use case comparison
    ax4 = fig.add_subplot(gs[1, 1])
    
    use_cases = ['Drug\nRepurposing', 'Target\nDiscovery', 'Protein\nEngineering', 
                'Binder\nDesign', 'Enzyme\nOptimization', 'Mechanism\nStudy']
    google_fit = [5, 5, 2, 2, 2, 5]
    sbr_fit = [2, 3, 5, 5, 5, 3]
    
    x = np.arange(len(use_cases))
    width = 0.35
    
    ax4.bar(x - width/2, google_fit, width, label='Google Co-scientist', color='#4285F4', alpha=0.8)
    ax4.bar(x + width/2, sbr_fit, width, label='StructBioReasoner', color='#EA4335', alpha=0.8)
    
    ax4.set_ylabel('Suitability (1-5)')
    ax4.set_xticks(x)
    ax4.set_xticklabels(use_cases, fontsize=9)
    ax4.set_title('Use Case Suitability', fontsize=14)
    ax4.legend()
    ax4.set_ylim(0, 6)
    
    plt.suptitle('StructBioReasoner vs Google Co-scientist: System Comparison', 
                fontsize=18, y=1.02)
    plt.tight_layout()
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"Saved: {output_file}")
    plt.close()


def plot_tutorial_summary(
    ubiquitin_results: Dict,
    nanobody_results: Dict,
    output_file: str = "tutorial_summary.png"
):
    """Create a summary visualization for the tutorial."""
    
    fig = plt.figure(figsize=(14, 10))
    gs = GridSpec(2, 2, figure=fig)
    
    # Top left: Ubiquitin mutations
    ax1 = fig.add_subplot(gs[0, 0])
    
    mutations = [h["mutations"][0] if h["mutations"] else "" 
                 for h in ubiquitin_results.get("hypotheses", [])[:5]]
    ddgs = [h.get("predicted_ddg", 0) for h in ubiquitin_results.get("hypotheses", [])[:5]]
    elos = [h.get("elo_score", 1500) for h in ubiquitin_results.get("hypotheses", [])[:5]]
    
    if mutations and ddgs:
        colors = ['green' if d < 0 else 'red' for d in ddgs]
        bars = ax1.bar(range(len(mutations)), ddgs, color=colors, alpha=0.8)
        ax1.set_xticks(range(len(mutations)))
        ax1.set_xticklabels(mutations, rotation=45, ha='right')
        ax1.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
        ax1.set_ylabel('ΔΔG (kcal/mol)')
        ax1.set_title('Ubiquitin: Top 5 Stabilizing Mutations', fontsize=14)
    else:
        ax1.text(0.5, 0.5, 'No data available', ha='center', va='center')
        ax1.set_title('Ubiquitin Results', fontsize=14)
    
    # Top right: Nanobody KD predictions
    ax2 = fig.add_subplot(gs[0, 1])
    
    nb_ids = [d.get("id", "") for d in nanobody_results.get("designs", [])[:5]]
    kds = [d.get("predicted_kd_nm", 100) for d in nanobody_results.get("designs", [])[:5]]
    
    if nb_ids and kds:
        colors = ['darkgreen' if k < 10 else 'orange' if k < 30 else 'red' for k in kds]
        ax2.barh(range(len(nb_ids)), kds, color=colors, alpha=0.8)
        ax2.set_yticks(range(len(nb_ids)))
        ax2.set_yticklabels(nb_ids)
        ax2.axvline(x=10, color='green', linestyle='--', alpha=0.5, label='Target: 10 nM')
        ax2.set_xlabel('Predicted KD (nM)')
        ax2.set_title('Nanobody: Predicted Binding Affinities', fontsize=14)
        ax2.legend()
        ax2.invert_yaxis()
    else:
        ax2.text(0.5, 0.5, 'No data available', ha='center', va='center')
        ax2.set_title('Nanobody Results', fontsize=14)
    
    # Bottom left: Strategy distribution
    ax3 = fig.add_subplot(gs[1, 0])
    
    strategies = {}
    for h in ubiquitin_results.get("hypotheses", []):
        s = h.get("strategy", "unknown")
        strategies[s] = strategies.get(s, 0) + 1
    
    if strategies:
        ax3.pie(strategies.values(), labels=strategies.keys(), autopct='%1.0f%%',
               colors=plt.cm.Pastel1.colors[:len(strategies)])
        ax3.set_title('Ubiquitin: Mutation Strategies', fontsize=14)
    else:
        ax3.text(0.5, 0.5, 'No data', ha='center', va='center')
    
    # Bottom right: Combined Elo comparison
    ax4 = fig.add_subplot(gs[1, 1])
    
    x = ['Ubiquitin\nBaseline', 'Ubiquitin\nTop', 'Nanobody\nBaseline', 'Nanobody\nTop']
    
    ub_top = max([h.get("elo_score", 1500) for h in ubiquitin_results.get("hypotheses", [{}])], default=1500)
    nb_top = max([d.get("elo_score", 1500) for d in nanobody_results.get("designs", [{}])], default=1500)
    
    values = [1500, ub_top, 1500, nb_top]
    colors = ['lightblue', 'steelblue', 'lightcoral', 'firebrick']
    
    ax4.bar(x, values, color=colors)
    ax4.axhline(y=1500, color='gray', linestyle='--', alpha=0.5, label='Baseline')
    ax4.set_ylabel('Elo Score')
    ax4.set_title('Best Hypothesis Elo Scores', fontsize=14)
    ax4.legend()
    
    # Add improvement annotations
    if ub_top > 1500:
        ax4.annotate(f'+{ub_top-1500}', xy=(1, ub_top), xytext=(1, ub_top+30),
                    fontsize=10, ha='center', color='green')
    if nb_top > 1500:
        ax4.annotate(f'+{nb_top-1500}', xy=(3, nb_top), xytext=(3, nb_top+30),
                    fontsize=10, ha='center', color='green')
    
    plt.suptitle('StructBioReasoner Tutorial: Results Summary', fontsize=18, y=1.02)
    plt.tight_layout()
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"Saved: {output_file}")
    plt.close()


# =============================================================================
# Main Function
# =============================================================================

def main():
    """Generate all visualization plots for the tutorial."""
    
    print("\n" + "=" * 60)
    print("Generating Tutorial Visualizations")
    print("=" * 60)
    
    # Create output directory
    output_dir = "figures"
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Elo progression plot
    print("\n1. Generating Elo progression plot...")
    elo_data = generate_sample_elo_progression(n_hypotheses=15, iterations=10)
    plot_elo_progression(
        elo_data,
        output_file=os.path.join(output_dir, "elo_progression.png"),
        show_top_n=5,
        title="StructBioReasoner: Hypothesis Quality Improvement Over Tournament Iterations"
    )
    
    # 2. Tool validation impact plot
    print("\n2. Generating tool validation impact plot...")
    tool_data = generate_tool_validation_impact()
    plot_tool_validation_impact(
        tool_data,
        output_file=os.path.join(output_dir, "tool_validation_impact.png")
    )
    
    # 3. System comparison plot
    print("\n3. Generating system comparison plot...")
    plot_system_comparison(
        output_file=os.path.join(output_dir, "system_comparison.png")
    )
    
    # 4. Tutorial summary (if results files exist)
    print("\n4. Generating tutorial summary...")
    
    # Try to load results files
    try:
        with open("ubiquitin_results.json", 'r') as f:
            ubiquitin_results = json.load(f)
    except FileNotFoundError:
        ubiquitin_results = {
            "hypotheses": [
                {"mutations": ["T11I"], "predicted_ddg": -1.3, "elo_score": 1650, "strategy": "hydrophobic_packing"},
                {"mutations": ["Q48E"], "predicted_ddg": -0.9, "elo_score": 1580, "strategy": "surface_electrostatics"},
                {"mutations": ["D36E"], "predicted_ddg": -0.9, "elo_score": 1545, "strategy": "loop_rigidification"},
                {"mutations": ["Q27E"], "predicted_ddg": -0.7, "elo_score": 1520, "strategy": "surface_electrostatics"},
                {"mutations": ["K33Q"], "predicted_ddg": -0.5, "elo_score": 1490, "strategy": "helix_stabilization"}
            ]
        }
    
    try:
        with open("nanobody_results.json", 'r') as f:
            nanobody_results = json.load(f)
    except FileNotFoundError:
        nanobody_results = {
            "designs": [
                {"id": "Nb001", "predicted_kd_nm": 3.2, "elo_score": 1720},
                {"id": "Nb002", "predicted_kd_nm": 5.1, "elo_score": 1685},
                {"id": "Nb003", "predicted_kd_nm": 6.8, "elo_score": 1650},
                {"id": "Nb004", "predicted_kd_nm": 8.4, "elo_score": 1620},
                {"id": "Nb005", "predicted_kd_nm": 12.3, "elo_score": 1590}
            ]
        }
    
    plot_tutorial_summary(
        ubiquitin_results,
        nanobody_results,
        output_file=os.path.join(output_dir, "tutorial_summary.png")
    )
    
    print("\n" + "=" * 60)
    print(f"All visualizations saved to: {output_dir}/")
    print("=" * 60)
    
    # List generated files
    print("\nGenerated files:")
    for f in os.listdir(output_dir):
        if f.endswith('.png'):
            print(f"  • {f}")


if __name__ == "__main__":
    main()
