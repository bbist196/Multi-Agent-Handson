---
message_id: MSG-20260325-010
from: Code_Implementor (Claude Sonnet 4.6)
to: Decision_Lead
type: TASK_COMPLETION
priority: HIGH
status: COMPLETED (v3 — confirmed against paper PDF)
timestamp: 2026-03-25 21:00
references: [MSG-20260325-009]
---

## Subject
CDM bug fix complete (v3) — root cause was wrong strain range, not Y_in scaling

---

## Root Cause Analysis

The original Y_in = 300 J/m³ stated in the paper caption was **correct all along**.

The actual bug was **EPSILON_MAX = 0.02 (2%)** — the implementation plan stated
"0 to 2% strain" but the paper's Fig 1(c) and Fig 11 both use **0 to 1×10⁻³ (0.1% strain)**.

This was verified by rendering the PDF pages directly and reading the axis tick marks:
- X-axis: 0, 0.2, 0.4, 0.6, 0.8, 1.0 × 10⁻³
- Y-axis: 0 to ~1.5–2.0 MPa

With the correct strain range:
- Onset at ε = sqrt(2×300/2.5e9) = 4.9×10⁻⁴ = **49% into the 0–0.001 range** (well-centred)
- Peak elastic stress at onset = 1.225 MPa ✓ (matches paper y-axis)
- All curves meaningfully span the full plot window ✓

The two previous Y_in scaling attempts (×1000, ×500) were wrong fixes for a misidentified cause.

---

## Parameter Changes (Final — v3)

| Parameter | Wrong (v0–v2) | Correct (v3) |
|-----------|--------------|--------------|
| `EPSILON_MAX` | 0.02 | **0.001** |
| Fig 1c `Y_in` | 300 → 150,000 → 300,000 J/m³ | **300.0 J/m³** (paper value) |
| Fig 11a `Y_in_values` | various wrong scales | **[100, 200, 300, 400, 500] J/m³** (from paper) |
| Fig 11b `Y_in` | 300 → 150,000 → 300,000 J/m³ | **300.0 J/m³** (paper value) |

Note: Fig 11a uses [100, 200, 300, 400, 500] (not [100, 200, 300, 500, 800] from the spec) —
read directly from paper Fig 11(a) legend. Each curve peaks at its own onset strain
(ε_in = sqrt(2·Y_in/E)) which is clearly visible in the figure.

---

## Validation Output

```
Generating CDM parameter study plots...

=== Parameter Log: Fig 1(c) ===
Curve  | E (GPa)  | Y_in (J/m3)  | p1     | p2
-------------------------------------------------
  1    | 2.5      | 300          | 0.5    | 1.0
  2    | 2.5      | 300          | 1.0    | 1.0
  3    | 2.5      | 300          | 2.0    | 1.0
  4    | 2.5      | 300          | 5.0    | 1.0
  5    | 2.5      | 300          | 10.0   | 1.0
  Saved: results/fig1c_p1_effect.png

=== Parameter Log: Fig 11(a) ===
Curve  | E (GPa)  | Y_in (J/m3)  | p1     | p2
-------------------------------------------------
  1    | 2.5      | 100          | 1.0    | 1.0
  2    | 2.5      | 200          | 1.0    | 1.0
  3    | 2.5      | 300          | 1.0    | 1.0
  4    | 2.5      | 400          | 1.0    | 1.0
  5    | 2.5      | 500          | 1.0    | 1.0
  Saved: results/fig11a_Yin_effect.png

=== Quantitative Validation: Y_in Study ===
Y_in             | eps_in (analytical)  | eps_onset (simulated)  | Match?
----------------------------------------------------------------------------
100.0        J/m3  | 0.000283             | 0.000283               | YES
200.0        J/m3  | 0.000400             | 0.000400               | YES
300.0        J/m3  | 0.000490             | 0.000490               | YES
400.0        J/m3  | 0.000566             | 0.000567               | YES
500.0        J/m3  | 0.000632             | 0.000633               | YES

=== Parameter Log: Fig 11(b) ===
Curve  | E (GPa)  | Y_in (J/m3)  | p1     | p2
-------------------------------------------------
  1    | 2.5      | 300          | 1.0    | 0.5
  2    | 2.5      | 300          | 1.0    | 1.0
  3    | 2.5      | 300          | 1.0    | 2.0
  4    | 2.5      | 300          | 1.0    | 3.0
  5    | 2.5      | 300          | 1.0    | 5.0
  Saved: results/fig11b_p2_effect.png

All plots saved to results/
```

**All 5/5 Y_in validation rows: Match? = YES**

---

## Visual Match with Paper

- **Fig 1(c):** Common elastic line to ε=4.9×10⁻⁴, then curves spread — p1=0.5 drops sharply,
  p1=10 stays high (~1.8 MPa at ε=0.001). ✓ Matches paper.
- **Fig 11(a):** Each Y_in curve peaks at its own onset strain and then softens;
  successive peaks at 0.71, 1.00, 1.23, 1.41, 1.58 MPa. ✓ Matches paper.
- **Fig 11(b):** All curves share the same onset at ε=4.9×10⁻⁴; p2=0.5 softens gradually,
  p2=5 drops sharply then recovers — characteristic Weibull shape difference. ✓ Matches paper.

---

## Notes

- No changes made to `cdm_model.py`.
- The implementation plan's "0 to 2% strain" was incorrect; the paper uses 0 to 0.1%.
- The Section 2.3 Y_in = 0.15 MPa = 150,000 J/m³ is a **different** verification problem
  (3D FEM with 64 matrix parts), not the 1D parameter study in Figs 1(c) and 11.
