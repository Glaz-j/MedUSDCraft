# MedUSDCraft

**Spec-Grounded, Self-Improving Programmatic USD Asset Generation for Tight-Tolerance Medical Manipulation in Newton (`MJWarp`)**

[![Paper PDF](https://img.shields.io/badge/Paper-PDF%20(main.pdf)-b31b1b)](paper/main.pdf)
[![Assets on Hugging Face](https://img.shields.io/badge/🤗%20Hugging%20Face-MedUSDCraft--Assets-blue)](https://huggingface.co/datasets/GlazJ/MedUSDCraft-Assets)

`MedUSDCraft` extends the programmatic simulation-ready USD asset paradigm of [NVlabs/USDCraft](https://github.com/NVlabs/USDCraft) (pinned upstream commit `8522224`, unmodified) to **millimeter-tolerance clinical medical manipulation** running on **Newton 1.6.1 / MJWarp 3.12.0**.

Instead of modifying the upstream framework, `MedUSDCraft` introduces a **Harness Self-Improvement (HSI)** engine that evolves three plug-in harness modules (`newton_compiler_rules.py`, `sim_free_checks.py`, `author_guidance.md`) strictly on 6 Dev specifications, freezes `H_final`, and evaluates zero-shot on 12 Holdout Test medical assets (54 blind trajectories, 93 sub-actions) plus an expanding suite of clinical OOD instruments.

---

## Core Results (`MedSpec-Bench v1.0`: 6 Dev + 12 Holdout Test = 18 Assets, 54 Blind Runs)

All methods use the identical locked generation model (`gpt-6.2-sol`, `--reasoning low`), unmodified `mechanical_gate.py`, and pre-locked hidden perturbation seeds.

| Method | Dev /18 | Holdout Test /36 | **All Action SR** | Compile / Spec / No-Shrink | Stable | **Full Gate** | Unique Errors ↓ | Peg / Tray / Prismatic / Revolute |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Vanilla `USDCraft v2` | 0 | 3 (8.3%) | `3/54 (5.6%)` | `18 · 12 · 4` | 10/18 | `1/18` | 58 | `0/18 · 0/12 · 3/12 · 0/12` |
| Deterministic Rule Repair (`0 LLM`) | 9 | 13 (36.1%) | `22/54 (40.7%)` | `18 · 18 · 10` | 11/18 | `3/18` | 30 | `16/18 · 3/12 · 3/12 · 0/12` |
| Exp-5.9 (Schema-Grounded HSI) | **15** | 16 (44.4%) | `31/54 (57.4%)` | `18 · 13 · 10` | 10/18 | `3/18` | 33 | `16/18 · 3/12 · 9/12 · 3/12` |
| Exp-5.14 (Multi-Instance Margin HSI) | **15** | 17 (47.2%) | `32/54 (59.3%)` | `18 · 17 · 10` | **12/18** | `7/18` | 26 | `16/18 · 4/12 · 9/12 · 3/12` |
| **Exp-5.16 (Warm-Start + Armature HSI, Champion)** | **15** | **`25 (69.4%)`** | **`40/54 (74.1%)`** | **`18 · 18 · 10`** | **12/18** | **`8/18`** | **`19`** | **`16/18 · 3/12 · 12/12 · 9/12`** |

> **Physical Lower-Bound Finding (`Exp-5.17`)**: A 364-configuration synthetic high-speed drop scan at `240 Hz × 2 substeps (dt = 1/480 s)` confirms that the remaining `9/54` tray-floor tunneling failures are governed by an engine-side discrete first-contact penetration lower bound (`1.455 mm > 1.0 mm` tolerance prior to first solver contact response), establishing `Exp-5.16` as the asset-side optimum under the locked evaluator.

---

## Methodology: Three Pillars of `MedSpec-HSI`

`MedSpec-HSI` restructures the Harness Self-Improvement loop around three tightly coupled stages—**Propose → Verify → Generalize**—each directly targeting a fundamental failure mode of vanilla HSI under tight-tolerance, noisy physics simulation:

```text
Vanilla HSI Failure Modes                      MedSpec-HSI Three Pillars
─────────────────────────────────────────      ──────────────────────────────────────────────────────
1. Black-box binary errors, schema hallucination  ──▶  [Propose]    Physics-Observable Attribution & Grounded Routing
2. Sparse-reward deadlock, sim/OOD variance       ──▶  [Verify]     Deadlock-Free, Low-Variance Stratified Gating
3. Single-instance overfitting, soft prompt drift ──▶  [Generalize] Multi-Instance Margin Evolution & Gate Promotion
```

1. **`[Propose]` Physics-Observable Attribution & Grounded Routing**: Upgrades black-box binary error codes to quantitative micro-physics telemetry (6-axis settle velocity breakdown, transient vs. steady floor penetration, joint stall stroke), grounds the action space in a source-verified **Newton 1.6.1 / MJWarp 3.12.0 USD Schema Card** (`harness/newton_usd_schema_card.md`) + synthetic physical probes, and pairs negative memory with anti-stall target routing (`Exp-5.8 → Exp-5.9: +13.0 pp`; `Exp-5.16: 74.1%`).
2. **`[Verify]` Deadlock-Free, Low-Variance Stratified Gating**: Replaces all-or-nothing batch commits (which deadlock at `0/54` in `Exp-5.4`) with atomic stratified lexicographic & family-aggregated non-inferiority gating, hardened by `K=3` paired verification, `USD-Diff` no-op rejection, fast offline dry-run unit tests, and strict out-of-scope artifact reuse (`0` out-of-scope drift or timeout false-negatives in `Exp-5.16`).
3. **`[Generalize]` Multi-Instance Margin Evolution & Gate Promotion**: Evaluates commits across independent paired Dev pools (`Set A + Set B`) with `0.50 mm/s` settle safety headroom (lifting same-spec cross-regeneration Full Gate retention from `20%` in `Exp-5.13` to `100%` in `Exp-5.14`), promotes effective soft prompt rules into hard offline `sim_free_checks.py` gates (rigid-body welded watertight audits, perturbed 25-pose sweeps, polygonal inner-bore compensation), and employs Dev-only warm-start curriculum evolution to eliminate cold-start rule-recovery variance (`Exp-5.15 → Exp-5.16`).

### Key Empirical Physics Findings
- **Sampled-Feedback Revolute Armature Law (`Exp-5.16`)**: Synthetic low-inertia rod probes reveal that frequency stability ($\omega \Delta t \le 0.5$) alone is insufficient under sampled velocity feedback (`0/9` light rods). Enforcing $J_{\mathrm{target}} = \max\!\left(\frac{k}{(0.5/\Delta t)^2},\, b\Delta t\right)$ with matched passive critical damping lifts synthetic light rods to `9/9` and breaks the 10-round `0/9` revolute Holdout Test deadlock (`0/9 → 6/9`; `12/12` prismatic Action SR & `4/4` prismatic Full Gate).
- **Discrete First-Contact Penetration Lower Bound (`Exp-5.17`)**: A 364-configuration synthetic drop scan at `240 Hz × 2 substeps (dt = 1/480 s)` confirms that high-speed drop impact penetrates `1.455 mm` in a single discrete step prior to first solver contact response (`> 1.0 mm` floor tolerance), bounding asset-side tuning and establishing `Exp-5.16` as the asset-side optimum under the locked evaluator.

---

## Repository Structure

```text
MedUSDCraft/
├── harness/
│   ├── H_final_exp5_16/           # Frozen Champion Harness (compiler rules, sim-free checks, guidance)
│   └── newton_usd_schema_card.md  # Verified Newton 1.6.1 / MJWarp 3.12.0 USD schema reference
├── hsi/                           # MedSpec-HSI evolution, telemetry, scoped-cache & freeze scripts
├── evaluator/                     # Headless Newton MJWarp mechanical gate & spec/geometry auditors
├── specs/
│   ├── medspec_bench_v1.json      # Locked 18-asset benchmark manifest
│   ├── v1_18/                     # 18 rigid/articulated tight-clearance medical specs
│   └── clinical_ood16/            # 16 high-clinical-fidelity OOD medical instrument specs
├── reports/                       # Detailed Markdown acceptance reports (Exp-5.12 ~ Exp-5.17)
├── figures/                       # Diagnostic & comparison plots
└── notes/                         # Design specs & full experimental log (Exp-5.0 ~ Exp-5.17)
```

---

## 3D USD Assets (Hugging Face)

All compiled `.usdc` assets (macOS Quick Look / Isaac Sim / Newton ready) are hosted separately on Hugging Face:
- **Dataset**: [GlazJ/MedUSDCraft-Assets](https://huggingface.co/datasets/GlazJ/MedUSDCraft-Assets)
  - `v1_18/`: 18 champion `Exp-5.16` medical benchmark assets
  - `clinical_ood16/`: High-clinical-fidelity OOD medical instruments (hemostatic clamp, Macintosh laryngoscope, 3-way stopcock, laparoscopic clip applier, insulin pen, orthopedic bone caliper, Vacutainer rack, ampoule holder, microsurgery caddy, etc.)

```bash
hf download GlazJ/MedUSDCraft-Assets --repo-type dataset --local-dir ./assets
```

---

## Upstream Dependency

- Upstream asset generator: [NVlabs/USDCraft](https://github.com/NVlabs/USDCraft) (commit `8522224`)
- Physics backend: NVIDIA Newton `1.6.1` / MuJoCo Warp (`MJWarp`) `3.12.0`
