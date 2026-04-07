# CDM Theory Summary — Extracted from Brandyberry et al. (2022)

This document contains the mathematical formulations needed for implementation, extracted from the reference paper.

---

## 1. Continuum Damage Model (Simo & Ju, 1987)

### 1.1 Damaged Stress (Eq. 21)

```
σ = (1 - ω) D₀ : ε
```

- `D₀` = linear elastic stiffness tensor (isotropic)
- `ε` = infinitesimal strain tensor
- `ω ∈ [0, 1]` = scalar isotropic damage variable (0 = undamaged, 1 = fully damaged)
- Inelastic strain: `μ = ω · ε`

### 1.2 Elastic Strain Energy

```
ψ₀ = ½ ε : D₀ : ε
```

For uniaxial loading with strain `ε_xx`:
- `ψ₀ = ½ E ε_xx²` (simplified 1D)
- In 3D with Poisson effects, use full D₀ tensor

### 1.3 Damage Threshold Function (Eq. 22)

```
g(ψ₀, ω) = G(ψ₀) - ω
```

Damage grows when `g > 0` (i.e., when `G(ψ₀) > ω`).

### 1.4 Weibull Damage Function G (Eq. 23)

```
G(ψ₀) = 1 - exp[ -((ψ₀ - Y_in) / (p₁ · Y_in))^p₂ ]
```

- `Y_in` = damage initiation threshold (strain energy density, units: J/m³ or Pa)
- `p₁` = controls how quickly failure occurs after initiation
- `p₂` = controls the general shape of the post-failure stress response
- `G(ψ₀) = 0` when `ψ₀ ≤ Y_in` (no damage below threshold)

### 1.5 Damage Update with Viscous Regularization (Eq. 24)

```
If g(ψ₀, ω_{n-1}) ≥ 0:
    ω_n = (ω_{n-1} + μ_visc · Δt · G(ψ₀)) / (1 + μ_visc · Δt)
Else:
    ω_n = ω_{n-1}
```

- `μ_visc` = viscous regularization parameter (= 20 s⁻¹ in all paper examples)
- `Δt` = time step of quasi-static loading increment
- The viscous term prevents instantaneous jumps in damage and avoids mesh-dependency

**Note**: As `μ_visc · Δt → ∞`, the update approaches `ω_n → G(ψ₀)` (rate-independent limit).

---

## 2. Material Parameters Used in Paper

### 2.1 For Fig. 1(c) — Effect of p₁

| Parameter | Value |
|---|---|
| E (Young's modulus) | 2.5 GPa |
| Y_in | 300 J/m³ |
| p₂ | 1 |
| p₁ | Range of values (multiple curves) |
| Loading | Uniaxial tension to ~2% strain |

### 2.2 For Fig. 11(a) — Effect of Y_in

| Parameter | Value |
|---|---|
| E | 2.5 GPa (assumed same) |
| p₁ | 1 (assumed baseline) |
| p₂ | 1 (assumed baseline) |
| Y_in | Range of values (multiple curves) |

### 2.3 For Fig. 11(b) — Effect of p₂

| Parameter | Value |
|---|---|
| E | 2.5 GPa (assumed same) |
| p₁ | 1 (assumed baseline) |
| Y_in | 300 J/m³ (assumed same) |
| p₂ | Range of values (multiple curves) |

### 2.4 General Parameters

| Parameter | Value | Description |
|---|---|---|
| ν (Poisson's ratio) | 0.4 | Used in verification examples |
| μ_visc | 20 s⁻¹ | Viscous regularization |
| Strain range | 0 to 0.02 (2%) | Uniaxial loading |

---

## 3. Sensitivity Equations (for stretch goal)

### 3.1 Derivatives of G (Eq. 27)

```
∂G/∂ψ₀ = (p₂ / (p₁·Y_in)) · exp[-((ψ₀-Y_in)/(p₁·Y_in))^p₂] · ((ψ₀-Y_in)/(p₁·Y_in))^(p₂-1)

∂G/∂Y_in = (p₂·ψ₀ / (p₁·Y_in²)) · ((ψ₀-Y_in)/(p₁·Y_in))^(p₂-1) · exp[-((ψ₀-Y_in)/(p₁·Y_in))^p₂]

∂G/∂p₁ = (-p₂/p₁) · ((ψ₀-Y_in)/(p₁·Y_in))^p₂ · exp[-((ψ₀-Y_in)/(p₁·Y_in))^p₂]

∂G/∂p₂ = ((ψ₀-Y_in)/(p₁·Y_in))^p₂ · exp[-((ψ₀-Y_in)/(p₁·Y_in))^p₂] · ln((ψ₀-Y_in)/(p₁·Y_in))
```

### 3.2 Inelastic Strain Derivatives (Eq. 29)

```
∂μ/∂ε = ω · I      (I = identity tensor)
∂μ/∂q = ε           (q = ω here)
∂μ/∂(q_{n-1}) = 0
∂μ/∂b = 0
```

---

## 4. Implementation Notes

1. **Uniaxial simplification**: For plot regeneration, a 1D uniaxial driver is sufficient. Apply incremental strain ε_xx from 0 to ε_max, compute ψ₀, update ω, compute σ_xx.

2. **Rate-independent limit**: For static parameter studies (Figs. 1c, 11a, 11b), use large `μ_visc · Δt` product to approach the rate-independent solution: `ω = max(ω_{n-1}, G(ψ₀))`.

3. **Guard against negative arguments**: When `ψ₀ < Y_in`, set `G = 0` (no damage).

4. **Guard against ω > 1**: Clamp damage variable to [0, 1].

5. **Poisson's ratio**: For 1D uniaxial stress, the strain energy is simply `ψ₀ = ½ E ε²`. For 1D uniaxial strain (constrained), the effective modulus changes. The paper examples use 1D stress states for parameter studies.
