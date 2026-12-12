"""Pydantic data models for candidate input and multi-agent evaluation output."""

import math
from enum import Enum
from typing import Dict, List, Optional
from pydantic import BaseModel, Field, field_validator, model_validator


class DecisionVerdict(str, Enum):
    ADVANCE = "ADVANCE_TO_IN_VIVO"
    HOLD = "HOLD_FOR_OPTIMIZATION"
    REJECT = "REJECT_CRITICAL_LIABILITY"


class EvidenceStatus(str, Enum):
    MEASURED = "measured"
    PREDICTED = "predicted"
    CURATED = "curated"
    ASSUMED = "assumed"
    ILLUSTRATIVE = "illustrative"
    MISSING = "missing"


class MeasurementProvenance(BaseModel):
    """Evidence provenance metadata for a decision-driving input."""

    source_id: str = Field(..., min_length=1, description="Dataset, ELN, or publication identifier")
    assay_protocol: str = Field(..., min_length=1, description="Assay or calculation protocol")
    units: str = Field(..., min_length=1, description="Measurement units")
    conditions: Optional[str] = Field(None, description="Assay conditions (e.g., ATP concentration, pH, cell line)")
    measurement_date: Optional[str] = Field(None, description="ISO date of measurement or curation")
    replicate_count: Optional[int] = Field(None, ge=1, description="Number of independent replicates")
    status: EvidenceStatus = Field(..., description="Evidence classification")
    uncertainty_range: Optional[str] = Field(None, description="Replicate spread, SD, or 95% CI")

    @field_validator("replicate_count", mode="before")
    @classmethod
    def _reject_bool_replicate(cls, value):
        if isinstance(value, bool):
            raise ValueError("replicate_count must be an integer >= 1, not bool")
        return value

    @field_validator("source_id", "assay_protocol", "units")
    @classmethod
    def _non_empty_text(cls, value: str, info) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError(f"{info.field_name} must be non-empty")
        return stripped


class GateCheckResult(BaseModel):
    """Structured record for a single TPP gate or safety veto evaluation."""

    gate_name: str
    status: str  # "PASS", "HOLD", "REJECT", "INSUFFICIENT_DATA"
    observed_value: Optional[str] = None
    unit: Optional[str] = None
    threshold: Optional[str] = None
    rationale: str


CRITICAL_INPUT_FIELDS = (
    "mw",
    "clogp",
    "tpsa",
    "hbd",
    "hba",
    "rot_bonds",
    "heavy_atom_count",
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
)


class CandidateInput(BaseModel):
    """Input representation of a kinase inhibitor candidate."""

    candidate_id: str = Field(..., description="Unique candidate identifier")
    smiles: Optional[str] = Field(None, description="Simplified molecular representation or scaffold identifier")

    # Physicochemical properties (required keys; explicit None marks missing critical data -> HOLD)
    mw: Optional[float] = Field(..., description="Molecular weight (g/mol)")
    clogp: Optional[float] = Field(..., description="Calculated logP / lipophilicity")
    tpsa: Optional[float] = Field(..., description="Topological polar surface area (Å²)")
    hbd: Optional[int] = Field(..., description="Hydrogen bond donors count")
    hba: Optional[int] = Field(..., description="Hydrogen bond acceptors count")
    rot_bonds: Optional[int] = Field(..., description="Number of rotatable bonds")
    heavy_atom_count: Optional[int] = Field(..., description="Number of non-hydrogen atoms")

    # Biochemical Potency (nM)
    jak2_ic50_nm: Optional[float] = Field(..., description="Biochemical JAK2 enzymatic IC50 (nM)")
    jak1_ic50_nm: Optional[float] = Field(..., description="Biochemical JAK1 enzymatic IC50 (nM)")
    jak3_ic50_nm: Optional[float] = Field(..., description="Biochemical JAK3 enzymatic IC50 (nM)")
    tyk2_ic50_nm: Optional[float] = Field(..., description="Biochemical TYK2 enzymatic IC50 (nM)")
    cellular_pstat5_ic50_nm: Optional[float] = Field(..., description="Cellular target engagement pSTAT5 IC50 (nM)")

    # In Vitro ADMET & Safety Readouts
    hlm_half_life_min: Optional[float] = Field(..., description="Human Liver Microsomal half-life (min)")
    solubility_ug_ml: Optional[float] = Field(..., description="Thermodynamic aqueous solubility at pH 6.5 (µg/mL)")
    cyp3a4_ic50_um: Optional[float] = Field(..., description="CYP3A4 inhibition IC50 (µM)")
    cyp2d6_ic50_um: Optional[float] = Field(..., description="CYP2D6 inhibition IC50 (µM)")
    cyp2c9_ic50_um: Optional[float] = Field(..., description="CYP2C9 inhibition IC50 (µM)")
    herg_ic50_um: Optional[float] = Field(..., description="hERG patch clamp IC50 (µM)")

    # Alerts / flags
    reactive_metabolite_risk: bool = Field(False, description="Flag for reactive metabolite formation (e.g. GSH trapping alert)")
    hepatotoxicity_alert: bool = Field(False, description="Flag for structural DILI liability or HepG2 cytotoxicity alert")
    pains_alert: bool = Field(False, description="Flag for Pan-Assay Interference (PAINS) motif")

    # Scientific Evidence Provenance
    is_illustrative: bool = Field(False, description="True if candidate uses synthetic/demo data")
    dataset_version: Optional[str] = Field(None, description="Source dataset or release version")
    provenance: Dict[str, MeasurementProvenance] = Field(
        default_factory=dict,
        description="Per-field provenance metadata keyed by CandidateInput field name",
    )

    @field_validator(*CRITICAL_INPUT_FIELDS, mode="before")
    @classmethod
    def _reject_bool_numeric_inputs(cls, value, info):
        if isinstance(value, bool):
            raise ValueError(f"{info.field_name} must be a number, not bool")
        return value

    @field_validator("candidate_id")
    @classmethod
    def _validate_candidate_id(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("candidate_id must be a non-empty string")
        return stripped

    @field_validator(
        "mw",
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
    )
    @classmethod
    def _validate_positive_finite(cls, value: Optional[float], info) -> Optional[float]:
        if value is None:
            return None
        if isinstance(value, bool) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"{info.field_name} must be finite and > 0, got {value}")
        return float(value)

    @field_validator("clogp")
    @classmethod
    def _validate_clogp_finite(cls, value: Optional[float]) -> Optional[float]:
        if value is None:
            return None
        if isinstance(value, bool) or not math.isfinite(value):
            raise ValueError(f"clogp must be finite, got {value}")
        return float(value)

    @field_validator("tpsa")
    @classmethod
    def _validate_tpsa_non_negative(cls, value: Optional[float]) -> Optional[float]:
        if value is None:
            return None
        if isinstance(value, bool) or not math.isfinite(value) or value < 0:
            raise ValueError(f"tpsa must be finite and >= 0, got {value}")
        return float(value)

    @field_validator("hbd", "hba", "rot_bonds")
    @classmethod
    def _validate_non_negative_int(cls, value: Optional[int], info) -> Optional[int]:
        if value is None:
            return None
        if isinstance(value, bool) or value < 0:
            raise ValueError(f"{info.field_name} must be a non-negative integer, got {value}")
        return int(value)

    @field_validator("heavy_atom_count")
    @classmethod
    def _validate_positive_int(cls, value: Optional[int]) -> Optional[int]:
        if value is None:
            return None
        if isinstance(value, bool) or value <= 0:
            raise ValueError(f"heavy_atom_count must be a positive integer, got {value}")
        return int(value)

    @model_validator(mode="after")
    def _validate_chemical_consistency(self) -> "CandidateInput":
        if self.heavy_atom_count is not None:
            if self.hbd is not None and self.hbd > self.heavy_atom_count:
                raise ValueError(
                    f"Contradictory record: hbd ({self.hbd}) cannot exceed heavy_atom_count ({self.heavy_atom_count})"
                )
            if self.hba is not None and self.hba > self.heavy_atom_count:
                raise ValueError(
                    f"Contradictory record: hba ({self.hba}) cannot exceed heavy_atom_count ({self.heavy_atom_count})"
                )
        if self.tpsa is not None and self.tpsa == 0.0:
            total_polar_counts = (self.hbd or 0) + (self.hba or 0)
            if total_polar_counts > 0:
                raise ValueError(
                    f"Contradictory record: tpsa cannot be 0 when hbd ({self.hbd}) + hba ({self.hba}) > 0"
                )
        return self

    def missing_critical_fields(self) -> List[str]:
        """Return names of critical fields explicitly set to None."""
        return [fname for fname in CRITICAL_INPUT_FIELDS if getattr(self, fname) is None]


class EfficiencyMetrics(BaseModel):
    pic50_jak2: Optional[float] = None
    lipe: Optional[float] = None
    le: Optional[float] = None
    bei: Optional[float] = None
    passes_efficiency_gate: bool = False
    insufficient_data: bool = False


class SelectivityMetrics(BaseModel):
    jak1_fold: Optional[float] = None
    jak3_fold: Optional[float] = None
    tyk2_fold: Optional[float] = None
    passes_selectivity_gate: bool = False
    selectivity_summary: str
    insufficient_data: bool = False


class ToxicologyEvaluation(BaseModel):
    dili_risk_level: str  # "LOW", "MODERATE", "HIGH", "INSUFFICIENT_DATA"
    rule_of_two_risk: Optional[bool] = None
    reactive_metabolites: bool
    cyp_inhibition_clean: Optional[bool] = None
    herg_clean: Optional[bool] = None
    metabolic_stability_ok: Optional[bool] = None
    pains_structural_alert: bool = False
    identified_liabilities: List[str] = Field(default_factory=list)
    insufficient_data: bool = False


class MPOScores(BaseModel):
    potency_score: float = Field(..., ge=0.0, le=1.0)
    selectivity_score: float = Field(..., ge=0.0, le=1.0)
    safety_dili_score: float = Field(..., ge=0.0, le=1.0)
    physchem_score: float = Field(..., ge=0.0, le=1.0)
    developability_score: float = Field(..., ge=0.0, le=1.0)
    composite_mpo: float = Field(..., ge=0.0, le=1.0)


class CandidateEvaluationReport(BaseModel):
    candidate_id: str
    verdict: DecisionVerdict
    composite_mpo: float
    efficiency: EfficiencyMetrics
    selectivity: SelectivityMetrics
    toxicology: ToxicologyEvaluation
    mpo_scores: MPOScores
    gate_failures: List[str] = Field(default_factory=list)
    gate_checks: List[GateCheckResult] = Field(default_factory=list)
    missing_critical_inputs: List[str] = Field(default_factory=list)
    is_illustrative: bool = False
    evidence_coverage: str = "unverified"
    provenance_summary: Dict[str, str] = Field(default_factory=dict)
    dataset_version: Optional[str] = None
    tpp_version: str = "1.1.0"
    software_version: str = "0.1.0"
    run_timestamp: str = ""
    execution_mode: str = "deterministic"
    agent_reasoning: Dict[str, str] = Field(default_factory=dict)


class ADKReadinessReport(BaseModel):
    """Granular diagnostics for Google ADK import, construction, tools, and execution."""

    import_ok: bool = False
    construction_ok: bool = False
    tools_registered_ok: bool = False
    execution_ready: bool = False
    live_llm_configured: bool = False
    workflow_name: Optional[str] = None
    registered_tools: List[str] = Field(default_factory=list)
    diagnostics: List[str] = Field(default_factory=list)
