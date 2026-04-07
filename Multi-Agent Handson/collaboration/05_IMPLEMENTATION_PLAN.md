# Implementation Plan — CDM Model & Plot Regeneration

**Status**: LOCKED (Revised per Decision_Reviewer feedback MSG-20260325-003; parameters corrected per v3 fix MSG-20260325-010)
**Author**: Decision_Lead (Claude Opus 4.6)
**Date**: 2026-03-25 (updated 2026-03-29)

---

## 1. Objective

Implement the Simo-Ju Continuum Damage Model (CDM) as described in Brandyberry et al. (2022) in Python and regenerate the three CDM parameter study plots: Fig 1(c), Fig 11(a), and Fig 11(b).

---

## 2. Architecture

### 2.1 File Structure

```
code/
├── cdm_model.py          # Core CDM: Eq. 24 canonical update + rate-independent option
├── plot_cdm.py            # Plot generation (Figs 1c, 11a, 11b) with quantitative checks
├── cdm_sensitivity.py     # DEFERRED — Analytic sensitivities (Eq. 27) + FD verification

results/
├── fig1c_p1_effect.png
├── fig11a_Yin_effect.png
├── fig11b_p2_effect.png
```

> **Revision (Issue 4, MSG-003)**: `utils.py` removed — no shared tensor utilities needed for 1D scope. `cdm_sensitivity.py` deferred per reviewer recommendation (Issue 5).

### 2.2 Dependencies

- Python 3.13 (available at: `C:\Users\bbist\AppData\Local\Programs\Python\Python313\python.exe`)
- NumPy (for array operations)
- Matplotlib (for plotting)
- No external FEM libraries needed — we are implementing the standalone CDM material point model

---

## 3. Implementation Details

### 3.1 Module: `cdm_model.py`

**Class: `ContinuumDamageModel`**

```python
class ContinuumDamageModel:
    def __init__(self, E, Y_in, p1, p2, mu_visc=20.0):
        """Initialize CDM with material parameters.

        Assumes UNIAXIAL STRESS with free lateral contraction.
        Poisson's ratio (nu) is not needed for this 1D reduction.
        """

    def elastic_strain_energy(self, epsilon):
        """Compute ψ₀ = ½ E ε² for uniaxial stress (1D reduction)."""

    def weibull_damage(self, psi0):
        """Compute G(ψ₀) per Eq. 23. Returns 0 if ψ₀ < Y_in."""

    def update_damage(self, psi0, omega_prev, dt):
        """Canonical viscous damage update per Eq. 24.
        dt is an explicit driver parameter, not hard-coded."""

    def update_damage_rate_independent(self, psi0, omega_prev):
        """Rate-independent envelope: ω = max(ω_prev, G(ψ₀)).
        Use ONLY for static parameter study plots."""

    def compute_stress(self, epsilon, omega):
        """Compute σ = (1 - ω) E ε for uniaxial stress (Eq. 21)."""

    def run_uniaxial(self, epsilon_max, n_steps, rate_independent=True):
        """Drive monotonic uniaxial loading from 0 to epsilon_max.

        rate_independent=True: uses max(ω_prev, G(ψ₀)) for static plots.
        rate_independent=False: uses Eq. 24 canonical update with dt.

        Returns arrays of (strain, stress, damage)."""
```

**Key implementation choices** (revised per MSG-20260325-003):
- **Uniaxial stress assumption (explicit)**: σ = (1-ω)·E·ε, ψ₀ = ½Eε². This assumes free lateral contraction — NOT uniaxial strain. Must be documented in code docstrings. *(Issue 4)*
- **Canonical update preserved**: Eq. 24 remains the primary constitutive update. `dt` is an explicit parameter, never hard-coded. *(Issue 1)*
- **Rate-independent option separated**: A distinct `update_damage_rate_independent()` method provides the `ω = max(ω_prev, G(ψ₀))` shortcut, clearly labeled for plot-study use only. *(Issue 1)*
- **No `nu` parameter**: Poisson's ratio removed from constructor — unused in 1D uniaxial stress scope. *(Issue 3)*
- **Guards**: G = 0 when ψ₀ ≤ Y_in; clamp ω to [0, 1]

### 3.2 Module: `plot_cdm.py`

**Plot 1 — Fig 1(c): Effect of p₁**
- Fixed: E = 2.5 GPa, Y_in = 300 J/m³, p₂ = 1
- Vary: p₁ ∈ {0.5, 1.0, 2.0, 5.0, 10.0} (approximate from paper figure)
- X-axis: Strain (0 to 0.001), Y-axis: Stress (MPa)
- Multiple curves, labeled by p₁ value

**Plot 2 — Fig 11(a): Effect of Y_in**
- Fixed: E = 2.5 GPa, p₁ = 1, p₂ = 1
- Vary: Y_in ∈ {100, 200, 300, 400, 500} J/m³ (read from paper Fig 11a legend)
- Same axis format

**Plot 3 — Fig 11(b): Effect of p₂**
- Fixed: E = 2.5 GPa, Y_in = 300 J/m³, p₁ = 1
- Vary: p₂ ∈ {0.5, 1.0, 2.0, 3.0, 5.0} (approximate)
- Same axis format

> **Correction (v3, MSG-010)**: Strain range changed from 0–0.02 to 0–0.001 (paper axis: 0 to 1×10⁻³). Fig 11(a) Y_in set corrected from {100,200,300,500,800} to {100,200,300,400,500} per paper legend.

**Plot style**: Publication-quality, matching paper aesthetics (line styles, legend, axis labels with units).

### 3.3 Module: `cdm_sensitivity.py` — DEFERRED

> Per Decision_Reviewer (Issue 5, MSG-003): Sensitivities deferred unless core plot-regeneration finishes early. Not required to de-risk the primary deliverable.

---

## 4. Validation Strategy (revised per Issue 2, MSG-003)

1. **Qualitative match**: Generated plots must qualitatively match paper figures
2. **Boundary checks**:
   - ω = 0 below damage threshold
   - ω → 1 at large strains
   - Stress starts linear, then softens
3. **Parameter monotonicity**:
   - Higher Y_in → later damage initiation
   - Higher p₁ → slower damage growth
   - Higher p₂ → sharper transition
4. **Quantitative checks** (NEW — per Decision_Reviewer):
   - For each Y_in value, compute the analytical initiation strain: `ε_in = sqrt(2 · Y_in / E)` and verify that damage onset in the simulation matches this strain
   - Record exact parameter sets used for each plot curve in a printed table / log
   - Example: Y_in=300 J/m³, E=2.5 GPa → ε_in = sqrt(600/2.5e9) ≈ 0.000490 (0.049% strain)

---

## 5. Risk Assessment

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Missing exact parameter values from paper | HIGH | MEDIUM | Use reasonable ranges; iterate if needed |
| NumPy/Matplotlib not installed | MEDIUM | HIGH | Install via pip before implementation |
| 1D simplification misses 3D effects | LOW | LOW | Paper parameter studies use 1D loading |
| Viscous regularization affects static results | MEDIUM | MEDIUM | Separate rate-independent method for plots; canonical Eq. 24 preserved |

---

## 6. Acceptance Criteria

- [ ] All three CDM plots generated and saved to `results/`
- [ ] Curves show correct qualitative behavior matching paper descriptions
- [ ] Quantitative check: ε_in = sqrt(2·Y_in/E) matches damage onset in each curve
- [ ] Exact parameter sets logged for each plot curve
- [ ] Uniaxial stress assumption explicitly documented in code docstrings
- [ ] Eq. 24 canonical update preserved; rate-independent option clearly separated
- [ ] Code passes Code_Reviewer review
- [ ] Clean, documented code referencing paper equations
