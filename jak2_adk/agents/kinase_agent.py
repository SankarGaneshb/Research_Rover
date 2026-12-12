"""Target Potency & Selectivity Agent for the JAK family."""

from typing import Any, Optional, Tuple
from ..config import DEFAULT_TPP, TargetProductProfile
from ..models import CandidateInput, SelectivityMetrics
from ..tools.selectivity_tools import evaluate_selectivity_ratios


class KinaseAgent:
    """Agent responsible for Tier 2: JAK2 enzymatic/cellular potency and isoform selectivity."""

    NAME = "Kinase_Potency_Selectivity_Specialist"
    ROLE = "JAK Kinome Potency and Isoform Selectivity Specialist"

    def __init__(self, tpp: TargetProductProfile = DEFAULT_TPP):
        self.tpp = tpp
        self.instructions = (
            "You are an expert kinase medicinal chemist and structural biologist specializing in Janus kinases (JAK1, JAK2, JAK3, TYK2). "
            f"Your mission is to evaluate target engagement for JAK2 (IC50 <= {tpp.jak2_enzymatic_ideal_max_nm} nM ideal, "
            f"<= {tpp.jak2_enzymatic_acceptable_max_nm} nM acceptable; cellular pSTAT5 <= {tpp.jak2_cellular_pstat5_ideal_max_nm} nM ideal, "
            f"<= {tpp.jak2_cellular_pstat5_acceptable_max_nm} nM acceptable) "
            f"and enforce isoform selectivity windows (>= {tpp.selectivity_jak1_fold_min}x over JAK1, "
            f">= {tpp.selectivity_jak3_fold_min}x over JAK3, >= {tpp.selectivity_tyk2_fold_min}x over TYK2). "
            "Identify risks of immunosuppression caused by poor selectivity against JAK1/JAK3."
        )

    def analyze(self, candidate: CandidateInput) -> Tuple[SelectivityMetrics, str]:
        """Perform deterministic selectivity calculation and scientific reasoning."""
        metrics = evaluate_selectivity_ratios(
            jak2_ic50_nm=candidate.jak2_ic50_nm,
            jak1_ic50_nm=candidate.jak1_ic50_nm,
            jak3_ic50_nm=candidate.jak3_ic50_nm,
            tyk2_ic50_nm=candidate.tyk2_ic50_nm,
            tpp=self.tpp,
        )

        jak2_str = f"{candidate.jak2_ic50_nm:.1f} nM" if candidate.jak2_ic50_nm is not None else "MISSING"
        pstat5_str = (
            f"{candidate.cellular_pstat5_ic50_nm:.1f} nM"
            if candidate.cellular_pstat5_ic50_nm is not None
            else "MISSING"
        )

        reasoning_lines = [
            f"[{self.NAME}] Evaluation for candidate {candidate.candidate_id}:",
            f"- JAK2 Enzymatic IC50: {jak2_str} (Target <= {self.tpp.jak2_enzymatic_acceptable_max_nm} nM)",
            f"- Cellular pSTAT5 IC50: {pstat5_str} (Target <= {self.tpp.jak2_cellular_pstat5_acceptable_max_nm} nM)",
            f"- Isoform Selectivity Folds: {metrics.selectivity_summary}",
        ]

        if metrics.insufficient_data or candidate.cellular_pstat5_ic50_nm is None:
            reasoning_lines.append("  ⚠️ INSUFFICIENT_DATA: Missing potency or isoform selectivity measurements.")
        else:
            assert candidate.jak2_ic50_nm is not None
            assert candidate.cellular_pstat5_ic50_nm is not None
            if candidate.jak2_ic50_nm > self.tpp.jak2_enzymatic_acceptable_max_nm:
                reasoning_lines.append(
                    f"  ❌ POTENCY FAILURE: Biochemical potency of {candidate.jak2_ic50_nm:.1f} nM fails target threshold."
                )
            elif candidate.cellular_pstat5_ic50_nm > self.tpp.jak2_cellular_pstat5_acceptable_max_nm:
                reasoning_lines.append(
                    f"  ⚠️ CELLULAR ENGAGEMENT WARNING: Weak translation to cellular pSTAT5 inhibition ({candidate.cellular_pstat5_ic50_nm:.1f} nM)."
                )

            if not metrics.passes_selectivity_gate:
                reasoning_lines.append(
                    "  ❌ SELECTIVITY GATE FAILED: Inadequate margin against off-target JAK isoforms; risk of pan-JAK immunosuppression."
                )
            else:
                reasoning_lines.append(
                    "  ✅ SELECTIVITY GATE PASSED: Clean selectivity window sparing JAK1, JAK3, and TYK2."
                )

        return metrics, "\n".join(reasoning_lines)

    def create_adk_agent(self, model: str = "gemini-2.5-flash") -> Optional[Any]:
        """Instantiate a Google ADK Agent object."""
        try:
            from google.adk.agents import Agent
            return Agent(
                name=self.NAME,
                model=model,
                instruction=self.instructions,
                tools=[evaluate_selectivity_ratios],
            )
        except (ImportError, Exception):
            return None
