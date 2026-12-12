# Screening Dossier: Candidate `JAK2-LEAD-001`
> **[ILLUSTRATIVE / SYNTHETIC DEMO DATA]** This record uses synthetic demonstration values without experimental assay provenance. It is provided for workflow triage illustration only.
> **Research Triage Notice:** Prototype decision-support output requiring expert medicinal-chemistry review and experimental confirmation. Not an authorization for animal studies or clinical decisions.

**Decision Gate Verdict:** [HOLD FOR OPTIMIZATION / EVIDENCE] (`HOLD_FOR_OPTIMIZATION`)
**Composite MPO Score:** `0.999 / 1.000`
**Evidence Coverage:** `illustrative (0/18 measured)` | **Execution Mode:** `deterministic` | **TPP:** `1.1.0`

## 1. Multi-Parameter Optimization (MPO) Pillar Scores
| Pillar | Weight | Pillar Score | Key Driver |
| :--- | :--- | :--- | :--- |
| Potency | 35% | `1.000` | JAK2 IC50 & cellular pSTAT5 |
| Selectivity | 20% | `1.000` | JAK1/3 & TYK2 selectivity window |
| Safety & DILI | 25% | `1.000` | Reactive metabolites, CYP, hERG, PAINS |
| PhysChem & LipE | 10% | `0.988` | cLogP, MW, TPSA, HBD/HBA/RotBonds, LipE & LE |
| Developability | 10% | `1.000` | Solubility & microsomal stability |

## 2. Key Calculated Properties
- **Lipophilic Ligand Efficiency (LipE):** `5.91`
- **Ligand Efficiency (LE):** `0.375` kcal/mol/HA
- **Binding Efficiency Index (BEI):** `19.9`
- **Selectivity Window:** `JAK1: 45.2x (>= 30.0x) | JAK3: 72.6x (>= 50.0x) | TYK2: 15.3x (>= 10.0x)`
- **DILI Risk Assessment:** `LOW`

## 3. Critical Gate Liabilities & Threshold Checks
| Gate | Status | Observed | Threshold | Rationale |
| :--- | :--- | :--- | :--- | :--- |
| Provenance Gate (Illustrative Data) | `HOLD` | `is_illustrative=True status` | `measured experimental provenance` | INSUFFICIENT_EVIDENCE: Illustrative/synthetic candidate requires experimental confirmation; cannot ADVANCE |

## 4. Multi-Agent Reasoning Dossier
### Physicochemical & Efficiency Specialist
```
[PhysChem_Efficiency_Specialist] Evaluation for candidate JAK2-LEAD-001:
- Lipophilic Ligand Efficiency (LipE): 5.91 (Target >= 4.5, Ideal >= 5.5)
- Ligand Efficiency (LE): 0.375 kcal/mol/HA (Target >= 0.32, Ideal >= 0.38)
- cLogP: 2.3 (Ideal <= 3.0, Acceptable <= 3.5)
- Molecular Weight: 412.5 g/mol, TPSA: 82.4 Å² (Target [60.0, 120.0] Å²)
- HBD/HBA/RotBonds: 2/5/4 (Limits <= 3/7/7)
  ✅ GATE PASSED: Excellent binding efficiency per heavy atom and well-balanced lipophilicity.
```

### Kinase Potency & Selectivity Specialist
```
[Kinase_Potency_Selectivity_Specialist] Evaluation for candidate JAK2-LEAD-001:
- JAK2 Enzymatic IC50: 6.2 nM (Target <= 50.0 nM)
- Cellular pSTAT5 IC50: 45.0 nM (Target <= 250.0 nM)
- Isoform Selectivity Folds: JAK1: 45.2x (>= 30.0x) | JAK3: 72.6x (>= 50.0x) | TYK2: 15.3x (>= 10.0x)
  ✅ SELECTIVITY GATE PASSED: Clean selectivity window sparing JAK1, JAK3, and TYK2.
```

### Toxicology & Safety Specialist
```
[ADMET_DILI_Safety_Specialist] Safety evaluation for candidate JAK2-LEAD-001:
- DILI Risk Tier: LOW
- Metabolic Stability: HLM T1/2 68.0 min (Target >= 30.0 min)
- CYP Inhibition Status: Clean
- hERG Status: Clean (IC50 22.0 µM)
  ✅ SAFETY PROFILE CLEAN: No critical structural or metabolic flags.
```

### Portfolio Governance Lead
```
[MPO_Governance_Decision_Specialist] Synthesis for candidate JAK2-LEAD-001:
- Composite MPO Score: 0.999 / 1.000 (Advance Threshold: >= 0.75)
  * Potency Pillar (35%): 1.000
  * Selectivity Pillar (20%): 1.000
  * Safety & DILI Pillar (25%): 1.000
  * PhysChem & LipE Pillar (10%): 0.988
  * Developability Pillar (10%): 1.000
- Final Decision Gate Verdict: HOLD_FOR_OPTIMIZATION
  ⚠️ GATE OBSTACLES IDENTIFIED:
    * INSUFFICIENT_EVIDENCE: Illustrative/synthetic candidate requires experimental confirmation; cannot ADVANCE
```


---

# Screening Dossier: Candidate `JAK2-GREASY-TRAP-002`
> **[ILLUSTRATIVE / SYNTHETIC DEMO DATA]** This record uses synthetic demonstration values without experimental assay provenance. It is provided for workflow triage illustration only.
> **Research Triage Notice:** Prototype decision-support output requiring expert medicinal-chemistry review and experimental confirmation. Not an authorization for animal studies or clinical decisions.

**Decision Gate Verdict:** [REJECT / CRITICAL LIABILITY] (`REJECT_CRITICAL_LIABILITY`)
**Composite MPO Score:** `0.456 / 1.000`
**Evidence Coverage:** `illustrative (0/18 measured)` | **Execution Mode:** `deterministic` | **TPP:** `1.1.0`

## 1. Multi-Parameter Optimization (MPO) Pillar Scores
| Pillar | Weight | Pillar Score | Key Driver |
| :--- | :--- | :--- | :--- |
| Potency | 35% | `0.733` | JAK2 IC50 & cellular pSTAT5 |
| Selectivity | 20% | `0.275` | JAK1/3 & TYK2 selectivity window |
| Safety & DILI | 25% | `0.460` | Reactive metabolites, CYP, hERG, PAINS |
| PhysChem & LipE | 10% | `0.295` | cLogP, MW, TPSA, HBD/HBA/RotBonds, LipE & LE |
| Developability | 10% | `0.000` | Solubility & microsomal stability |

## 2. Key Calculated Properties
- **Lipophilic Ligand Efficiency (LipE):** `3.79`
- **Ligand Efficiency (LE):** `0.311` kcal/mol/HA
- **Binding Efficiency Index (BEI):** `16.82`
- **Selectivity Window:** `JAK1 FAIL: 8.5x (< 30.0x) | JAK3 FAIL: 12.7x (< 50.0x) | TYK2 FAIL: 4.4x (< 10.0x)`
- **DILI Risk Assessment:** `HIGH`

## 3. Critical Gate Liabilities & Threshold Checks
| Gate | Status | Observed | Threshold | Rationale |
| :--- | :--- | :--- | :--- | :--- |
| Selectivity Gate | `HOLD` | `JAK1 FAIL: 8.5x (< 30.0x) | JAK3 FAIL: 12.7x (< 50.0x) | TYK2 FAIL: 4.4x (< 10.0x) fold` | `JAK1>=30.0x, JAK3>=50.0x, TYK2>=10.0x` | Selectivity Gate: Insufficient window (JAK1 FAIL: 8.5x (< 30.0x) | JAK3 FAIL: 12.7x (< 50.0x) | TYK2 FAIL: 4.4x (< 10.0x)) |
| hERG Cardiotoxicity Veto | `REJECT` | `3.4 µM` | `>= 10.0` | hERG Veto: IC50 3.4 µM < 10.0 µM minimum safety window |
| CYP Inhibition Gate | `HOLD` | `3A4=2.1, 2D6=3.8, 2C9=4.2 µM` | `>= 10.0` | CYP Inhibition Gate: One or more CYP isoforms < 10.0 µM |
| Lipophilicity Trap Gate | `REJECT` | `4.6 cLogP` | `<= 3.5` | PhysChem Gate: Lipophilicity trap cLogP 4.6 > 3.5 |
| TPSA Gate | `HOLD` | `58.2 Å²` | `60.0 - 120.0` | PhysChem Gate: TPSA 58.2 Å² outside [60.0, 120.0] Å² |
| Binding Efficiency Gate | `HOLD` | `LipE=3.79, LE=0.311 unitless / kcal/mol/HA` | `LipE >= 4.5, LE >= 0.32` | Efficiency Gate: LipE (3.79) or LE (0.311) below acceptable minimum |
| Aqueous Solubility Gate | `HOLD` | `6.5 µg/mL` | `>= 20.0` | Developability Gate: Solubility 6.5 µg/mL < 20.0 µg/mL |
| Metabolic Stability Gate | `HOLD` | `14.0 min` | `>= 30.0` | Developability Gate: HLM T1/2 14.0 min < 30.0 min |
| Provenance Gate (Illustrative Data) | `HOLD` | `is_illustrative=True status` | `measured experimental provenance` | INSUFFICIENT_EVIDENCE: Illustrative/synthetic candidate requires experimental confirmation; cannot ADVANCE |

## 4. Multi-Agent Reasoning Dossier
### Physicochemical & Efficiency Specialist
```
[PhysChem_Efficiency_Specialist] Evaluation for candidate JAK2-GREASY-TRAP-002:
- Lipophilic Ligand Efficiency (LipE): 3.79 (Target >= 4.5, Ideal >= 5.5)
- Ligand Efficiency (LE): 0.311 kcal/mol/HA (Target >= 0.32, Ideal >= 0.38)
- cLogP: 4.6 (Ideal <= 3.0, Acceptable <= 3.5)
- Molecular Weight: 498.6 g/mol, TPSA: 58.2 Å² (Target [60.0, 120.0] Å²)
- HBD/HBA/RotBonds: 1/4/7 (Limits <= 3/7/7)
  ⚠️ WARNING: cLogP exceeds ideal threshold of 3.0. High risk of lipophilicity trap.
  ❌ GATE FAILED: Candidate does not meet minimum efficiency criteria (LipE/LE).
```

### Kinase Potency & Selectivity Specialist
```
[Kinase_Potency_Selectivity_Specialist] Evaluation for candidate JAK2-GREASY-TRAP-002:
- JAK2 Enzymatic IC50: 4.1 nM (Target <= 50.0 nM)
- Cellular pSTAT5 IC50: 180.0 nM (Target <= 250.0 nM)
- Isoform Selectivity Folds: JAK1 FAIL: 8.5x (< 30.0x) | JAK3 FAIL: 12.7x (< 50.0x) | TYK2 FAIL: 4.4x (< 10.0x)
  ❌ SELECTIVITY GATE FAILED: Inadequate margin against off-target JAK isoforms; risk of pan-JAK immunosuppression.
```

### Toxicology & Safety Specialist
```
[ADMET_DILI_Safety_Specialist] Safety evaluation for candidate JAK2-GREASY-TRAP-002:
- DILI Risk Tier: HIGH
- Metabolic Stability: HLM T1/2 14.0 min (Target >= 30.0 min)
- CYP Inhibition Status: FLAGGED
- hERG Status: FLAGGED (IC50 3.4 µM)
  ⚠️ IDENTIFIED SAFETY LIABILITIES:
    * Rule-of-Two DILI Risk: cLogP 4.60 > 3.0
    * CYP3A4 Liability: IC50 2.1 µM < 10.0 µM
    * CYP2D6 Liability: IC50 3.8 µM < 10.0 µM
    * CYP2C9 Liability: IC50 4.2 µM < 10.0 µM
    * Metabolic Clearance Liability: HLM T1/2 14.0 min < 30.0 min
    * hERG Cardiotoxicity Alert: IC50 3.4 µM < 10.0 µM
```

### Portfolio Governance Lead
```
[MPO_Governance_Decision_Specialist] Synthesis for candidate JAK2-GREASY-TRAP-002:
- Composite MPO Score: 0.456 / 1.000 (Advance Threshold: >= 0.75)
  * Potency Pillar (35%): 0.733
  * Selectivity Pillar (20%): 0.275
  * Safety & DILI Pillar (25%): 0.460
  * PhysChem & LipE Pillar (10%): 0.295
  * Developability Pillar (10%): 0.000
- Final Decision Gate Verdict: REJECT_CRITICAL_LIABILITY
  ⚠️ GATE OBSTACLES IDENTIFIED:
    * Selectivity Gate: Insufficient window (JAK1 FAIL: 8.5x (< 30.0x) | JAK3 FAIL: 12.7x (< 50.0x) | TYK2 FAIL: 4.4x (< 10.0x))
    * hERG Veto: IC50 3.4 µM < 10.0 µM minimum safety window
    * CYP Inhibition Gate: One or more CYP isoforms < 10.0 µM
    * PhysChem Gate: Lipophilicity trap cLogP 4.6 > 3.5
    * PhysChem Gate: TPSA 58.2 Å² outside [60.0, 120.0] Å²
    * Efficiency Gate: LipE (3.79) or LE (0.311) below acceptable minimum
    * Developability Gate: Solubility 6.5 µg/mL < 20.0 µg/mL
    * Developability Gate: HLM T1/2 14.0 min < 30.0 min
    * INSUFFICIENT_EVIDENCE: Illustrative/synthetic candidate requires experimental confirmation; cannot ADVANCE
```


---

# Screening Dossier: Candidate `JAK2-TOX-ALERT-003`
> **[ILLUSTRATIVE / SYNTHETIC DEMO DATA]** This record uses synthetic demonstration values without experimental assay provenance. It is provided for workflow triage illustration only.
> **Research Triage Notice:** Prototype decision-support output requiring expert medicinal-chemistry review and experimental confirmation. Not an authorization for animal studies or clinical decisions.

**Decision Gate Verdict:** [REJECT / CRITICAL LIABILITY] (`REJECT_CRITICAL_LIABILITY`)
**Composite MPO Score:** `0.796 / 1.000`
**Evidence Coverage:** `illustrative (0/18 measured)` | **Execution Mode:** `deterministic` | **TPP:** `1.1.0`

## 1. Multi-Parameter Optimization (MPO) Pillar Scores
| Pillar | Weight | Pillar Score | Key Driver |
| :--- | :--- | :--- | :--- |
| Potency | 35% | `0.975` | JAK2 IC50 & cellular pSTAT5 |
| Selectivity | 20% | `1.000` | JAK1/3 & TYK2 selectivity window |
| Safety & DILI | 25% | `0.450` | Reactive metabolites, CYP, hERG, PAINS |
| PhysChem & LipE | 10% | `0.924` | cLogP, MW, TPSA, HBD/HBA/RotBonds, LipE & LE |
| Developability | 10% | `0.500` | Solubility & microsomal stability |

## 2. Key Calculated Properties
- **Lipophilic Ligand Efficiency (LipE):** `5.12`
- **Ligand Efficiency (LE):** `0.388` kcal/mol/HA
- **Binding Efficiency Index (BEI):** `20.55`
- **Selectivity Window:** `JAK1: 35.0x (>= 30.0x) | JAK3: 56.7x (>= 50.0x) | TYK2: 11.7x (>= 10.0x)`
- **DILI Risk Assessment:** `HIGH`

## 3. Critical Gate Liabilities & Threshold Checks
| Gate | Status | Observed | Threshold | Rationale |
| :--- | :--- | :--- | :--- | :--- |
| Safety Gate (DILI / Reactive) | `REJECT` | `reactive=True, hepatotoxicity=True flag` | `both False` | Safety Gate: Severe structural hepatotoxicity or reactive metabolite flag |
| Provenance Gate (Illustrative Data) | `HOLD` | `is_illustrative=True status` | `measured experimental provenance` | INSUFFICIENT_EVIDENCE: Illustrative/synthetic candidate requires experimental confirmation; cannot ADVANCE |

## 4. Multi-Agent Reasoning Dossier
### Physicochemical & Efficiency Specialist
```
[PhysChem_Efficiency_Specialist] Evaluation for candidate JAK2-TOX-ALERT-003:
- Lipophilic Ligand Efficiency (LipE): 5.12 (Target >= 4.5, Ideal >= 5.5)
- Ligand Efficiency (LE): 0.388 kcal/mol/HA (Target >= 0.32, Ideal >= 0.38)
- cLogP: 2.8 (Ideal <= 3.0, Acceptable <= 3.5)
- Molecular Weight: 385.4 g/mol, TPSA: 88.5 Å² (Target [60.0, 120.0] Å²)
- HBD/HBA/RotBonds: 2/6/4 (Limits <= 3/7/7)
  ✅ GATE PASSED: Excellent binding efficiency per heavy atom and well-balanced lipophilicity.
```

### Kinase Potency & Selectivity Specialist
```
[Kinase_Potency_Selectivity_Specialist] Evaluation for candidate JAK2-TOX-ALERT-003:
- JAK2 Enzymatic IC50: 12.0 nM (Target <= 50.0 nM)
- Cellular pSTAT5 IC50: 78.0 nM (Target <= 250.0 nM)
- Isoform Selectivity Folds: JAK1: 35.0x (>= 30.0x) | JAK3: 56.7x (>= 50.0x) | TYK2: 11.7x (>= 10.0x)
  ✅ SELECTIVITY GATE PASSED: Clean selectivity window sparing JAK1, JAK3, and TYK2.
```

### Toxicology & Safety Specialist
```
[ADMET_DILI_Safety_Specialist] Safety evaluation for candidate JAK2-TOX-ALERT-003:
- DILI Risk Tier: HIGH
- Metabolic Stability: HLM T1/2 42.0 min (Target >= 30.0 min)
- CYP Inhibition Status: Clean
- hERG Status: Clean (IC50 18.0 µM)
  ⚠️ IDENTIFIED SAFETY LIABILITIES:
    * Reactive Metabolite Alert: Glutathione (GSH) adduct risk detected
    * Structural DILI Alert: Core scaffold flags HepG2 cytotoxicity risk
```

### Portfolio Governance Lead
```
[MPO_Governance_Decision_Specialist] Synthesis for candidate JAK2-TOX-ALERT-003:
- Composite MPO Score: 0.796 / 1.000 (Advance Threshold: >= 0.75)
  * Potency Pillar (35%): 0.975
  * Selectivity Pillar (20%): 1.000
  * Safety & DILI Pillar (25%): 0.450
  * PhysChem & LipE Pillar (10%): 0.924
  * Developability Pillar (10%): 0.500
- Final Decision Gate Verdict: REJECT_CRITICAL_LIABILITY
  ⚠️ GATE OBSTACLES IDENTIFIED:
    * Safety Gate: Severe structural hepatotoxicity or reactive metabolite flag
    * INSUFFICIENT_EVIDENCE: Illustrative/synthetic candidate requires experimental confirmation; cannot ADVANCE
```


---

