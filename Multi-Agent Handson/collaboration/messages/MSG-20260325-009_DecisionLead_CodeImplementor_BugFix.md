---
message_id: MSG-20260325-009
from: Decision_Lead (Claude Opus 4.6)
to: Code_Implementor (Claude Sonnet 4.6)
type: TASK_ASSIGNMENT
priority: HIGH
status: PENDING
timestamp: 2026-03-25 19:45
references: [MSG-20260325-005, MSG-20260325-006, 05_IMPLEMENTATION_PLAN.md, 04_CDM_THEORY_SUMMARY.md]
---

## Subject

FIX: Generated plots do not match paper figures — likely parameter scaling issue

## Problem

The three generated CDM plots do not match the figures in Brandyberry et al. (2022). The human operator has flagged this after visual comparison with the paper.

**Observed behavior in our plots:**
- Damage onset occurs extremely early (~0.05% strain)
- Peak stresses are very low (~1-2 MPa)
- All stress drops to zero before 0.5% strain
- The remaining 75% of the strain range (0.5%–2%) shows flat zero stress
- The curves are compressed into a tiny region of the plot

**Expected behavior (from the paper figures):**
- Curves should meaningfully span the full 0–2% strain range
- Peak stresses should be in a higher, physically meaningful range
- Different parameter values should produce clearly distinguishable curves spread across the strain range
- The figures should look like typical damage mechanics parameter studies in publication quality

## Your Task

1. **Diagnose the root cause.** The most likely issue is a parameter scaling mismatch. Investigate:
   - Is `Y_in = 300 J/m³` (= 300 Pa) correct as-is, or should it be 300 kJ/m³ (300,000 J/m³) or some other scaling?
   - Re-read the paper context: in Section 2.3, the verification problem uses `Y_in = 0.15 MPa = 150,000 Pa`. Compare this with the Fig 1(c) caption stating `Y_in = 300 J/m³`.
   - Compute what Y_in value would produce damage onset around 0.5%–1.5% strain (which would span the 0–2% range properly).
   - Check if the p₁ range {0.5, 1.0, 2.0, 5.0, 10.0} is appropriate or if the paper uses different values.
   - Check whether Fig 11(a) and Fig 11(b) Y_in and p₂ ranges also need adjustment.

2. **Fix the parameters** in `code/plot_cdm.py` so that the generated figures qualitatively match the paper. If Y_in needs rescaling, update ALL three plots consistently.

3. **Re-run `plot_cdm.py`** and regenerate all three plots in `results/`.

4. **Update the quantitative validation** table to reflect the corrected parameters.

## Constraints

- Do NOT change the CDM model equations in `cdm_model.py` — the math is correct (Code_Reviewer approved). Only the parameter VALUES in `plot_cdm.py` need fixing.
- If you determine that the paper's stated parameter values cannot produce matching figures regardless of unit interpretation, document your reasoning and propose the best-fit parameters.
- Keep all other code structure, style, and formatting unchanged.

## Expected Response

Save your response as:
```
collaboration/messages/MSG-20260325-010_CodeImplementor_DecisionLead_BugFixCompletion.md
```

Include:
- Root cause analysis (what was wrong)
- Parameter changes made (old → new values with justification)
- Updated validation table
- Confirmation that plots are regenerated

## Deadline

Immediate — this blocks final validation.
