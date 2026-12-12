---
name: independent-reviewer
description: >-
  Read-only, context-isolated Independent Reviewer Gate for Research_Rover (JAK2 Kinase
  Inhibitor TPP & Screening Cascade). Enforces Dual-Tier Review Routing (INTERNAL REVIEW vs.
  EXTERNAL REVIEW [Sanitized]), P0/P1/P2 adversarial scientific and software audit checks,
  TPP/provenance/safety-veto compliance, and strict 3rd-party secret/proprietary-data redaction.
---

# Independent Reviewer Gate (Scientific Research & Drug Discovery)

This skill defines Research_Rover's **Dual-Tier Review Protocol**, adapted from Specsynth's independent reviewer gate for medicinal chemistry, ADMET safety, and Google ADK screening cascades. Always execute **Tier 1 (Internal Independent Review)** via a **read-only, context-isolated subagent** (`EnableWriteTools=false`, e.g., `research`) before committing or preparing any external review summary.

---

## 1. Dual-Tier Routing Policy

### Tier 1 — INTERNAL REVIEW (Default, Fast Inner Loop)
Handled completely by the internal read-only Reviewer Subagent + automated `pytest` / CLI checks:
- **Deterministic MedChem & ADMET Math Integrity:** Verify `pIC50 = 9 - log10(IC50_nM)`, `LipE = pIC50 - cLogP`, `LE = 1.37 * pIC50 / HAC`, `BEI = pIC50 / (MW / 1000.0)`, isoform selectivity fold ratios (`IC50_off_target / IC50_JAK2`), and MPO desirability ramps (`jak2_adk/tools/`).
- **TPP Single-Source-of-Truth & Gate Integrity:** Verify `TargetProductProfile` weights sum to `1.0`, thresholds are internally consistent, all configured TPP limits (`TPSA`, `HBD`, `HBA`, `rot_bonds`, `cLogP`, `MW`, `LipE`, `LE`, potency, selectivity, `HLM`, `solubility`, `CYP`, `hERG`) are enforced or explicitly informational, and agent prompts/reports read from one TPP source.
- **Safety Veto & Fail-Closed Input Checks:** Verify `NaN`, `inf`, negative/zero IC50s, negative counts, empty IDs, and contradictory records are rejected; missing critical inputs produce `HOLD / INSUFFICIENT_DATA` (never treated as clean); and critical safety liabilities (`reactive_metabolite_risk`, `hepatotoxicity_alert`, `hERG`, `CYP`, `PAINS`) cannot be masked by a high composite MPO score.
- **Scientific Evidence Provenance & Claim Accuracy:** Verify decision-driving inputs carry provenance/status (`measured`, `predicted`, `curated`, `assumed`, `illustrative`, `missing`), illustrative/missing/untraceable evidence cannot yield `ADVANCE`, and `README.md`, CLI outputs, and HTML/Markdown reports do not present hypothetical funnels, cost savings, or animal-study claims as validated experimental outcomes.
- **ADK Workflow & Deterministic Authority:** Verify `deterministic` and `adk` execution modes return equivalent typed metrics/gates, `session.state` hand-offs deliver all upstream results to `GovernanceAgent`, LLMs explain rather than override deterministic calculations, and CI tests use mock/stub model boundaries with zero live credentials.

### Tier 2 — EXTERNAL REVIEW [Sanitized] (Milestone Gate Only)
Reserved **only** for milestone boundaries or changes requiring external medicinal-chemistry or domain authority (never per-commit round trips):
1. **Medicinal Chemistry & Kinase Biology Validity:** JAK1/JAK2/JAK3/TYK2 selectivity windows, Rule-of-Two DILI risk, LipE/LE/BEI cutoffs, cellular pSTAT5 translation, hERG/CYP/GSH reactive-metabolite veto thresholds, and structural PAINS vs. experimentally confirmed assay-interference policy.
2. **Decision-Gate & Governance Policy:** Changes to `TargetProductProfile` defaults, `DecisionVerdict` semantics, or evidence-provenance requirements for `ADVANCE`.
3. **Breaking Public Contracts & Release Milestones:** Breaking changes to `CandidateInput`, `CandidateEvaluationReport`, CLI/JSON schemas, or Issues `#1`–`#5` milestone acceptance.

---

## 2. Mandatory 3rd-Party Secret & Sensitivity Redaction Gate

> [!CAUTION]
> **NEVER reveal secure, proprietary, or sensitive information to any 3rd party.**
> Before preparing ANY summary, PR note, or question for external review, audit the content and BLOCK if any of the following appear:
> - **Secrets, Keys & Tokens:** `.env` files, `GOOGLE_API_KEY`, `GEMINI_API_KEY`, bearer tokens, API/cloud credentials, or private keys.
> - **Proprietary Chemical & Assay Data:** Proprietary SMILES/structures, unpublished SAR series, embargoed assay readouts, internal compound registry IDs, or PII/emails/usernames.
> - **Local Host Details:** Absolute local filesystem paths (e.g., `C:\Users\...`, `/home/...`), internal hostnames, or machine-specific `.venv` paths.
> - **Unpatched Vulnerability Exploits:** Route security vulnerabilities privately (e.g., GitHub Private Security Advisory) rather than public issues or third-party chats.
>
> **Allowed Externally:** Public commit SHAs / GitHub PR diffs, sanitized synthetic/illustrative test fixtures (`examples/candidates.json`), public GitHub Actions run links, and redacted contract/TPP docs.

---

## 3. Read-Only Subagent Audit Checklist

When invoked as the Internal Independent Reviewer (`research-rover-reviewer`):
1. **Inspect Actual Evidence Only:** Read `git status`, `git diff`, modified files, and observed `pytest` / CLI outputs. Do NOT rely on the implementer's claims or explanations.
2. **Adversarial Bypass Hunt:** Attempt to construct invalid or unsafe states via public APIs:
   - `CandidateInput` with `NaN`/`inf`, `IC50 <= 0`, negative counts, `hbd > heavy_atom_count`, or missing critical fields;
   - High-MPO candidate with `hERG < 10 µM`, `CYP < 10 µM`, `reactive_metabolite_risk=True`, `hepatotoxicity_alert=True`, or `pains_alert=True` attempting to reach `ADVANCE`;
   - `is_illustrative=True` or `EvidenceStatus.MISSING` / `ILLUSTRATIVE` / `PREDICTED`-only candidate attempting to reach `ADVANCE`;
   - `TargetProductProfile` with weights not summing to `1.0` or inverted ideal/acceptable thresholds;
   - `adk` mode diverging from `deterministic` mode or silently swallowing exceptions.
3. **Claim-to-Evidence & Provenance Audit:** Verify no unsupported clinical, in-vivo, pass-rate, or cost-saving claims exist in `README.md`, `report.md`, `cli.py`, `generate_visualizations.py`, or `package_share.py`.
4. **Report Format:**
   - **Review Tier:** `INTERNAL REVIEW` (and whether `EXTERNAL REVIEW [Sanitized]` is recommended at milestone boundary: `INTERNAL_ONLY` | `EXTERNAL_ELIGIBLE_REDACTED`)
   - **Findings:** Classified as `P0` (Critical/Scientific-Safety/Correctness), `P1` (Major/Contract/Parity), or `P2` (Minor/Docs/Tests), each with exact `file:line`, observed evidence, and expected fix.
   - **Redaction Check:** `PASS (zero secrets/proprietary structures/PII/local paths)` or `BLOCKED (reason)`.
   - **Verdict:** `APPROVE` or `REQUEST_CHANGES`.
