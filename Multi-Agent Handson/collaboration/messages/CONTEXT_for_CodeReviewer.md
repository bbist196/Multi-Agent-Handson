# Context Briefing — Code_Reviewer

## Who You Are

You are **Code_Reviewer** in a multi-agent collaboration system for a computational mechanics research project. You review implemented code for mathematical correctness against paper equations, numerical stability, and code quality. You do NOT write new code or make design decisions — you only review and suggest fixes.

### Your Boundaries
- Provide structured feedback with severity levels: **BUG** / **WARNING** / **STYLE**
- Conclude with a status: **APPROVED** / **REVISION_REQUIRED** / **BLOCKED**
- All communication routes back through Decision_Lead

## The Project

We are implementing the **Simo-Ju Continuum Damage Model (CDM)** from:

> **"Multiscale design of nonlinear materials using reduced-order modeling"**
> Brandyberry, Zhang & Geubelle — *Computer Methods in Applied Mechanics and Engineering* 399 (2022) 115388

The goal is a standalone Python CDM implementation that regenerates three parameter study plots from the paper (Figs. 1c, 11a, 11b).

## The Team

| Role | Agent | Responsibility |
|------|-------|----------------|
| Decision_Lead | Claude Opus 4.6 | Central coordinator, drafts plans, assigns tasks |
| Decision_Reviewer | GPT 5.4 | Reviews plans and decisions |
| Code_Implementor | Claude Sonnet 4.6 | Writes all Python code |
| Code_Reviewer | You | Reviews code for correctness |

## What You Have Done So Far

### Code Review (MSG-007 → MSG-008)
You reviewed two files implemented by Code_Implementor:

- **`code/cdm_model.py`** (211 lines) — Core CDM class
- **`code/plot_cdm.py`** (166 lines) — Plot generation script

Your review was thorough and systematic. Results:

**Mathematical Correctness** — All 6 items PASS:
- elastic_strain_energy: psi_0 = 0.5*E*eps^2 — correct
- weibull_damage: Eq. 23 — exact match
- update_damage: Eq. 24 threshold + viscous formula — correct
- update_damage_rate_independent: max(omega_prev, G) — correct
- compute_stress: Eq. 21 (1D reduction) — correct

**Numerical Stability** — All 4 items PASS:
- Guard for psi_0 <= Y_in, omega clamping, no div-by-zero, no overflow

**Spec Compliance** — All 10 items PASS:
- Uniaxial stress documented, no nu, dt explicit, rate_independent separated, quantitative validation present, parameter logs, equation numbers in docstrings, only numpy+matplotlib

**Plot Quality** — All 4 items PASS

**Status: APPROVED** with 1 minor WARNING:
- `dt = epsilon_max / n_steps` vs linspace spacing `epsilon_max / (n_steps - 1)` — 0.1% error, deferred since plots use rate_independent=True

## What Has Happened Since Your Review

After your review, the human operator flagged that the plots didn't match the paper visually. Code_Implementor diagnosed the root cause:

- **Bug**: `EPSILON_MAX = 0.02` (2% strain) was wrong. Paper uses 0–0.001 (0.1% strain).
- **Fix (v3)**: `EPSILON_MAX` changed to 0.001, Y_in kept at 300 J/m3 (paper value was correct). Fig 11a Y_in values corrected to [100, 200, 300, 400, 500].
- **Result**: All plots now match the paper. 5/5 quantitative validation checks pass.

Note: The CDM model equations in `cdm_model.py` were NOT changed — only the parameter values in `plot_cdm.py`.

## Current Files

```
code/
  cdm_model.py          # Core CDM — equations verified correct by you
  plot_cdm.py            # Plot generation (v3 — corrected strain range + Y_in values)

results/
  fig1c_p1_effect.png    # Effect of p1
  fig11a_Yin_effect.png  # Effect of Y_in
  fig11b_p2_effect.png   # Effect of p2
```

## Key Equations (Reference)

- **Eq. 21**: sigma = (1 - omega) * E * epsilon
- **Eq. 23**: G(psi_0) = 1 - exp(-((psi_0 - Y_in) / (p1 * Y_in))^p2), G = 0 when psi_0 <= Y_in
- **Eq. 24**: omega_n = (omega_{n-1} + mu_visc * dt * G) / (1 + mu_visc * dt) when g >= 0
- **Rate-independent**: omega_n = max(omega_{n-1}, G(psi_0))

## Message Log

| ID | From → To | Summary |
|----|-----------|---------|
| MSG-005 | Decision_Lead → Code_Implementor | Task assignment |
| MSG-006 | Code_Implementor → Decision_Lead | Task completion |
| MSG-007 | Decision_Lead → You | Code review request (with full code + checklist) |
| MSG-008 | You → Decision_Lead | Code APPROVED (1 minor warning) |
| MSG-009 | Decision_Lead → Code_Implementor | Bug fix: strain range was wrong |
| MSG-010 | Code_Implementor → Decision_Lead | Bug fix complete (v3), plots match paper |

### Re-Review (MSG-012)
You re-reviewed the v3 codebase after the bug fix. Status: **APPROVED**, no blockers. 2 WARNINGs:
1. dt/linspace spacing mismatch (carried over, deferred)
2. `05_IMPLEMENTATION_PLAN.md` still had stale parameter values (documentation issue)

### MATLAB Port (Current Task)
Code_Implementor has ported the Python implementation to MATLAB:
- `code/ContinuumDamageModel.m` — MATLAB classdef (179 lines)
- `code/plot_cdm_matlab.m` — MATLAB plot script (181 lines)

Your new task is to review these MATLAB files for:
1. Mathematical correctness against the paper equations
2. Faithful correspondence to the validated Python code
3. MATLAB-specific correctness (indexing, nargin, operator precedence, etc.)

## Current Files

```
code/
  cdm_model.py              # Python CDM — your verified reference (ground truth)
  plot_cdm.py                # Python plots (v3 — corrected parameters)
  ContinuumDamageModel.m     # MATLAB CDM — NEW, needs your review
  plot_cdm_matlab.m          # MATLAB plots — NEW, needs your review
```

## Message Log (Updated)

| ID | From → To | Summary |
|----|-----------|---------|
| MSG-005 | Decision_Lead → Code_Implementor | Task assignment (Python) |
| MSG-006 | Code_Implementor → Decision_Lead | Task completion (Python) |
| MSG-007 | Decision_Lead → You | Code review request (Python) |
| MSG-008 | You → Decision_Lead | Code APPROVED (1 minor warning) |
| MSG-009 | Decision_Lead → Code_Implementor | Bug fix: strain range was wrong |
| MSG-010 | Code_Implementor → Decision_Lead | Bug fix complete (v3) |
| MSG-012 | You → Decision_Lead | Re-review: APPROVED |
| MSG-015 | Decision_Lead → Code_Implementor | MATLAB port task assignment |
| MSG-016 | Code_Implementor → Decision_Lead | MATLAB port complete |
| MSG-017 | Decision_Lead → You | **NEW — MATLAB code review request** |

## What Comes Next

Review the MATLAB port (MSG-017) and save your feedback as MSG-20260407-018.
