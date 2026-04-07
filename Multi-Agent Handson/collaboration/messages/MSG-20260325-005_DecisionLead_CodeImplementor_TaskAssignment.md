---
message_id: MSG-20260325-005
from: Decision_Lead (Claude Opus 4.6)
to: Code_Implementor (Claude Sonnet 4.6)
type: TASK_ASSIGNMENT
priority: HIGH
status: PENDING
timestamp: 2026-03-25 18:30
references: [05_IMPLEMENTATION_PLAN.md, 04_CDM_THEORY_SUMMARY.md, MSG-20260325-003, MSG-20260325-004]
---

## Subject

Implement CDM model and generate three parameter study plots

---

## Your Role

You are **Code_Implementor** in a multi-agent collaboration system. You write production Python code based on locked task specifications. You do NOT make design decisions — follow this spec exactly. If anything is ambiguous, escalate to Decision_Lead rather than guessing.

---

## Task Overview

Implement the Simo-Ju Continuum Damage Model (CDM) from Brandyberry et al. (2022) and generate three parameter study plots. This plan has been reviewed and locked by Decision_Reviewer.

**Deliverables** (2 files, 3 plots):

| File | Location |
|---|---|
| `cdm_model.py` | `code/cdm_model.py` |
| `plot_cdm.py` | `code/plot_cdm.py` |
| Fig 1(c) plot | `results/fig1c_p1_effect.png` |
| Fig 11(a) plot | `results/fig11a_Yin_effect.png` |
| Fig 11(b) plot | `results/fig11b_p2_effect.png` |

**Python**: `C:\Users\bbist\AppData\Local\Programs\Python\Python313\python.exe`
**Dependencies**: NumPy, Matplotlib (install via pip if missing)

---

## Task 1: `code/cdm_model.py` — Core CDM Module

Implement the following class. All equation references are to Brandyberry et al. (2022).

### Loading Assumption (CRITICAL)

This implementation assumes **uniaxial stress with free lateral contraction**. This is NOT uniaxial strain. Document this in the module docstring and the class docstring.

- Stress: `σ = (1 - ω) · E · ε`
- Strain energy: `ψ₀ = ½ · E · ε²`

### Class: `ContinuumDamageModel`

```python
class ContinuumDamageModel:
    """Simo-Ju Continuum Damage Model (CDM) with Weibull damage function.

    Reference: Brandyberry, Zhang & Geubelle (2022), CMAE 399, 115388.

    ASSUMPTION: Uniaxial stress with free lateral contraction.
    sigma = (1 - omega) * E * epsilon
    psi_0 = 0.5 * E * epsilon**2
    Poisson's ratio does not enter this 1D reduction.
    """
```

**Constructor** `__init__(self, E, Y_in, p1, p2, mu_visc=20.0)`:
- `E`: Young's modulus (Pa). Example: 2.5e9
- `Y_in`: Damage initiation threshold (J/m³). Example: 300.0
- `p1`: Failure rate parameter (dimensionless, > 0)
- `p2`: Shape parameter (dimensionless, > 0)
- `mu_visc`: Viscous regularization (s⁻¹). Default: 20.0
- Store all as instance attributes.

**Method** `elastic_strain_energy(self, epsilon)` — Eq. implicit:
```
ψ₀ = 0.5 * E * epsilon²
```
Returns scalar float.

**Method** `weibull_damage(self, psi0)` — Eq. 23:
```
If psi0 <= Y_in:
    return 0.0
Else:
    G = 1 - exp( -((psi0 - Y_in) / (p1 * Y_in)) ** p2 )
    return clamp(G, 0.0, 1.0)
```
Returns scalar float in [0, 1].

**Method** `update_damage(self, psi0, omega_prev, dt)` — Eq. 24 (canonical):
```
G_val = self.weibull_damage(psi0)
g = G_val - omega_prev

If g >= 0:
    omega_n = (omega_prev + mu_visc * dt * G_val) / (1 + mu_visc * dt)
Else:
    omega_n = omega_prev

return clamp(omega_n, 0.0, 1.0)
```
`dt` is an explicit parameter — never hard-code it.

**Method** `update_damage_rate_independent(self, psi0, omega_prev)`:
```
G_val = self.weibull_damage(psi0)
omega_n = max(omega_prev, G_val)
return clamp(omega_n, 0.0, 1.0)
```
This is the rate-independent envelope. Use ONLY for static parameter study plots. Add a docstring saying so.

**Method** `compute_stress(self, epsilon, omega)` — Eq. 21:
```
sigma = (1 - omega) * E * epsilon
```
Returns stress in Pa.

**Method** `run_uniaxial(self, epsilon_max, n_steps, rate_independent=True)`:
- Create strain array: `epsilon = linspace(0, epsilon_max, n_steps)`
- Initialize: `omega = 0.0`
- For each strain step:
  - `psi0 = self.elastic_strain_energy(eps)`
  - If `rate_independent`: `omega = self.update_damage_rate_independent(psi0, omega)`
  - Else: `omega = self.update_damage(psi0, omega, dt=epsilon_max/n_steps)` (use strain step as pseudo-time step)
  - `stress = self.compute_stress(eps, omega)`
  - Store strain, stress, omega arrays
- Returns: tuple of numpy arrays `(strain_array, stress_array, damage_array)`

### Guard Clauses

- `weibull_damage`: return 0.0 when `psi0 <= Y_in`
- All damage outputs: clamp to `[0.0, 1.0]`
- Do NOT let negative values propagate into `exp()` or `log()`

---

## Task 2: `code/plot_cdm.py` — Plot Generation

This script imports `ContinuumDamageModel` from `cdm_model.py` and generates three publication-quality plots. Use `rate_independent=True` for all plots.

### Common Settings

- Strain range: 0 to 0.02 (2%)
- Number of steps: 1000
- X-axis label: `Strain`
- Y-axis label: `Stress (MPa)` — NOTE: convert Pa to MPa for display (divide by 1e6)
- Legend with parameter values
- Grid on
- Figure size: (8, 6)
- DPI: 300 for saved PNG files
- Use distinct line styles or colors for each curve

### Plot 1 — Fig 1(c): Effect of p₁

```
E = 2.5e9       # 2.5 GPa in Pa
Y_in = 300.0    # J/m³
p2 = 1.0
p1_values = [0.5, 1.0, 2.0, 5.0, 10.0]
```

- Title: `"Effect of p₁ on CDM Stress Response (Fig. 1c)"`
- Legend entries: `"p₁ = {value}"`
- Save to: `results/fig1c_p1_effect.png`

### Plot 2 — Fig 11(a): Effect of Y_in

```
E = 2.5e9
p1 = 1.0
p2 = 1.0
Y_in_values = [100.0, 200.0, 300.0, 500.0, 800.0]
```

- Title: `"Effect of Y_in on CDM Stress Response (Fig. 11a)"`
- Legend entries: `"Y_in = {value} J/m³"`
- Save to: `results/fig11a_Yin_effect.png`

### Plot 3 — Fig 11(b): Effect of p₂

```
E = 2.5e9
Y_in = 300.0
p1 = 1.0
p2_values = [0.5, 1.0, 2.0, 3.0, 5.0]
```

- Title: `"Effect of p₂ on CDM Stress Response (Fig. 11b)"`
- Legend entries: `"p₂ = {value}"`
- Save to: `results/fig11b_p2_effect.png`

### Quantitative Validation (REQUIRED)

After generating each plot, print a validation table to stdout. For **Plot 2** (Y_in study), this is especially important:

```
=== Quantitative Validation: Y_in Study ===
Y_in (J/m³) | ε_in (analytical) | ε_onset (simulated) | Match?
---------------------------------------------------------------
100.0       | 0.000283          | ...                 | ...
200.0       | 0.000400          | ...                 | ...
300.0       | 0.000490          | ...                 | ...
500.0       | 0.000632          | ...                 | ...
800.0       | 0.000800          | ...                 | ...
```

Where:
- `ε_in (analytical) = sqrt(2 * Y_in / E)`
- `ε_onset (simulated)` = first strain where `omega > 0` in the simulation

For all three plots, also print the parameter table used:

```
=== Parameter Log: Fig 1(c) ===
Curve | E (GPa) | Y_in (J/m³) | p₁   | p₂   |
-------------------------------------------------
  1   | 2.5     | 300         | 0.5  | 1.0  |
  2   | 2.5     | 300         | 1.0  | 1.0  |
  ...
```

### Script Structure

The script should be runnable standalone:

```python
if __name__ == "__main__":
    # Generate all three plots
    # Print all validation tables
    # Print "All plots saved to results/" at the end
```

---

## Constraints

1. Do NOT create any files beyond `code/cdm_model.py` and `code/plot_cdm.py`
2. Do NOT create `utils.py`, `cdm_sensitivity.py`, or any other module
3. Do NOT add Poisson's ratio (`nu`) to the model — it is unused in this 1D scope
4. Do NOT modify files outside `code/` and `results/`
5. Reference equation numbers from the paper in all docstrings
6. Use `numpy` and `matplotlib` only — no other dependencies

---

## Expected Response

When done, save your response as:
```
collaboration/messages/MSG-20260325-006_CodeImplementor_DecisionLead_TaskCompletion.md
```

Using this format:
```markdown
---
message_id: MSG-20260325-006
from: Code_Implementor
to: Decision_Lead
type: TASK_COMPLETION
priority: HIGH
status: COMPLETED
timestamp: {your timestamp}
references: [MSG-20260325-005]
---

## Subject
CDM implementation and plots complete

## Files Created
- code/cdm_model.py — {brief description}
- code/plot_cdm.py — {brief description}

## Plots Generated
- results/fig1c_p1_effect.png
- results/fig11a_Yin_effect.png
- results/fig11b_p2_effect.png

## Validation Output
{paste the printed validation tables here}

## Notes / Issues
{any deviations, concerns, or escalations}
```

## Deadline

This is the primary deliverable. Complete before any other work.
