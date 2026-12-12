"""Multi-Parameter Optimization (MPO) scoring engine using continuous desirability functions."""

from typing import List, Optional, Tuple
from ..config import DEFAULT_TPP, TargetProductProfile
from ..models import (
    CRITICAL_INPUT_FIELDS,
    CandidateInput,
    DecisionVerdict,
    EfficiencyMetrics,
    EvidenceStatus,
    GateCheckResult,
    MPOScores,
    SelectivityMetrics,
    ToxicologyEvaluation,
)

EXPERIMENTAL_ASSAY_FIELDS = frozenset({
    "jak2_ic50_nm",
    "jak1_ic50_nm",
    "jak3_ic50_nm",
    "tyk2_ic50_nm",
    "cellular_pstat5_ic50_nm",
    "hlm_half_life_min",
    "solubility_ug_ml",
    "cyp3a4_ic50_um",
    "cyp2d6_ic50_um",
    "cyp2c9_ic50_um",
    "herg_ic50_um",
})


def _ramp(val: float, low: float, high: float, reverse: bool = False) -> float:
    """Linear desirability ramp between 0.0 and 1.0."""
    if low == high:
        return (1.0 if val <= low else 0.0) if reverse else (1.0 if val >= high else 0.0)
    if not reverse:
        if val <= low:
            return 0.0
        if val >= high:
            return 1.0
        return (val - low) / (high - low)
    if val >= high:
        return 0.0
    if val <= low:
        return 1.0
    return (high - val) / (high - low)


def _tpsa_desirability(tpsa: float, tpsa_min: float, tpsa_max: float) -> float:
    """Desirability for TPSA: 1.0 inside [tpsa_min, tpsa_max], decaying outside."""
    if tpsa_min <= tpsa <= tpsa_max:
        return 1.0
    margin = 30.0
    if tpsa < tpsa_min:
        return _ramp(tpsa, max(0.0, tpsa_min - margin), tpsa_min, reverse=False)
    return _ramp(tpsa, tpsa_max, tpsa_max + margin, reverse=True)


def _count_desirability(val: int, max_allowed: int) -> float:
    """Desirability for discrete count limits (HBD, HBA, rotatable bonds)."""
    if val <= max_allowed:
        return 1.0
    if val == max_allowed + 1:
        return 0.5
    return 0.0


def evaluate_mpo_and_gates(
    candidate: CandidateInput,
    efficiency: EfficiencyMetrics,
    selectivity: SelectivityMetrics,
    toxicology: ToxicologyEvaluation,
    tpp: TargetProductProfile = DEFAULT_TPP,
) -> Tuple[MPOScores, DecisionVerdict, List[str], List[GateCheckResult]]:
    """Compute pillar scores, composite MPO score, structured gate checks, and final verdict."""
    gate_checks: List[GateCheckResult] = []
    missing_fields = candidate.missing_critical_fields()

    def _record(
        gate_name: str,
        status: str,
        observed_value: Optional[str],
        unit: Optional[str],
        threshold: Optional[str],
        rationale: str,
    ) -> None:
        gate_checks.append(
            GateCheckResult(
                gate_name=gate_name,
                status=status,
                observed_value=observed_value,
                unit=unit,
                threshold=threshold,
                rationale=rationale,
            )
        )

    # 1. Potency Score (JAK2 biochemical + pSTAT5 cellular)
    if candidate.jak2_ic50_nm is not None:
        s_jak2 = _ramp(
            candidate.jak2_ic50_nm,
            tpp.jak2_enzymatic_ideal_max_nm,
            tpp.jak2_enzymatic_acceptable_max_nm,
            reverse=True,
        )
        if candidate.jak2_ic50_nm > tpp.jak2_enzymatic_acceptable_max_nm:
            _record(
                "JAK2 Potency Gate",
                "HOLD",
                f"{candidate.jak2_ic50_nm:.2f}",
                "nM",
                f"<= {tpp.jak2_enzymatic_acceptable_max_nm}",
                f"JAK2 Potency Gate: {candidate.jak2_ic50_nm} nM > {tpp.jak2_enzymatic_acceptable_max_nm} nM limit",
            )
    else:
        s_jak2 = 0.0

    if candidate.cellular_pstat5_ic50_nm is not None:
        s_pstat5 = _ramp(
            candidate.cellular_pstat5_ic50_nm,
            tpp.jak2_cellular_pstat5_ideal_max_nm,
            tpp.jak2_cellular_pstat5_acceptable_max_nm,
            reverse=True,
        )
        if candidate.cellular_pstat5_ic50_nm > tpp.jak2_cellular_pstat5_acceptable_max_nm:
            _record(
                "Cellular pSTAT5 Gate",
                "HOLD",
                f"{candidate.cellular_pstat5_ic50_nm:.2f}",
                "nM",
                f"<= {tpp.jak2_cellular_pstat5_acceptable_max_nm}",
                f"Cellular pSTAT5 Gate: {candidate.cellular_pstat5_ic50_nm} nM > {tpp.jak2_cellular_pstat5_acceptable_max_nm} nM limit",
            )
    else:
        s_pstat5 = 0.0

    potency_score = round(0.5 * s_jak2 + 0.5 * s_pstat5, 3)

    # 2. Selectivity Score
    if (
        selectivity.jak1_fold is not None
        and selectivity.jak3_fold is not None
        and selectivity.tyk2_fold is not None
    ):
        s_jak1 = _ramp(selectivity.jak1_fold, 1.0, tpp.selectivity_jak1_fold_min, reverse=False)
        s_jak3 = _ramp(selectivity.jak3_fold, 1.0, tpp.selectivity_jak3_fold_min, reverse=False)
        s_tyk2 = _ramp(selectivity.tyk2_fold, 1.0, tpp.selectivity_tyk2_fold_min, reverse=False)
        selectivity_score = round(0.4 * s_jak1 + 0.4 * s_jak3 + 0.2 * s_tyk2, 3)
        if not selectivity.passes_selectivity_gate:
            _record(
                "Selectivity Gate",
                "HOLD",
                selectivity.selectivity_summary,
                "fold",
                f"JAK1>={tpp.selectivity_jak1_fold_min}x, JAK3>={tpp.selectivity_jak3_fold_min}x, TYK2>={tpp.selectivity_tyk2_fold_min}x",
                f"Selectivity Gate: Insufficient window ({selectivity.selectivity_summary})",
            )
    else:
        selectivity_score = 0.0

    # 3. Safety & DILI Score + Hard Vetoes
    s_dili = (
        1.0
        if toxicology.dili_risk_level == "LOW"
        else (0.5 if toxicology.dili_risk_level == "MODERATE" else 0.0)
    )
    s_reactive = 0.0 if candidate.reactive_metabolite_risk else 1.0
    s_cyp = 1.0 if toxicology.cyp_inhibition_clean is True else (0.4 if toxicology.cyp_inhibition_clean is False else 0.0)
    s_herg = 1.0 if toxicology.herg_clean is True else (0.2 if toxicology.herg_clean is False else 0.0)
    s_pains = 0.0 if candidate.pains_alert else 1.0
    safety_dili_score = round(
        0.30 * s_dili + 0.25 * s_reactive + 0.20 * s_cyp + 0.15 * s_herg + 0.10 * s_pains,
        3,
    )

    if candidate.reactive_metabolite_risk or candidate.hepatotoxicity_alert:
        _record(
            "Safety Gate (DILI / Reactive)",
            "REJECT",
            f"reactive={candidate.reactive_metabolite_risk}, hepatotoxicity={candidate.hepatotoxicity_alert}",
            "flag",
            "both False",
            "Safety Gate: Severe structural hepatotoxicity or reactive metabolite flag",
        )

    if toxicology.herg_clean is False:
        _record(
            "hERG Cardiotoxicity Veto",
            "REJECT",
            f"{candidate.herg_ic50_um}",
            "µM",
            f">= {tpp.herg_ic50_min_um}",
            f"hERG Veto: IC50 {candidate.herg_ic50_um} µM < {tpp.herg_ic50_min_um} µM minimum safety window",
        )

    if toxicology.cyp_inhibition_clean is False:
        _record(
            "CYP Inhibition Gate",
            "HOLD",
            f"3A4={candidate.cyp3a4_ic50_um}, 2D6={candidate.cyp2d6_ic50_um}, 2C9={candidate.cyp2c9_ic50_um}",
            "µM",
            f">= {tpp.cyp_inhibition_ic50_min_um}",
            f"CYP Inhibition Gate: One or more CYP isoforms < {tpp.cyp_inhibition_ic50_min_um} µM",
        )

    if candidate.pains_alert:
        _record(
            "PAINS Structural Alert Gate",
            "HOLD",
            "True",
            "flag",
            "False",
            "PAINS Alert: In silico assay-interference motif requires orthogonal experimental confirmation",
        )

    # 4. PhysChem & Efficiency Score (all configured TPP physchem limits enforced)
    s_clogp = (
        _ramp(candidate.clogp, tpp.clogp_ideal_max, tpp.clogp_acceptable_max, reverse=True)
        if candidate.clogp is not None
        else 0.0
    )
    s_mw = (
        _ramp(candidate.mw, tpp.mw_ideal_max, tpp.mw_acceptable_max, reverse=True)
        if candidate.mw is not None
        else 0.0
    )
    s_lipe = (
        _ramp(efficiency.lipe, tpp.lipe_acceptable_min, tpp.lipe_ideal_min, reverse=False)
        if efficiency.lipe is not None
        else 0.0
    )
    s_le = (
        _ramp(efficiency.le, tpp.le_acceptable_min, tpp.le_ideal_min, reverse=False)
        if efficiency.le is not None
        else 0.0
    )
    s_tpsa = (
        _tpsa_desirability(candidate.tpsa, tpp.tpsa_min, tpp.tpsa_max)
        if candidate.tpsa is not None
        else 0.0
    )
    s_hbd = _count_desirability(candidate.hbd, tpp.hbd_max) if candidate.hbd is not None else 0.0
    s_hba = _count_desirability(candidate.hba, tpp.hba_max) if candidate.hba is not None else 0.0
    s_rot = _count_desirability(candidate.rot_bonds, tpp.rot_bonds_max) if candidate.rot_bonds is not None else 0.0

    physchem_score = round(
        0.20 * s_clogp
        + 0.15 * s_mw
        + 0.20 * s_lipe
        + 0.15 * s_le
        + 0.15 * s_tpsa
        + 0.05 * s_hbd
        + 0.05 * s_hba
        + 0.05 * s_rot,
        3,
    )

    if candidate.clogp is not None and candidate.clogp > tpp.clogp_acceptable_max:
        _record(
            "Lipophilicity Trap Gate",
            "REJECT",
            f"{candidate.clogp}",
            "cLogP",
            f"<= {tpp.clogp_acceptable_max}",
            f"PhysChem Gate: Lipophilicity trap cLogP {candidate.clogp} > {tpp.clogp_acceptable_max}",
        )
    if candidate.mw is not None and candidate.mw > tpp.mw_acceptable_max:
        _record(
            "Molecular Weight Gate",
            "HOLD",
            f"{candidate.mw}",
            "g/mol",
            f"<= {tpp.mw_acceptable_max}",
            f"PhysChem Gate: MW {candidate.mw} g/mol > {tpp.mw_acceptable_max} g/mol limit",
        )
    if candidate.tpsa is not None and not (tpp.tpsa_min <= candidate.tpsa <= tpp.tpsa_max):
        _record(
            "TPSA Gate",
            "HOLD",
            f"{candidate.tpsa}",
            "Å²",
            f"{tpp.tpsa_min} - {tpp.tpsa_max}",
            f"PhysChem Gate: TPSA {candidate.tpsa} Å² outside [{tpp.tpsa_min}, {tpp.tpsa_max}] Å²",
        )
    if candidate.hbd is not None and candidate.hbd > tpp.hbd_max:
        _record(
            "HBD Gate",
            "HOLD",
            f"{candidate.hbd}",
            "count",
            f"<= {tpp.hbd_max}",
            f"PhysChem Gate: HBD {candidate.hbd} > {tpp.hbd_max} limit",
        )
    if candidate.hba is not None and candidate.hba > tpp.hba_max:
        _record(
            "HBA Gate",
            "HOLD",
            f"{candidate.hba}",
            "count",
            f"<= {tpp.hba_max}",
            f"PhysChem Gate: HBA {candidate.hba} > {tpp.hba_max} limit",
        )
    if candidate.rot_bonds is not None and candidate.rot_bonds > tpp.rot_bonds_max:
        _record(
            "Rotatable Bonds Gate",
            "HOLD",
            f"{candidate.rot_bonds}",
            "count",
            f"<= {tpp.rot_bonds_max}",
            f"PhysChem Gate: Rotatable bonds {candidate.rot_bonds} > {tpp.rot_bonds_max} limit",
        )
    if not efficiency.insufficient_data and not efficiency.passes_efficiency_gate:
        _record(
            "Binding Efficiency Gate",
            "HOLD",
            f"LipE={efficiency.lipe}, LE={efficiency.le}",
            "unitless / kcal/mol/HA",
            f"LipE >= {tpp.lipe_acceptable_min}, LE >= {tpp.le_acceptable_min}",
            f"Efficiency Gate: LipE ({efficiency.lipe}) or LE ({efficiency.le}) below acceptable minimum",
        )

    # 5. Developability Score (Solubility + HLM stability)
    s_sol = (
        _ramp(
            candidate.solubility_ug_ml,
            tpp.solubility_acceptable_min_ug_ml,
            tpp.solubility_ideal_min_ug_ml,
            reverse=False,
        )
        if candidate.solubility_ug_ml is not None
        else 0.0
    )
    s_hlm = (
        _ramp(
            candidate.hlm_half_life_min,
            tpp.hlm_half_life_acceptable_min_min,
            tpp.hlm_half_life_ideal_min_min,
            reverse=False,
        )
        if candidate.hlm_half_life_min is not None
        else 0.0
    )
    developability_score = round(0.5 * s_sol + 0.5 * s_hlm, 3)

    if candidate.solubility_ug_ml is not None and candidate.solubility_ug_ml < tpp.solubility_acceptable_min_ug_ml:
        _record(
            "Aqueous Solubility Gate",
            "HOLD",
            f"{candidate.solubility_ug_ml}",
            "µg/mL",
            f">= {tpp.solubility_acceptable_min_ug_ml}",
            f"Developability Gate: Solubility {candidate.solubility_ug_ml} µg/mL < {tpp.solubility_acceptable_min_ug_ml} µg/mL",
        )
    if candidate.hlm_half_life_min is not None and candidate.hlm_half_life_min < tpp.hlm_half_life_acceptable_min_min:
        _record(
            "Metabolic Stability Gate",
            "HOLD",
            f"{candidate.hlm_half_life_min}",
            "min",
            f">= {tpp.hlm_half_life_acceptable_min_min}",
            f"Developability Gate: HLM T1/2 {candidate.hlm_half_life_min} min < {tpp.hlm_half_life_acceptable_min_min} min",
        )

    # Missing critical inputs -> HOLD / INSUFFICIENT_DATA (never treated as clean)
    if missing_fields:
        _record(
            "Completeness Gate (INSUFFICIENT_DATA)",
            "INSUFFICIENT_DATA",
            f"missing {len(missing_fields)} field(s)",
            "fields",
            "0 missing",
            f"INSUFFICIENT_DATA: Missing critical input(s): {', '.join(missing_fields)}",
        )

    # Scientific Evidence Provenance Gate (Issue #2)
    untraceable_fields = []
    predicted_assay_fields = []
    for fname in CRITICAL_INPUT_FIELDS:
        prov = candidate.provenance.get(fname)
        if prov is None or prov.status in (
            EvidenceStatus.MISSING,
            EvidenceStatus.ILLUSTRATIVE,
            EvidenceStatus.ASSUMED,
        ):
            untraceable_fields.append(fname)
        elif fname in EXPERIMENTAL_ASSAY_FIELDS and prov.status == EvidenceStatus.PREDICTED:
            predicted_assay_fields.append(fname)

    if candidate.is_illustrative:
        _record(
            "Provenance Gate (Illustrative Data)",
            "HOLD",
            "is_illustrative=True",
            "status",
            "measured experimental provenance",
            "INSUFFICIENT_EVIDENCE: Illustrative/synthetic candidate requires experimental confirmation; cannot ADVANCE",
        )
    elif untraceable_fields:
        _record(
            "Provenance Gate (Missing/Untraceable)",
            "HOLD",
            f"{len(untraceable_fields)} untraceable field(s)",
            "fields",
            "100% traced",
            f"INSUFFICIENT_EVIDENCE: Missing or unverified provenance for: {', '.join(untraceable_fields)}",
        )

    if predicted_assay_fields:
        _record(
            "Provenance Gate (Predicted-Only Assays)",
            "HOLD",
            f"{len(predicted_assay_fields)} predicted assay(s)",
            "fields",
            "measured experimental assays",
            f"INSUFFICIENT_EVIDENCE: Predicted-only assay readouts require experimental measurement: {', '.join(predicted_assay_fields)}",
        )

    # Composite MPO
    w = tpp.weights
    composite_mpo = round(
        w["potency"] * potency_score
        + w["selectivity"] * selectivity_score
        + w["safety_dili"] * safety_dili_score
        + w["physchem"] * physchem_score
        + w["developability"] * developability_score,
        3,
    )

    has_reject = any(gc.status == "REJECT" for gc in gate_checks)
    has_insufficient = len(missing_fields) > 0
    has_hold = any(gc.status == "HOLD" for gc in gate_checks)

    # Hard REJECT vetoes always override MPO score; missing data yields HOLD unless hard REJECT triggers
    if has_reject or (not has_insufficient and composite_mpo < tpp.mpo_hold_threshold):
        verdict = DecisionVerdict.REJECT
    elif has_insufficient or has_hold or composite_mpo < tpp.mpo_advance_threshold:
        verdict = DecisionVerdict.HOLD
    else:
        verdict = DecisionVerdict.ADVANCE

    gate_failures = [gc.rationale for gc in gate_checks if gc.status != "PASS"]

    scores = MPOScores(
        potency_score=potency_score,
        selectivity_score=selectivity_score,
        safety_dili_score=safety_dili_score,
        physchem_score=physchem_score,
        developability_score=developability_score,
        composite_mpo=composite_mpo,
    )

    return scores, verdict, gate_failures, gate_checks


def compute_mpo_score(
    candidate: CandidateInput,
    efficiency: EfficiencyMetrics,
    selectivity: SelectivityMetrics,
    toxicology: ToxicologyEvaluation,
    tpp: TargetProductProfile = DEFAULT_TPP,
) -> Tuple[MPOScores, DecisionVerdict, List[str]]:
    """Compute individual pillar scores, composite MPO score, and gate verdict."""
    scores, verdict, gate_failures, _ = evaluate_mpo_and_gates(
        candidate=candidate,
        efficiency=efficiency,
        selectivity=selectivity,
        toxicology=toxicology,
        tpp=tpp,
    )
    return scores, verdict, gate_failures
