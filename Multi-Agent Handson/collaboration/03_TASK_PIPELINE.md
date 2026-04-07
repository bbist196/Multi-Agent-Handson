# Task Pipeline & Workflow

## Workflow Stages

```
[Phase 0: Setup]
    |
    v
[Phase 1: Planning] --> Decision_Lead drafts plan
    |                     |
    v                     v
[Phase 1b: Review]  --> Decision_Reviewer reviews
    |                     |
    |   <-- Revision loop (if needed)
    v
[Phase 2: Plan Lock] --> Decision_Lead locks plan
    |
    v
[Phase 3: Implementation] --> Code_Implementor builds
    |
    v
[Phase 4: Code Review] --> Code_Reviewer reviews
    |                        |
    |   <-- Fix loop (if needed)
    v
[Phase 5: Validation] --> Decision_Lead validates plots against paper
    |
    v
[Phase 6: Report] --> Generate final report
```

---

## Task Breakdown (CDM Implementation)

### Task 1: CDM Core Module
**Assignee**: Code_Implementor
**Depends on**: Locked Plan
**Description**: Implement the Simo-Ju Continuum Damage Model
**Deliverables**:
- `code/cdm_model.py` — Core CDM functions
  - Elastic strain energy: ψ₀ = ½ ε : D₀ : ε
  - Weibull damage function G(ψ₀) (Eq. 23)
  - Damage update with viscous regularization (Eq. 24)
  - Stress computation: σ = (1-ω) D₀ : ε (Eq. 21)
  - Uniaxial stress-strain driver for 1D loading

### Task 2: CDM Parameter Study Plots
**Assignee**: Code_Implementor
**Depends on**: Task 1
**Description**: Regenerate CDM parameter study plots from the paper
**Deliverables**:
- `code/plot_cdm.py` — Plot generation script
- `results/fig1c_p1_effect.png` — Effect of p₁ on stress-strain (Fig. 1c)
- `results/fig11a_Yin_effect.png` — Effect of Y_in (Fig. 11a)
- `results/fig11b_p2_effect.png` — Effect of p₂ (Fig. 11b)

### Task 3: CDM Sensitivity Computation (Stretch Goal)
**Assignee**: Code_Implementor
**Depends on**: Task 1
**Description**: Implement analytic sensitivities of CDM w.r.t. parameters
**Deliverables**:
- `code/cdm_sensitivity.py` — Sensitivity functions
  - ∂G/∂ψ₀, ∂G/∂Y_in, ∂G/∂p₁, ∂G/∂p₂ (Eq. 27)
  - Finite difference verification
- `results/fig3_sensitivity_verification.png` — Comparison of analytic vs FD sensitivities

### Task 4: Final Report
**Assignee**: Decision_Lead
**Depends on**: Tasks 1-3 validated
**Description**: Compile results into a summary report
**Deliverables**:
- `results/CDM_Implementation_Report.md`

---

## Acceptance Criteria

| Criterion | Validated By |
|---|---|
| CDM stress-strain curves qualitatively match paper figures | Decision_Lead + Human |
| Correct damage evolution (ω goes from 0 to ~1) | Code_Reviewer |
| Parameter effects match paper descriptions | Code_Reviewer |
| Analytic sensitivities match finite difference | Code_Reviewer |
| Code is clean, documented, and references equations | Code_Reviewer |
| All target plots generated in `results/` | Decision_Lead |
