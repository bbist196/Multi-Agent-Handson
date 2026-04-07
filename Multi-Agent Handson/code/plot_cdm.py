"""Generate CDM parameter study plots (Figs. 1c, 11a, 11b).

Reference: Brandyberry, Zhang & Geubelle (2022), CMAE 399, 115388.

Outputs
-------
results/fig1c_p1_effect.png
results/fig11a_Yin_effect.png
results/fig11b_p2_effect.png
"""

import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Ensure the code/ directory is on the path when run from any location
sys.path.insert(0, os.path.dirname(__file__))
from cdm_model import ContinuumDamageModel

# ---------------------------------------------------------------------------
# Shared simulation settings
# ---------------------------------------------------------------------------
EPSILON_MAX = 0.001   # Paper Fig 1c and Fig 11 x-axis: 0 to 1×10⁻³
N_STEPS = 1000
RESULTS_DIR = os.path.join(os.path.dirname(__file__), "..", "results")
os.makedirs(RESULTS_DIR, exist_ok=True)


def _make_fig():
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.grid(True)
    return fig, ax


def _save(fig, filename):
    path = os.path.join(RESULTS_DIR, filename)
    fig.savefig(path, dpi=300)
    plt.close(fig)
    print(f"  Saved: {path}")


# ---------------------------------------------------------------------------
# Plot 1 — Fig. 1(c): Effect of p₁
# ---------------------------------------------------------------------------

def plot_fig1c():
    E = 2.5e9
    Y_in = 300.0   # J/m³ — paper caption: E=2.5 GPa, Yin=300 J/m³, p2=1; onset at ε=4.9×10⁻⁴
    p2 = 1.0
    p1_values = [0.5, 1.0, 2.0, 5.0, 10.0]

    print("\n=== Parameter Log: Fig 1(c) ===")
    print(f"{'Curve':<6} | {'E (GPa)':<8} | {'Y_in (J/m3)':<12} | {'p1':<6} | {'p2':<6}")
    print("-" * 49)
    for idx, p1 in enumerate(p1_values, start=1):
        print(f"  {idx:<4} | {E/1e9:<8.1f} | {Y_in:<12.0f} | {p1:<6.1f} | {p2:<6.1f}")

    fig, ax = _make_fig()
    colors = plt.cm.tab10(np.linspace(0, 0.9, len(p1_values)))

    for p1, color in zip(p1_values, colors):
        model = ContinuumDamageModel(E=E, Y_in=Y_in, p1=p1, p2=p2)
        strain, stress, _ = model.run_uniaxial(EPSILON_MAX, N_STEPS, rate_independent=True)
        ax.plot(strain, stress / 1e6, label=f"p₁ = {p1}", color=color)

    ax.set_xlabel("Strain")
    ax.set_ylabel("Stress (MPa)")
    ax.set_title("Effect of p₁ on CDM Stress Response (Fig. 1c)")
    ax.legend()
    _save(fig, "fig1c_p1_effect.png")


# ---------------------------------------------------------------------------
# Plot 2 — Fig. 11(a): Effect of Y_in
# ---------------------------------------------------------------------------

def plot_fig11a():
    E = 2.5e9
    p1 = 1.0
    p2 = 1.0
    Y_in_values = [100.0, 200.0, 300.0, 400.0, 500.0]  # J/m³ — from paper Fig 11(a)

    print("\n=== Parameter Log: Fig 11(a) ===")
    print(f"{'Curve':<6} | {'E (GPa)':<8} | {'Y_in (J/m3)':<12} | {'p1':<6} | {'p2':<6}")
    print("-" * 49)
    for idx, Y_in in enumerate(Y_in_values, start=1):
        print(f"  {idx:<4} | {E/1e9:<8.1f} | {Y_in:<12.0f} | {p1:<6.1f} | {p2:<6.1f}")

    fig, ax = _make_fig()
    colors = plt.cm.tab10(np.linspace(0, 0.9, len(Y_in_values)))

    results = {}
    for Y_in, color in zip(Y_in_values, colors):
        model = ContinuumDamageModel(E=E, Y_in=Y_in, p1=p1, p2=p2)
        strain, stress, damage = model.run_uniaxial(EPSILON_MAX, N_STEPS, rate_independent=True)
        ax.plot(strain, stress / 1e6, label=f"Y_in = {Y_in:.0f} J/m\u00b3", color=color)
        results[Y_in] = (strain, damage)

    ax.set_xlabel("Strain")
    ax.set_ylabel("Stress (MPa)")
    ax.set_title("Effect of Y_in on CDM Stress Response (Fig. 11a)")
    ax.legend()
    _save(fig, "fig11a_Yin_effect.png")

    # Quantitative validation
    print("\n=== Quantitative Validation: Y_in Study ===")
    print(f"{'Y_in':<16} | {'eps_in (analytical)':<20} | {'eps_onset (simulated)':<22} | {'Match?'}")
    print("-" * 76)
    for Y_in in Y_in_values:
        eps_in_analytical = np.sqrt(2.0 * Y_in / E)
        strain_arr, damage_arr = results[Y_in]
        onset_mask = damage_arr > 0.0
        tol = 2.0 * EPSILON_MAX / N_STEPS  # two strain-step tolerance
        if not np.any(onset_mask):
            eps_onset_str = "N/A (beyond range)"
            match = "N/A"
        else:
            eps_onset_sim = strain_arr[np.argmax(onset_mask)]
            eps_onset_str = f"{eps_onset_sim:.6f}"
            match = "YES" if abs(eps_onset_sim - eps_in_analytical) <= tol else "NO"
        print(f"{Y_in:<12.1f} J/m3  | {eps_in_analytical:<20.6f} | {eps_onset_str:<22} | {match}")


# ---------------------------------------------------------------------------
# Plot 3 — Fig. 11(b): Effect of p₂
# ---------------------------------------------------------------------------

def plot_fig11b():
    E = 2.5e9
    Y_in = 300.0   # J/m³ — same as Fig 1(c); onset at ε=4.9×10⁻⁴
    p1 = 1.0
    p2_values = [0.5, 1.0, 2.0, 3.0, 5.0]

    print("\n=== Parameter Log: Fig 11(b) ===")
    print(f"{'Curve':<6} | {'E (GPa)':<8} | {'Y_in (J/m3)':<12} | {'p1':<6} | {'p2':<6}")
    print("-" * 49)
    for idx, p2 in enumerate(p2_values, start=1):
        print(f"  {idx:<4} | {E/1e9:<8.1f} | {Y_in:<12.0f} | {p1:<6.1f} | {p2:<6.1f}")

    fig, ax = _make_fig()
    colors = plt.cm.tab10(np.linspace(0, 0.9, len(p2_values)))

    for p2, color in zip(p2_values, colors):
        model = ContinuumDamageModel(E=E, Y_in=Y_in, p1=p1, p2=p2)
        strain, stress, _ = model.run_uniaxial(EPSILON_MAX, N_STEPS, rate_independent=True)
        ax.plot(strain, stress / 1e6, label=f"p₂ = {p2}", color=color)

    ax.set_xlabel("Strain")
    ax.set_ylabel("Stress (MPa)")
    ax.set_title("Effect of p₂ on CDM Stress Response (Fig. 11b)")
    ax.legend()
    _save(fig, "fig11b_p2_effect.png")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("Generating CDM parameter study plots...")
    plot_fig1c()
    plot_fig11a()
    plot_fig11b()
    print("\nAll plots saved to results/")
