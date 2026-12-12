"""Binding efficiency calculators: LipE, LE, and BEI."""

import math
from typing import Optional
from ..config import DEFAULT_TPP, TargetProductProfile
from ..models import EfficiencyMetrics


def calculate_efficiency_metrics(
    jak2_ic50_nm: Optional[float],
    clogp: Optional[float],
    heavy_atom_count: Optional[int],
    mw: Optional[float],
    tpp: TargetProductProfile = DEFAULT_TPP,
) -> EfficiencyMetrics:
    """Calculate pIC50, LipE, LE, and BEI for a kinase inhibitor candidate.

    Formulae:
    - pIC50 = 9 - log10(IC50 in nM)
    - LipE = pIC50 - clogP
    - LE = 1.37 * pIC50 / HAC (kcal/mol/heavy atom)
    - BEI = pIC50 / (MW in kDa)
    """
    if jak2_ic50_nm is None or clogp is None or heavy_atom_count is None or mw is None:
        return EfficiencyMetrics(insufficient_data=True, passes_efficiency_gate=False)

    if not math.isfinite(jak2_ic50_nm) or jak2_ic50_nm <= 0:
        raise ValueError("jak2_ic50_nm must be finite and positive")
    if not math.isfinite(clogp):
        raise ValueError("clogp must be finite")
    if heavy_atom_count <= 0:
        raise ValueError("heavy_atom_count must be positive")
    if not math.isfinite(mw) or mw <= 0:
        raise ValueError("mw must be finite and positive")

    pic50 = 9.0 - math.log10(jak2_ic50_nm)
    lipe = pic50 - clogp
    le = (1.37 * pic50) / heavy_atom_count
    bei = pic50 / (mw / 1000.0)

    passes = (lipe >= tpp.lipe_acceptable_min) and (le >= tpp.le_acceptable_min)

    return EfficiencyMetrics(
        pic50_jak2=round(pic50, 2),
        lipe=round(lipe, 2),
        le=round(le, 3),
        bei=round(bei, 2),
        passes_efficiency_gate=passes,
        insufficient_data=False,
    )
