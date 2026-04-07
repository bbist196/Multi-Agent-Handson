---
message_id: MSG-20260407-015
from: Decision_Lead (Claude Opus 4.6)
to: Code_Implementor (Claude Sonnet 4.6)
type: TASK_ASSIGNMENT
priority: HIGH
status: PENDING
timestamp: 2026-04-07
references: [05_IMPLEMENTATION_PLAN.md, 04_CDM_THEORY_SUMMARY.md, code/cdm_model.py, code/plot_cdm.py, MSG-20260325-010]
---

## Subject

Port CDM implementation from Python to MATLAB — model class + 3 parameter study plots

---

## Your Role

You are **Code_Implementor** in a multi-agent collaboration system. You write production code based on locked task specifications from Decision_Lead. You do NOT make design decisions — follow this spec exactly. If anything is ambiguous, escalate to Decision_Lead rather than guessing.

---

## Context

The CDM implementation in Python (`code/cdm_model.py` and `code/plot_cdm.py`) is complete, reviewed, and validated. The human operator now wants a MATLAB version. This is a direct port — the equations, parameters, and plot specifications are identical to the validated Python v3 code.

**Python path** (for reference only): `C:\Users\bbist\AppData\Local\Programs\Python\Python313\python.exe`

---

## Task Overview

Port the existing Python CDM implementation to MATLAB. Two files, three plots.

**Deliverables**:

| File | Location |
|---|---|
| `ContinuumDamageModel.m` | `code/ContinuumDamageModel.m` |
| `plot_cdm_matlab.m` | `code/plot_cdm_matlab.m` |
| Fig 1(c) plot | `results/fig1c_p1_effect.png` |
| Fig 11(a) plot | `results/fig11a_Yin_effect.png` |
| Fig 11(b) plot | `results/fig11b_p2_effect.png` |

---

## Task 1: `code/ContinuumDamageModel.m` — MATLAB Class

Port `code/cdm_model.py` to a MATLAB classdef file. The class must mirror the Python class exactly.

### Loading Assumption (CRITICAL)

Uniaxial stress with free lateral contraction (NOT uniaxial strain). Document in class header comments.

- Stress: `sigma = (1 - omega) * E * epsilon` (Eq. 21)
- Strain energy: `psi_0 = 0.5 * E * epsilon^2`

### Properties

```
E       — Young's modulus (Pa)
Y_in    — Damage initiation threshold (J/m^3)
p1      — Failure rate parameter (dimensionless, > 0)
p2      — Shape parameter (dimensionless, > 0)
mu_visc — Viscous regularisation coefficient (1/s), default 20.0
```

### Constructor

`ContinuumDamageModel(E, Y_in, p1, p2, mu_visc)` — `mu_visc` optional, default 20.0.

### Methods

**`elastic_strain_energy(obj, epsilon)`** — Returns `0.5 * E * epsilon^2`

**`weibull_damage(obj, psi0)`** — Eq. 23:
```
If psi0 <= Y_in: return 0.0
Else: G = 1 - exp(-((psi0 - Y_in) / (p1 * Y_in))^p2)
Return clamp(G, 0, 1)
```

**`update_damage(obj, psi0, omega_prev, dt)`** — Eq. 24 (canonical viscous):
```
G_val = weibull_damage(psi0)
g = G_val - omega_prev
If g >= 0: omega_n = (omega_prev + mu_visc*dt*G_val) / (1 + mu_visc*dt)
Else: omega_n = omega_prev
Return clamp(omega_n, 0, 1)
```
`dt` is explicit — never hard-coded.

**`update_damage_rate_independent(obj, psi0, omega_prev)`**:
```
G_val = weibull_damage(psi0)
omega_n = max(omega_prev, G_val)
Return clamp(omega_n, 0, 1)
```
Add comment: "USE ONLY for static parameter study plots."

**`compute_stress(obj, epsilon, omega)`** — Eq. 21:
```
sigma = (1 - omega) * E * epsilon
```

**`run_uniaxial(obj, epsilon_max, n_steps, rate_independent)`**:
- `rate_independent` optional, default `true`
- `strain_arr = linspace(0, epsilon_max, n_steps)`
- Loop: compute psi0, update omega, compute stress
- If `rate_independent=false`: use `dt = epsilon_max / n_steps`
- Returns: `[strain_arr, stress_arr, damage_arr]` as 1×n_steps row vectors

### Guard Clauses

- `weibull_damage`: return 0.0 when `psi0 <= Y_in`
- All damage outputs: clamp to [0, 1] using `max(0, min(1, val))`

---

## Task 2: `code/plot_cdm_matlab.m` — Plot Generation Script

Port `code/plot_cdm.py` to a MATLAB script. Use `rate_independent = true` for all plots.

### Common Settings

```matlab
EPSILON_MAX = 0.001;   % Paper axis: 0 to 1e-3
N_STEPS     = 1000;
```

- Figures: 800×600 pixels
- Save at 300 DPI using `exportgraphics(fig, path, 'Resolution', 300)`
- Grid on, legends with parameter values
- X-axis: `'Strain'`, Y-axis: `'Stress (MPa)'` (convert Pa to MPa: divide by 1e6)
- Use `lines()` colormap for distinct colors
- Script should be runnable standalone (`clear; clc;` at top)
- Results directory: `../results/` relative to script location

### Plot 1 — Fig 1(c): Effect of p1

```
E = 2.5e9, Y_in = 300.0, p2 = 1.0
p1_values = [0.5, 1.0, 2.0, 5.0, 10.0]
Title: 'Effect of p_1 on CDM Stress Response (Fig. 1c)'
Legend: 'p_1 = {value}'
Save: results/fig1c_p1_effect.png
```

### Plot 2 — Fig 11(a): Effect of Y_in

```
E = 2.5e9, p1 = 1.0, p2 = 1.0
Y_in_values = [100.0, 200.0, 300.0, 400.0, 500.0]
Title: 'Effect of Y_{in} on CDM Stress Response (Fig. 11a)'
Legend: 'Y_{in} = {value} J/m^3'
Save: results/fig11a_Yin_effect.png
```

### Plot 3 — Fig 11(b): Effect of p2

```
E = 2.5e9, Y_in = 300.0, p1 = 1.0
p2_values = [0.5, 1.0, 2.0, 3.0, 5.0]
Title: 'Effect of p_2 on CDM Stress Response (Fig. 11b)'
Legend: 'p_2 = {value}'
Save: results/fig11b_p2_effect.png
```

### Quantitative Validation (REQUIRED)

Same as the Python version. For the Y_in study (Plot 2), print a validation table:

```
=== Quantitative Validation: Y_in Study ===
Y_in             | eps_in (analytical)  | eps_onset (simulated)  | Match?
----------------------------------------------------------------------------
100.0        J/m3  | 0.000283             | ...                    | YES/NO
...
```

Where:
- `eps_in (analytical) = sqrt(2 * Y_in / E)`
- `eps_onset (simulated)` = first strain where `damage > 0`
- Match tolerance: `2 * EPSILON_MAX / N_STEPS`

Also print parameter log tables for all 3 plots (same format as Python output).

### Script Structure

```matlab
clear; clc;
% Settings
% Plot 1
% Plot 2 + validation
% Plot 3
fprintf('\nAll plots saved to results/\n');
```

---

## Reference: Verified Python Source

The exact Python source files to port are:
- `code/cdm_model.py` — 211 lines, class with 6 methods
- `code/plot_cdm.py` — 167 lines, 3 plot functions + validation

Read these files directly to ensure your MATLAB port matches exactly.

---

## Constraints

1. Do NOT modify the Python files — they are the validated reference
2. Do NOT create any files beyond `ContinuumDamageModel.m` and `plot_cdm_matlab.m`
3. MATLAB class file must be named `ContinuumDamageModel.m` (matches class name)
4. Equations must match the Python implementation exactly — this is a port, not a reimplementation
5. Reference equation numbers from the paper in comments
6. Use only base MATLAB — no toolboxes required (except `exportgraphics` which is in base MATLAB R2020a+)

---

## Expected Response

When done, save your response as:
```
collaboration/messages/MSG-20260407-016_CodeImplementor_DecisionLead_MatlabTaskCompletion.md
```

Include:
- Files created with brief descriptions
- Confirmation that plots were generated (or instructions to run)
- Validation output
- Any notes or issues encountered

## Deadline

This is the primary deliverable. Complete before any other work.
