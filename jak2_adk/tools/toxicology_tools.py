"""ADMET & Hepatotoxicity / DILI risk evaluation tools."""

import math
from typing import List, Optional
from ..config import DEFAULT_TPP, TargetProductProfile
from ..models import ToxicologyEvaluation


def screen_toxicology_alerts(
    clogp: Optional[float],
    hlm_half_life_min: Optional[float],
    cyp3a4_ic50_um: Optional[float],
    cyp2d6_ic50_um: Optional[float],
    cyp2c9_ic50_um: Optional[float],
    herg_ic50_um: Optional[float],
    reactive_metabolite_risk: bool,
    hepatotoxicity_alert: bool,
    pains_alert: bool,
    tpp: TargetProductProfile = DEFAULT_TPP,
) -> ToxicologyEvaluation:
    """Screen for in vitro ADMET liabilities, structural alerts, and DILI risk factors."""
    liabilities: List[str] = []
    missing_fields: List[str] = []

    if clogp is not None and not math.isfinite(clogp):
        raise ValueError("clogp must be finite")
    for fname, val in [
        ("hlm_half_life_min", hlm_half_life_min),
        ("cyp3a4_ic50_um", cyp3a4_ic50_um),
        ("cyp2d6_ic50_um", cyp2d6_ic50_um),
        ("cyp2c9_ic50_um", cyp2c9_ic50_um),
        ("herg_ic50_um", herg_ic50_um),
    ]:
        if val is not None and (not math.isfinite(val) or val <= 0):
            raise ValueError(f"{fname} must be finite and positive")

    # Rule of Two risk (cLogP > ideal max is a known cofactor for dose-dependent DILI)
    rule_of_two: Optional[bool] = None
    if clogp is None:
        missing_fields.append("clogp")
    else:
        rule_of_two = clogp > tpp.clogp_ideal_max
        if rule_of_two:
            liabilities.append(f"Rule-of-Two DILI Risk: cLogP {clogp:.2f} > {tpp.clogp_ideal_max}")

    if reactive_metabolite_risk:
        liabilities.append("Reactive Metabolite Alert: Glutathione (GSH) adduct risk detected")

    if hepatotoxicity_alert:
        liabilities.append("Structural DILI Alert: Core scaffold flags HepG2 cytotoxicity risk")

    if pains_alert:
        liabilities.append(
            "PAINS Structural Alert (in silico motif): Pan-Assay Interference motif flagged; "
            "requires orthogonal assay confirmation"
        )

    # CYP inhibition check
    cyp_clean: Optional[bool] = True
    cyp_pairs = [("CYP3A4", cyp3a4_ic50_um), ("CYP2D6", cyp2d6_ic50_um), ("CYP2C9", cyp2c9_ic50_um)]
    if any(val is None for _, val in cyp_pairs):
        cyp_clean = None
        for cyp_name, val in cyp_pairs:
            if val is None:
                missing_fields.append(cyp_name)
    else:
        for cyp_name, val in cyp_pairs:
            assert val is not None
            if val < tpp.cyp_inhibition_ic50_min_um:
                cyp_clean = False
                liabilities.append(f"{cyp_name} Liability: IC50 {val:.1f} µM < {tpp.cyp_inhibition_ic50_min_um} µM")

    # Metabolic stability check
    stability_ok: Optional[bool] = None
    if hlm_half_life_min is None:
        missing_fields.append("hlm_half_life_min")
    else:
        stability_ok = hlm_half_life_min >= tpp.hlm_half_life_acceptable_min_min
        if not stability_ok:
            liabilities.append(
                f"Metabolic Clearance Liability: HLM T1/2 {hlm_half_life_min:.1f} min < {tpp.hlm_half_life_acceptable_min_min} min"
            )

    # hERG liability check
    herg_clean: Optional[bool] = None
    if herg_ic50_um is None:
        missing_fields.append("herg_ic50_um")
    else:
        herg_clean = herg_ic50_um >= tpp.herg_ic50_min_um
        if not herg_clean:
            liabilities.append(f"hERG Cardiotoxicity Alert: IC50 {herg_ic50_um:.1f} µM < {tpp.herg_ic50_min_um} µM")

    insufficient_data = len(missing_fields) > 0

    # Overall DILI risk categorization
    if hepatotoxicity_alert or reactive_metabolite_risk or (rule_of_two is True and cyp_clean is False):
        dili_level = "HIGH"
    elif insufficient_data:
        dili_level = "INSUFFICIENT_DATA"
    elif rule_of_two or (cyp_clean is False) or (stability_ok is False):
        dili_level = "MODERATE"
    else:
        dili_level = "LOW"

    return ToxicologyEvaluation(
        dili_risk_level=dili_level,
        rule_of_two_risk=rule_of_two,
        reactive_metabolites=reactive_metabolite_risk,
        cyp_inhibition_clean=cyp_clean,
        herg_clean=herg_clean,
        metabolic_stability_ok=stability_ok,
        pains_structural_alert=pains_alert,
        identified_liabilities=liabilities,
        insufficient_data=insufficient_data,
    )
