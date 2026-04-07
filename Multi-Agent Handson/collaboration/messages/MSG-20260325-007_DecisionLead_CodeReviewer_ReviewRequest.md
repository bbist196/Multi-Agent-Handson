---
message_id: MSG-20260325-007
from: Decision_Lead (Claude Opus 4.6)
to: Code_Reviewer
type: CODE_REVIEW_REQUEST
priority: HIGH
status: PENDING
timestamp: 2026-03-25 19:10
references: [MSG-20260325-005, MSG-20260325-006, 05_IMPLEMENTATION_PLAN.md, 04_CDM_THEORY_SUMMARY.md]
---

## Subject

Review CDM implementation — 2 Python files against paper equations and locked spec

---

## Your Role

You are **Code_Reviewer** in a multi-agent collaboration system. You review implemented code for mathematical correctness against paper equations, numerical stability, and code quality. You do NOT write new code or make design decisions — you only review and suggest fixes.

### Your Boundaries
- Provide structured feedback with severity levels: **BUG** / **WARNING** / **STYLE**
- Conclude with a status: **APPROVED** / **REVISION_REQUIRED** / **BLOCKED**
- All communication routes back through Decision_Lead

---

## What to Review

Two files implemented by Code_Implementor (Claude Sonnet 4.6):

1. **`code/cdm_model.py`** — Core CDM class (211 lines)
2. **`code/plot_cdm.py`** — Plot generation script (166 lines)

Three output plots in `results/`:
- `fig1c_p1_effect.png` — Effect of p₁
- `fig11a_Yin_effect.png` — Effect of Y_in
- `fig11b_p2_effect.png` — Effect of p₂

---

## Reference Equations (from Brandyberry et al. 2022)

Use these as the ground truth to check mathematical correctness.

### Eq. 21 — Damaged Stress
```
σ = (1 - ω) D₀ : ε
```
1D uniaxial stress reduction: `σ = (1 - ω) · E · ε`

### Strain Energy (1D uniaxial stress)
```
ψ₀ = ½ · E · ε²
```

### Eq. 22 — Damage Threshold
```
g(ψ₀, ω) = G(ψ₀) - ω
```
Damage grows when `g ≥ 0`.

### Eq. 23 — Weibull Damage Function
```
G(ψ₀) = 1 - exp[ -((ψ₀ - Y_in) / (p₁ · Y_in))^p₂ ]
G = 0 when ψ₀ ≤ Y_in
```

### Eq. 24 — Viscous Damage Update
```
If g(ψ₀, ω_{n-1}) ≥ 0:
    ω_n = (ω_{n-1} + μ_visc · Δt · G(ψ₀)) / (1 + μ_visc · Δt)
Else:
    ω_n = ω_{n-1}
```

### Rate-Independent Envelope (for static plots)
```
ω_n = max(ω_{n-1}, G(ψ₀))
```

---

## Locked Spec Requirements (check compliance)

These were the acceptance criteria from the locked plan:

- [ ] Uniaxial stress with free lateral contraction — explicitly documented in module docstring AND class docstring
- [ ] `nu` (Poisson's ratio) NOT in the constructor — unused in 1D scope
- [ ] Eq. 24 canonical update preserved as `update_damage(psi0, omega_prev, dt)` with `dt` as explicit parameter
- [ ] Rate-independent option separated as `update_damage_rate_independent(psi0, omega_prev)`
- [ ] Guard: G = 0 when ψ₀ ≤ Y_in
- [ ] Guard: clamp ω to [0, 1]
- [ ] `run_uniaxial` supports both `rate_independent=True` and `False`
- [ ] Plots use `rate_independent=True`
- [ ] Quantitative validation: ε_in = sqrt(2·Y_in/E) checked against simulated onset
- [ ] Parameter sets logged for each plot
- [ ] Equation numbers referenced in docstrings
- [ ] Only numpy and matplotlib used

---

## Code: `cdm_model.py` (full listing)

```python
"""Simo-Ju Continuum Damage Model (CDM) — core module.

Reference: Brandyberry, Zhang & Geubelle (2022), CMAE 399, 115388.

ASSUMPTION: Uniaxial stress with free lateral contraction (NOT uniaxial strain).
    sigma   = (1 - omega) * E * epsilon        (Eq. 21)
    psi_0   = 0.5 * E * epsilon**2             (strain energy density)

Poisson's ratio does not enter this 1D reduction.
"""

import numpy as np


class ContinuumDamageModel:
    """Simo-Ju Continuum Damage Model (CDM) with Weibull damage function.

    Reference: Brandyberry, Zhang & Geubelle (2022), CMAE 399, 115388.

    ASSUMPTION: Uniaxial stress with free lateral contraction.
    sigma = (1 - omega) * E * epsilon
    psi_0 = 0.5 * E * epsilon**2
    Poisson's ratio does not enter this 1D reduction.
    """

    def __init__(self, E, Y_in, p1, p2, mu_visc=20.0):
        """Initialise the CDM model.

        Parameters
        ----------
        E : float
            Young's modulus (Pa). Example: 2.5e9
        Y_in : float
            Damage initiation threshold (J/m³). Example: 300.0
        p1 : float
            Failure rate parameter (dimensionless, > 0).
        p2 : float
            Shape parameter (dimensionless, > 0).
        mu_visc : float, optional
            Viscous regularisation coefficient (s⁻¹). Default: 20.0.
        """
        self.E = E
        self.Y_in = Y_in
        self.p1 = p1
        self.p2 = p2
        self.mu_visc = mu_visc

    # ------------------------------------------------------------------
    # Core constitutive methods
    # ------------------------------------------------------------------

    def elastic_strain_energy(self, epsilon):
        """Return elastic strain energy density (J/m³).

        psi_0 = 0.5 * E * epsilon**2

        Parameters
        ----------
        epsilon : float
            Engineering strain (dimensionless).

        Returns
        -------
        float
            Strain energy density in J/m³.
        """
        return 0.5 * self.E * epsilon ** 2

    def weibull_damage(self, psi0):
        """Return Weibull damage variable G(psi_0) in [0, 1].

        Implements Eq. 23 from Brandyberry et al. (2022):
            G = 1 - exp( -((psi_0 - Y_in) / (p1 * Y_in)) ** p2 )

        Guard: returns 0.0 when psi_0 <= Y_in (no damage initiated).

        Parameters
        ----------
        psi0 : float
            Elastic strain energy density (J/m³).

        Returns
        -------
        float
            Damage variable in [0, 1].
        """
        if psi0 <= self.Y_in:
            return 0.0
        arg = (psi0 - self.Y_in) / (self.p1 * self.Y_in)
        G = 1.0 - np.exp(-(arg ** self.p2))
        return float(np.clip(G, 0.0, 1.0))

    def update_damage(self, psi0, omega_prev, dt):
        """Return updated damage with viscous regularisation (Eq. 24).

        Canonical viscous update:
            if G_val >= omega_prev:
                omega_n = (omega_prev + mu_visc * dt * G_val) / (1 + mu_visc * dt)
            else:
                omega_n = omega_prev

        Parameters
        ----------
        psi0 : float
            Current elastic strain energy density (J/m³).
        omega_prev : float
            Damage variable at previous step (dimensionless, in [0, 1]).
        dt : float
            Time step (s). Must be passed explicitly — never hard-coded.

        Returns
        -------
        float
            Updated damage variable in [0, 1].
        """
        G_val = self.weibull_damage(psi0)
        g = G_val - omega_prev
        if g >= 0.0:
            omega_n = (omega_prev + self.mu_visc * dt * G_val) / (1.0 + self.mu_visc * dt)
        else:
            omega_n = omega_prev
        return float(np.clip(omega_n, 0.0, 1.0))

    def update_damage_rate_independent(self, psi0, omega_prev):
        """Return updated damage using rate-independent envelope.

        omega_n = max(omega_prev, G(psi_0))

        USE ONLY for static parameter study plots — this method ignores
        viscous regularisation and represents the quasi-static, rate-
        independent upper bound of the damage evolution.

        Parameters
        ----------
        psi0 : float
            Current elastic strain energy density (J/m³).
        omega_prev : float
            Damage variable at previous step (dimensionless, in [0, 1]).

        Returns
        -------
        float
            Updated damage variable in [0, 1].
        """
        G_val = self.weibull_damage(psi0)
        omega_n = max(omega_prev, G_val)
        return float(np.clip(omega_n, 0.0, 1.0))

    def compute_stress(self, epsilon, omega):
        """Return effective stress (Pa) under damage (Eq. 21).

        sigma = (1 - omega) * E * epsilon

        Parameters
        ----------
        epsilon : float
            Engineering strain (dimensionless).
        omega : float
            Damage variable in [0, 1].

        Returns
        -------
        float
            Cauchy stress in Pa.
        """
        return (1.0 - omega) * self.E * epsilon

    # ------------------------------------------------------------------
    # Simulation driver
    # ------------------------------------------------------------------

    def run_uniaxial(self, epsilon_max, n_steps, rate_independent=True):
        """Run a uniaxial loading simulation.

        Monotonically increases strain from 0 to epsilon_max over n_steps.

        Parameters
        ----------
        epsilon_max : float
            Maximum engineering strain.
        n_steps : int
            Number of strain increments.
        rate_independent : bool, optional
            If True (default), use ``update_damage_rate_independent``.
            If False, use ``update_damage`` with dt = epsilon_max / n_steps
            as pseudo-time step.

        Returns
        -------
        strain_array : np.ndarray, shape (n_steps,)
        stress_array : np.ndarray, shape (n_steps,)
        damage_array : np.ndarray, shape (n_steps,)
        """
        strain_array = np.linspace(0.0, epsilon_max, n_steps)
        stress_array = np.zeros(n_steps)
        damage_array = np.zeros(n_steps)

        omega = 0.0
        dt = epsilon_max / n_steps

        for i, eps in enumerate(strain_array):
            psi0 = self.elastic_strain_energy(eps)
            if rate_independent:
                omega = self.update_damage_rate_independent(psi0, omega)
            else:
                omega = self.update_damage(psi0, omega, dt=dt)
            stress_array[i] = self.compute_stress(eps, omega)
            damage_array[i] = omega

        return strain_array, stress_array, damage_array
```

---

## Code: `plot_cdm.py` (full listing)

```python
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

sys.path.insert(0, os.path.dirname(__file__))
from cdm_model import ContinuumDamageModel

EPSILON_MAX = 0.02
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


def plot_fig1c():
    E = 2.5e9
    Y_in = 300.0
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


def plot_fig11a():
    E = 2.5e9
    p1 = 1.0
    p2 = 1.0
    Y_in_values = [100.0, 200.0, 300.0, 500.0, 800.0]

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
        ax.plot(strain, stress / 1e6, label=f"Y_in = {Y_in:.0f} J/m³", color=color)
        results[Y_in] = (strain, damage)

    ax.set_xlabel("Strain")
    ax.set_ylabel("Stress (MPa)")
    ax.set_title("Effect of Y_in on CDM Stress Response (Fig. 11a)")
    ax.legend()
    _save(fig, "fig11a_Yin_effect.png")

    print("\n=== Quantitative Validation: Y_in Study ===")
    print(f"{'Y_in (J/m3)':<12} | {'eps_in (analytical)':<20} | {'eps_onset (simulated)':<22} | {'Match?'}")
    print("-" * 70)
    for Y_in in Y_in_values:
        eps_in_analytical = np.sqrt(2.0 * Y_in / E)
        strain_arr, damage_arr = results[Y_in]
        onset_mask = damage_arr > 0.0
        if np.any(onset_mask):
            eps_onset_sim = strain_arr[np.argmax(onset_mask)]
        else:
            eps_onset_sim = float("nan")
        tol = 2.0 * EPSILON_MAX / N_STEPS
        match = "YES" if abs(eps_onset_sim - eps_in_analytical) <= tol else "NO"
        print(f"{Y_in:<12.1f} | {eps_in_analytical:<18.6f} | {eps_onset_sim:<20.6f} | {match}")


def plot_fig11b():
    E = 2.5e9
    Y_in = 300.0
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


if __name__ == "__main__":
    print("Generating CDM parameter study plots...")
    plot_fig1c()
    plot_fig11a()
    plot_fig11b()
    print("\nAll plots saved to results/")
```

---

## Generated Plots

The three plots have been generated. Here is a summary of what they show for your visual assessment:

**Fig 1(c) — p₁ effect**: All curves start linear, then peak and soften. Lower p₁ (0.5) → earlier, sharper failure with lower peak. Higher p₁ (10.0) → later, higher peak with more gradual softening tail. This matches the paper description: "p₁ controls how quickly failure occurs."

**Fig 11(a) — Y_in effect**: Higher Y_in → later damage onset (peak shifts right) and higher peak stress. All curves collapse onto the same initial linear slope (same E). Correct behavior per paper.

**Fig 11(b) — p₂ effect**: p₂=0.5 gives a gradual, extended softening tail. Higher p₂ (3.0, 5.0) gives a sharp, almost brittle drop. This matches: "p₂ controls the general shape of the stress response after failure."

## Validation Output (from Code_Implementor)

```
=== Quantitative Validation: Y_in Study ===
Y_in (J/m3)  | eps_in (analytical)  | eps_onset (simulated)  | Match?
----------------------------------------------------------------------
100.0        | 0.000283             | 0.000300               | YES
200.0        | 0.000400             | 0.000400               | YES
300.0        | 0.000490             | 0.000501               | YES
500.0        | 0.000632             | 0.000641               | YES
800.0        | 0.000800             | 0.000801               | YES
```

All within ±2 strain steps tolerance.

---

## Review Checklist

Please verify each item:

### Mathematical Correctness
- [ ] `elastic_strain_energy`: ψ₀ = 0.5 * E * ε² — correct?
- [ ] `weibull_damage`: G(ψ₀) = 1 - exp(-((ψ₀-Y_in)/(p₁·Y_in))^p₂) — matches Eq. 23?
- [ ] `update_damage`: Eq. 24 threshold check uses `G_val - omega_prev ≥ 0` — correct?
- [ ] `update_damage`: viscous formula `(ω_prev + μ_visc·dt·G) / (1 + μ_visc·dt)` — matches Eq. 24?
- [ ] `update_damage_rate_independent`: ω = max(ω_prev, G(ψ₀)) — correct?
- [ ] `compute_stress`: σ = (1-ω)·E·ε — matches Eq. 21 (1D reduction)?

### Numerical Stability
- [ ] Guard: G = 0 when ψ₀ ≤ Y_in — prevents negative argument in exp?
- [ ] Clamp ω to [0, 1] in all damage update paths?
- [ ] No division by zero risks?
- [ ] No overflow risks in exp() for large arguments?

### Spec Compliance
- [ ] Uniaxial stress assumption documented in module AND class docstrings?
- [ ] No `nu` in constructor?
- [ ] `dt` is explicit parameter in `update_damage`, not hard-coded?
- [ ] Plots use `rate_independent=True`?
- [ ] Quantitative validation present for Y_in study?
- [ ] Parameter logs printed for all 3 plots?
- [ ] Equation numbers referenced in docstrings?
- [ ] Only numpy and matplotlib used?

### Plot Quality
- [ ] Correct axis labels (Strain, Stress in MPa)?
- [ ] Legends with parameter values?
- [ ] Grid enabled?
- [ ] Saved at 300 DPI?

---

## Expected Response

Save your review as:
```
collaboration/messages/MSG-20260325-008_CodeReviewer_DecisionLead_CodeFeedback.md
```

Using this format:

```markdown
---
message_id: MSG-20260325-008
from: Code_Reviewer
to: Decision_Lead
type: CODE_REVIEW_FEEDBACK
priority: HIGH
status: COMPLETED
timestamp: {your timestamp}
references: [MSG-20260325-007]
---

## Review Summary
- **Status**: APPROVED / REVISION_REQUIRED / BLOCKED
- **Issues Found**: {count}

## Checklist Results
{Mark each item PASS or FAIL with brief notes}

## Issues

### Issue 1 (if any)
- **Severity**: BUG / WARNING / STYLE
- **Location**: {file:line or method name}
- **Description**: {what is wrong}
- **Recommendation**: {how to fix}

## Overall Assessment
{Free-form summary}
```

## Deadline

Before final validation and report generation.
