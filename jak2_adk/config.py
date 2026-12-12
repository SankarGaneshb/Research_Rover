"""Target Product Profile (TPP) configuration and screening cascade thresholds for JAK2."""

import math
from dataclasses import dataclass, field
from typing import Dict


REQUIRED_PILLAR_KEYS = frozenset({
    "potency",
    "selectivity",
    "safety_dili",
    "physchem",
    "developability",
})

# Explicit classification of every TPP parameter:
# - hard_gate: violations trigger REJECT or HOLD regardless of composite MPO
# - soft_desirability: contributes to continuous MPO pillar scoring
# - informational: recorded for context without gating
TPP_FIELD_CLASSIFICATION: Dict[str, str] = {
    "clogp_ideal_max": "soft_desirability",
    "clogp_acceptable_max": "hard_gate",
    "mw_ideal_max": "soft_desirability",
    "mw_acceptable_max": "hard_gate",
    "tpsa_min": "hard_gate",
    "tpsa_max": "hard_gate",
    "hbd_max": "hard_gate",
    "hba_max": "hard_gate",
    "rot_bonds_max": "hard_gate",
    "lipe_ideal_min": "soft_desirability",
    "lipe_acceptable_min": "hard_gate",
    "le_ideal_min": "soft_desirability",
    "le_acceptable_min": "hard_gate",
    "jak2_enzymatic_ideal_max_nm": "soft_desirability",
    "jak2_enzymatic_acceptable_max_nm": "hard_gate",
    "jak2_cellular_pstat5_ideal_max_nm": "soft_desirability",
    "jak2_cellular_pstat5_acceptable_max_nm": "hard_gate",
    "selectivity_jak1_fold_min": "hard_gate",
    "selectivity_jak3_fold_min": "hard_gate",
    "selectivity_tyk2_fold_min": "hard_gate",
    "hlm_half_life_ideal_min_min": "soft_desirability",
    "hlm_half_life_acceptable_min_min": "hard_gate",
    "cyp_inhibition_ic50_min_um": "hard_gate",
    "herg_ic50_min_um": "hard_gate",
    "solubility_ideal_min_ug_ml": "soft_desirability",
    "solubility_acceptable_min_ug_ml": "hard_gate",
    "mpo_advance_threshold": "hard_gate",
    "mpo_hold_threshold": "hard_gate",
}


@dataclass(frozen=True)
class TargetProductProfile:
    """Target Product Profile (TPP) criteria and threshold limits."""

    tpp_version: str = "1.1.0"

    # Physicochemical Boundaries
    clogp_ideal_max: float = 3.0
    clogp_acceptable_max: float = 3.5
    mw_ideal_max: float = 450.0
    mw_acceptable_max: float = 500.0
    tpsa_min: float = 60.0
    tpsa_max: float = 120.0
    hbd_max: int = 3
    hba_max: int = 7
    rot_bonds_max: int = 7

    # Efficiency Targets
    lipe_ideal_min: float = 5.5
    lipe_acceptable_min: float = 4.5
    le_ideal_min: float = 0.38
    le_acceptable_min: float = 0.32

    # Potency Targets (nM)
    jak2_enzymatic_ideal_max_nm: float = 10.0
    jak2_enzymatic_acceptable_max_nm: float = 50.0
    jak2_cellular_pstat5_ideal_max_nm: float = 100.0
    jak2_cellular_pstat5_acceptable_max_nm: float = 250.0

    # Isoform Selectivity (fold-window over JAK2)
    selectivity_jak1_fold_min: float = 30.0
    selectivity_jak3_fold_min: float = 50.0
    selectivity_tyk2_fold_min: float = 10.0

    # In Vitro ADMET & Safety
    hlm_half_life_ideal_min_min: float = 60.0
    hlm_half_life_acceptable_min_min: float = 30.0
    cyp_inhibition_ic50_min_um: float = 10.0
    herg_ic50_min_um: float = 10.0
    solubility_ideal_min_ug_ml: float = 50.0
    solubility_acceptable_min_ug_ml: float = 20.0

    # MPO Weightings across 5 pillars
    weights: Dict[str, float] = field(default_factory=lambda: {
        "potency": 0.35,
        "selectivity": 0.20,
        "safety_dili": 0.25,
        "physchem": 0.10,
        "developability": 0.10,
    })

    # Decision Gate Thresholds
    mpo_advance_threshold: float = 0.75
    mpo_hold_threshold: float = 0.50

    def __post_init__(self) -> None:
        numeric_fields = [
            "clogp_ideal_max", "clogp_acceptable_max",
            "mw_ideal_max", "mw_acceptable_max",
            "tpsa_min", "tpsa_max",
            "lipe_ideal_min", "lipe_acceptable_min",
            "le_ideal_min", "le_acceptable_min",
            "jak2_enzymatic_ideal_max_nm", "jak2_enzymatic_acceptable_max_nm",
            "jak2_cellular_pstat5_ideal_max_nm", "jak2_cellular_pstat5_acceptable_max_nm",
            "selectivity_jak1_fold_min", "selectivity_jak3_fold_min", "selectivity_tyk2_fold_min",
            "hlm_half_life_ideal_min_min", "hlm_half_life_acceptable_min_min",
            "cyp_inhibition_ic50_min_um", "herg_ic50_min_um",
            "solubility_ideal_min_ug_ml", "solubility_acceptable_min_ug_ml",
            "mpo_advance_threshold", "mpo_hold_threshold",
        ]
        for fname in numeric_fields:
            val = getattr(self, fname)
            if isinstance(val, bool) or not math.isfinite(val):
                raise ValueError(f"TPP field '{fname}' must be a finite number (not bool), got {val}")

        # Ordering & positivity checks
        if self.clogp_ideal_max > self.clogp_acceptable_max:
            raise ValueError("clogp_ideal_max must be <= clogp_acceptable_max")
        if self.mw_ideal_max <= 0 or self.mw_ideal_max > self.mw_acceptable_max:
            raise ValueError("mw_ideal_max must be > 0 and <= mw_acceptable_max")
        if self.tpsa_min < 0 or self.tpsa_min > self.tpsa_max:
            raise ValueError("tpsa_min must be >= 0 and <= tpsa_max")
        for count_name in ("hbd_max", "hba_max", "rot_bonds_max"):
            count_val = getattr(self, count_name)
            if isinstance(count_val, bool) or count_val < 0:
                raise ValueError(f"{count_name} must be a non-negative integer (not bool)")
        if self.lipe_ideal_min < self.lipe_acceptable_min:
            raise ValueError("lipe_ideal_min must be >= lipe_acceptable_min")
        if self.le_ideal_min < self.le_acceptable_min:
            raise ValueError("le_ideal_min must be >= le_acceptable_min")
        if self.jak2_enzymatic_ideal_max_nm <= 0 or self.jak2_enzymatic_ideal_max_nm > self.jak2_enzymatic_acceptable_max_nm:
            raise ValueError("jak2_enzymatic_ideal_max_nm must be > 0 and <= jak2_enzymatic_acceptable_max_nm")
        if self.jak2_cellular_pstat5_ideal_max_nm <= 0 or self.jak2_cellular_pstat5_ideal_max_nm > self.jak2_cellular_pstat5_acceptable_max_nm:
            raise ValueError("jak2_cellular_pstat5_ideal_max_nm must be > 0 and <= jak2_cellular_pstat5_acceptable_max_nm")
        if self.selectivity_jak1_fold_min < 1.0 or self.selectivity_jak3_fold_min < 1.0 or self.selectivity_tyk2_fold_min < 1.0:
            raise ValueError("Selectivity fold minimums must be >= 1.0")
        if self.hlm_half_life_acceptable_min_min <= 0 or self.hlm_half_life_acceptable_min_min > self.hlm_half_life_ideal_min_min:
            raise ValueError("hlm_half_life_acceptable_min_min must be > 0 and <= hlm_half_life_ideal_min_min")
        if self.cyp_inhibition_ic50_min_um <= 0 or self.herg_ic50_min_um <= 0:
            raise ValueError("cyp_inhibition_ic50_min_um and herg_ic50_min_um must be positive")
        if self.solubility_acceptable_min_ug_ml <= 0 or self.solubility_acceptable_min_ug_ml > self.solubility_ideal_min_ug_ml:
            raise ValueError("solubility_acceptable_min_ug_ml must be > 0 and <= solubility_ideal_min_ug_ml")
        if not (0.0 <= self.mpo_hold_threshold <= self.mpo_advance_threshold <= 1.0):
            raise ValueError("MPO thresholds must satisfy 0.0 <= mpo_hold_threshold <= mpo_advance_threshold <= 1.0")

        # Pillar weight validation
        if set(self.weights.keys()) != REQUIRED_PILLAR_KEYS:
            raise ValueError(f"TPP weights must contain exact keys {sorted(REQUIRED_PILLAR_KEYS)}")
        for key, weight in self.weights.items():
            if isinstance(weight, bool) or not math.isfinite(weight) or weight < 0.0:
                raise ValueError(f"TPP weight '{key}' must be finite and non-negative (not bool), got {weight}")
        total_weight = sum(self.weights.values())
        if not math.isclose(total_weight, 1.0, abs_tol=1e-6):
            raise ValueError(f"TPP weights must sum to 1.0, got {total_weight}")

    def weight_pct(self, pillar: str) -> int:
        """Return integer percentage weight for a pillar."""
        return round(self.weights[pillar] * 100)


# Global default instance
DEFAULT_TPP = TargetProductProfile()
