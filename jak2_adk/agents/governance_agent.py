"""Decision Gate & Multi-Parameter Optimization (MPO) Governance Agent."""

from datetime import datetime, timezone
from typing import Any, Dict, Optional
from ..config import DEFAULT_TPP, TargetProductProfile
from ..models import (
    CRITICAL_INPUT_FIELDS,
    CandidateEvaluationReport,
    CandidateInput,
    EfficiencyMetrics,
    EvidenceStatus,
    SelectivityMetrics,
    ToxicologyEvaluation,
)
from ..tools.mpo_tools import evaluate_mpo_and_gates


class GovernanceAgent:
    """Agent responsible for Tier 4: MPO Desirability synthesis and Go/No-Go Decision Gate Governance."""

    NAME = "MPO_Governance_Decision_Specialist"
    ROLE = "Portfolio Governance and Decision Gate Lead"

    def __init__(self, tpp: TargetProductProfile = DEFAULT_TPP):
        self.tpp = tpp
        self.instructions = (
            "You are the project director and portfolio governance lead for the JAK2 medicinal chemistry campaign. "
            "Your mission is to weigh multi-parameter optimization (MPO) desirability across: "
            f"Potency ({tpp.weight_pct('potency')}%), Selectivity ({tpp.weight_pct('selectivity')}%), "
            f"Safety/DILI ({tpp.weight_pct('safety_dili')}%), PhysChem ({tpp.weight_pct('physchem')}%), "
            f"and Developability ({tpp.weight_pct('developability')}%). "
            f"Enforce strict decision gates: Advance only compounds with MPO >= {tpp.mpo_advance_threshold} and zero gate/provenance failures. "
            "Reject compounds with severe reactive/DILI liabilities, hERG veto, or lipophilicity traps. Issue clear rationale for team next steps."
        )

    def synthesize(
        self,
        candidate: CandidateInput,
        efficiency: EfficiencyMetrics,
        selectivity: SelectivityMetrics,
        toxicology: ToxicologyEvaluation,
        agent_reasoning: dict,
    ) -> CandidateEvaluationReport:
        """Calculate composite MPO scores, apply gates, and assemble the final dossier."""
        mpo_scores, verdict, gate_failures, gate_checks = evaluate_mpo_and_gates(
            candidate=candidate,
            efficiency=efficiency,
            selectivity=selectivity,
            toxicology=toxicology,
            tpp=self.tpp,
        )
        missing_inputs = candidate.missing_critical_fields()

        reasoning_lines = [
            f"[{self.NAME}] Synthesis for candidate {candidate.candidate_id}:",
            f"- Composite MPO Score: {mpo_scores.composite_mpo:.3f} / 1.000 (Advance Threshold: >= {self.tpp.mpo_advance_threshold})",
            f"  * Potency Pillar ({self.tpp.weight_pct('potency')}%): {mpo_scores.potency_score:.3f}",
            f"  * Selectivity Pillar ({self.tpp.weight_pct('selectivity')}%): {mpo_scores.selectivity_score:.3f}",
            f"  * Safety & DILI Pillar ({self.tpp.weight_pct('safety_dili')}%): {mpo_scores.safety_dili_score:.3f}",
            f"  * PhysChem & LipE Pillar ({self.tpp.weight_pct('physchem')}%): {mpo_scores.physchem_score:.3f}",
            f"  * Developability Pillar ({self.tpp.weight_pct('developability')}%): {mpo_scores.developability_score:.3f}",
            f"- Final Decision Gate Verdict: {verdict.value}",
        ]

        if gate_failures:
            reasoning_lines.append("  ⚠️ GATE OBSTACLES IDENTIFIED:")
            for failure in gate_failures:
                reasoning_lines.append(f"    * {failure}")

        agent_reasoning["Governance"] = "\n".join(reasoning_lines)

        provenance_summary: Dict[str, str] = {}
        measured_count = 0
        for fname in CRITICAL_INPUT_FIELDS:
            prov = candidate.provenance.get(fname)
            status = prov.status.value if prov is not None else EvidenceStatus.MISSING.value
            provenance_summary[fname] = status
            if prov is not None and prov.status == EvidenceStatus.MEASURED:
                measured_count += 1

        total_critical = len(CRITICAL_INPUT_FIELDS)
        if candidate.is_illustrative:
            evidence_coverage = f"illustrative ({measured_count}/{total_critical} measured)"
        else:
            traced = sum(1 for s in provenance_summary.values() if s != EvidenceStatus.MISSING.value)
            evidence_coverage = f"{traced}/{total_critical} traced ({measured_count}/{total_critical} measured)"

        return CandidateEvaluationReport(
            candidate_id=candidate.candidate_id,
            verdict=verdict,
            composite_mpo=mpo_scores.composite_mpo,
            efficiency=efficiency,
            selectivity=selectivity,
            toxicology=toxicology,
            mpo_scores=mpo_scores,
            gate_failures=gate_failures,
            gate_checks=gate_checks,
            missing_critical_inputs=missing_inputs,
            is_illustrative=candidate.is_illustrative,
            evidence_coverage=evidence_coverage,
            provenance_summary=provenance_summary,
            dataset_version=candidate.dataset_version,
            tpp_version=self.tpp.tpp_version,
            software_version="0.1.0",
            run_timestamp=datetime.now(timezone.utc).isoformat(),
            execution_mode="deterministic",
            agent_reasoning=agent_reasoning,
        )

    def create_adk_agent(self, model: str = "gemini-2.5-flash") -> Optional[Any]:
        """Instantiate a Google ADK Agent object."""
        try:
            from google.adk.agents import Agent
            return Agent(
                name=self.NAME,
                model=model,
                instruction=self.instructions,
                tools=[evaluate_mpo_and_gates],
            )
        except (ImportError, Exception):
            return None
