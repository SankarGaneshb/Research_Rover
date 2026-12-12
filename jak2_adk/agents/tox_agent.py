"""ADMET & Hepatotoxicity / DILI Safety Agent."""

from typing import Any, Optional, Tuple
from ..config import DEFAULT_TPP, TargetProductProfile
from ..models import CandidateInput, ToxicologyEvaluation
from ..tools.toxicology_tools import screen_toxicology_alerts


class ToxAgent:
    """Agent responsible for Tier 3: In vitro ADMET, hepatotoxicity (DILI), reactive metabolites, and safety alerts."""

    NAME = "ADMET_DILI_Safety_Specialist"
    ROLE = "Toxicology, Metabolic Stability, and Hepatotoxicity Specialist"

    def __init__(self, tpp: TargetProductProfile = DEFAULT_TPP):
        self.tpp = tpp
        self.instructions = (
            "You are an expert drug safety and ADMET toxicologist. "
            "Your mission is to rigorously de-risk kinase inhibitors against drug-induced liver injury (DILI) "
            f"and metabolic liabilities. Evaluate against: Rule-of-Two (cLogP > {tpp.clogp_ideal_max}), "
            "reactive metabolites (GSH adducts), structural hepatotoxicity, PAINS alerts, "
            f"CYP inhibition (3A4, 2D6, 2C9 IC50 >= {tpp.cyp_inhibition_ic50_min_um} µM), "
            f"microsomal stability (HLM T1/2 >= {tpp.hlm_half_life_acceptable_min_min} min), "
            f"and hERG cardiotoxicity (IC50 >= {tpp.herg_ic50_min_um} µM). Enforce strict zero-tolerance for reactive toxicophores and hERG liability."
        )

    def analyze(self, candidate: CandidateInput) -> Tuple[ToxicologyEvaluation, str]:
        """Perform deterministic toxicology screening and safety reasoning."""
        evaluation = screen_toxicology_alerts(
            clogp=candidate.clogp,
            hlm_half_life_min=candidate.hlm_half_life_min,
            cyp3a4_ic50_um=candidate.cyp3a4_ic50_um,
            cyp2d6_ic50_um=candidate.cyp2d6_ic50_um,
            cyp2c9_ic50_um=candidate.cyp2c9_ic50_um,
            herg_ic50_um=candidate.herg_ic50_um,
            reactive_metabolite_risk=candidate.reactive_metabolite_risk,
            hepatotoxicity_alert=candidate.hepatotoxicity_alert,
            pains_alert=candidate.pains_alert,
            tpp=self.tpp,
        )

        hlm_str = f"{candidate.hlm_half_life_min:.1f} min" if candidate.hlm_half_life_min is not None else "MISSING"
        herg_str = f"{candidate.herg_ic50_um:.1f} µM" if candidate.herg_ic50_um is not None else "MISSING"
        cyp_status = (
            "MISSING"
            if evaluation.cyp_inhibition_clean is None
            else ("Clean" if evaluation.cyp_inhibition_clean else "FLAGGED")
        )
        herg_status = (
            "MISSING"
            if evaluation.herg_clean is None
            else ("Clean" if evaluation.herg_clean else "FLAGGED")
        )

        reasoning_lines = [
            f"[{self.NAME}] Safety evaluation for candidate {candidate.candidate_id}:",
            f"- DILI Risk Tier: {evaluation.dili_risk_level}",
            f"- Metabolic Stability: HLM T1/2 {hlm_str} (Target >= {self.tpp.hlm_half_life_acceptable_min_min} min)",
            f"- CYP Inhibition Status: {cyp_status}",
            f"- hERG Status: {herg_status} (IC50 {herg_str})",
        ]

        if evaluation.identified_liabilities:
            reasoning_lines.append("  ⚠️ IDENTIFIED SAFETY LIABILITIES:")
            for liability in evaluation.identified_liabilities:
                reasoning_lines.append(f"    * {liability}")
        elif evaluation.insufficient_data:
            reasoning_lines.append("  ⚠️ INSUFFICIENT_DATA: Missing ADMET/safety measurements; cannot clear safety gate.")
        else:
            reasoning_lines.append("  ✅ SAFETY PROFILE CLEAN: No critical structural or metabolic flags.")

        return evaluation, "\n".join(reasoning_lines)

    def create_adk_agent(self, model: str = "gemini-2.5-flash") -> Optional[Any]:
        """Instantiate a Google ADK Agent object."""
        try:
            from google.adk.agents import Agent
            return Agent(
                name=self.NAME,
                model=model,
                instruction=self.instructions,
                tools=[screen_toxicology_alerts],
            )
        except (ImportError, Exception):
            return None
