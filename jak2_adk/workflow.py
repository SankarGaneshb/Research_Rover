"""Google ADK Multi-Agent Workflow Orchestrator for the JAK2 Screening Cascade."""

import asyncio
import os
from typing import Any, Dict, List, Optional
from .config import DEFAULT_TPP, TargetProductProfile
from .models import ADKReadinessReport, CandidateEvaluationReport, CandidateInput, DecisionVerdict
from .agents import GovernanceAgent, KinaseAgent, PhysChemAgent, ToxAgent


class JAK2ScreeningOrchestrator:
    """Orchestrator for the JAK2 kinase inhibitor screening cascade and decision gates."""

    def __init__(self, tpp: TargetProductProfile = DEFAULT_TPP, model: str = "gemini-2.5-flash"):
        self.tpp = tpp
        self.model = model
        self.physchem_agent = PhysChemAgent(tpp=tpp)
        self.kinase_agent = KinaseAgent(tpp=tpp)
        self.tox_agent = ToxAgent(tpp=tpp)
        self.governance_agent = GovernanceAgent(tpp=tpp)

    def build_adk_workflow(self, narrative_hook: Optional[Any] = None) -> Any:
        """Construct the non-deprecated Google ADK BaseAgent workflow with state hand-offs."""
        from .adk_workflow import build_adk_workflow_agent
        return build_adk_workflow_agent(tpp=self.tpp, narrative_hook=narrative_hook)

    def build_adk_sequential_agent(self) -> Optional[Any]:
        """Construct the Google ADK workflow agent (non-deprecated BaseAgent orchestrator)."""
        return self.build_adk_workflow()

    def check_adk_readiness(self) -> ADKReadinessReport:
        """Return granular diagnostics for ADK import, construction, tool registration, and execution."""
        diagnostics: List[str] = []
        import_ok = False
        construction_ok = False
        tools_registered_ok = False
        workflow_name: Optional[str] = None
        registered_tools: List[str] = []

        try:
            from .adk_workflow import build_adk_workflow_agent
            import_ok = True
        except Exception as exc:
            diagnostics.append(f"ADK import failed: {exc}")
            return ADKReadinessReport(
                import_ok=False,
                construction_ok=False,
                tools_registered_ok=False,
                execution_ready=False,
                live_llm_configured=False,
                diagnostics=diagnostics,
            )

        try:
            wf = build_adk_workflow_agent(tpp=self.tpp)
            construction_ok = True
            workflow_name = wf.name
        except Exception as exc:
            diagnostics.append(f"ADK workflow construction failed: {exc}")

        try:
            for agent_instance in (
                self.physchem_agent,
                self.kinase_agent,
                self.tox_agent,
                self.governance_agent,
            ):
                adk_sub = agent_instance.create_adk_agent(model=self.model)
                if adk_sub is None:
                    raise RuntimeError(f"Failed to construct LlmAgent for {agent_instance.NAME}")
                for tool in getattr(adk_sub, "tools", []) or []:
                    registered_tools.append(getattr(tool, "__name__", str(tool)))
            tools_registered_ok = len(registered_tools) >= 4
        except Exception as exc:
            diagnostics.append(f"ADK tool registration check failed: {exc}")

        live_llm = bool(os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY"))
        if not live_llm:
            diagnostics.append(
                "No GOOGLE_API_KEY/GEMINI_API_KEY set; ADK Runner executes with deterministic scientific tools "
                "(live LLM narrative disabled)."
            )

        return ADKReadinessReport(
            import_ok=import_ok,
            construction_ok=construction_ok,
            tools_registered_ok=tools_registered_ok,
            execution_ready=import_ok and construction_ok and tools_registered_ok,
            live_llm_configured=live_llm,
            workflow_name=workflow_name,
            registered_tools=registered_tools,
            diagnostics=diagnostics,
        )

    def evaluate_candidate(
        self,
        candidate: CandidateInput,
        mode: str = "deterministic",
        narrative_hook: Optional[Any] = None,
    ) -> CandidateEvaluationReport:
        """Execute the multi-tier screening cascade in 'deterministic' or 'adk' mode."""
        if mode == "adk":
            from .adk_workflow import run_adk_workflow_async
            report, _ = asyncio.run(
                run_adk_workflow_async(candidate=candidate, tpp=self.tpp, narrative_hook=narrative_hook)
            )
            return report
        if mode != "deterministic":
            raise ValueError(f"Unsupported execution mode '{mode}'; expected 'deterministic' or 'adk'")

        agent_reasoning: Dict[str, str] = {}

        # Tier 1: PhysChem & Efficiency
        efficiency_metrics, physchem_notes = self.physchem_agent.analyze(candidate)
        agent_reasoning["PhysChem_Specialist"] = physchem_notes

        # Tier 2: Potency & Isoform Selectivity
        selectivity_metrics, kinase_notes = self.kinase_agent.analyze(candidate)
        agent_reasoning["Kinase_Specialist"] = kinase_notes

        # Tier 3: In Vitro ADMET, DILI & Safety
        tox_evaluation, tox_notes = self.tox_agent.analyze(candidate)
        agent_reasoning["Toxicology_Specialist"] = tox_notes

        # Tier 4: Portfolio Governance & MPO Decision Gate
        report = self.governance_agent.synthesize(
            candidate=candidate,
            efficiency=efficiency_metrics,
            selectivity=selectivity_metrics,
            toxicology=tox_evaluation,
            agent_reasoning=agent_reasoning,
        )

        return report

    def evaluate_batch(
        self,
        candidates: List[CandidateInput],
        mode: str = "deterministic",
        narrative_hook: Optional[Any] = None,
    ) -> List[CandidateEvaluationReport]:
        """Evaluate a batch of candidate molecules across the screening cascade."""
        return [self.evaluate_candidate(c, mode=mode, narrative_hook=narrative_hook) for c in candidates]

    @staticmethod
    def format_report_markdown(
        report: CandidateEvaluationReport,
        tpp: TargetProductProfile = DEFAULT_TPP,
    ) -> str:
        """Format an evaluation report as GitHub-flavored Markdown."""
        verdict_badge = {
            DecisionVerdict.ADVANCE: "[TRIAGE: CANDIDATE FOR EXPERT REVIEW]",
            DecisionVerdict.HOLD: "[HOLD FOR OPTIMIZATION / EVIDENCE]",
            DecisionVerdict.REJECT: "[REJECT / CRITICAL LIABILITY]",
        }.get(report.verdict, report.verdict.value)

        lines = [
            f"# Screening Dossier: Candidate `{report.candidate_id}`",
        ]
        if report.is_illustrative:
            lines.append(
                "> **[ILLUSTRATIVE / SYNTHETIC DEMO DATA]** This record uses synthetic demonstration values "
                "without experimental assay provenance. It is provided for workflow triage illustration only."
            )
        lines.extend([
            "> **Research Triage Notice:** Prototype decision-support output requiring expert medicinal-chemistry "
            "review and experimental confirmation. Not an authorization for animal studies or clinical decisions.",
            "",
            f"**Decision Gate Verdict:** {verdict_badge} (`{report.verdict.value}`)",
            f"**Composite MPO Score:** `{report.composite_mpo:.3f} / 1.000`",
            f"**Evidence Coverage:** `{report.evidence_coverage}` | **Execution Mode:** `{report.execution_mode}` | **TPP:** `{report.tpp_version}`",
            "",
            "## 1. Multi-Parameter Optimization (MPO) Pillar Scores",
            "| Pillar | Weight | Pillar Score | Key Driver |",
            "| :--- | :--- | :--- | :--- |",
            f"| Potency | {tpp.weight_pct('potency')}% | `{report.mpo_scores.potency_score:.3f}` | JAK2 IC50 & cellular pSTAT5 |",
            f"| Selectivity | {tpp.weight_pct('selectivity')}% | `{report.mpo_scores.selectivity_score:.3f}` | JAK1/3 & TYK2 selectivity window |",
            f"| Safety & DILI | {tpp.weight_pct('safety_dili')}% | `{report.mpo_scores.safety_dili_score:.3f}` | Reactive metabolites, CYP, hERG, PAINS |",
            f"| PhysChem & LipE | {tpp.weight_pct('physchem')}% | `{report.mpo_scores.physchem_score:.3f}` | cLogP, MW, TPSA, HBD/HBA/RotBonds, LipE & LE |",
            f"| Developability | {tpp.weight_pct('developability')}% | `{report.mpo_scores.developability_score:.3f}` | Solubility & microsomal stability |",
            "",
            "## 2. Key Calculated Properties",
            f"- **Lipophilic Ligand Efficiency (LipE):** `{report.efficiency.lipe}`",
            f"- **Ligand Efficiency (LE):** `{report.efficiency.le}` kcal/mol/HA",
            f"- **Binding Efficiency Index (BEI):** `{report.efficiency.bei}`",
            f"- **Selectivity Window:** `{report.selectivity.selectivity_summary}`",
            f"- **DILI Risk Assessment:** `{report.toxicology.dili_risk_level}`",
            "",
        ])

        if report.gate_checks:
            lines.extend([
                "## 3. Critical Gate Liabilities & Threshold Checks",
                "| Gate | Status | Observed | Threshold | Rationale |",
                "| :--- | :--- | :--- | :--- | :--- |",
                *[
                    f"| {gc.gate_name} | `{gc.status}` | `{(f'{gc.observed_value} {gc.unit}'.strip() if gc.observed_value else 'N/A')}` | `{gc.threshold or 'N/A'}` | {gc.rationale} |"
                    for gc in report.gate_checks
                ],
                "",
            ])
        elif report.gate_failures:
            lines.extend([
                "## 3. Critical Gate Liabilities",
                *[f"- ⚠️ {failure}" for failure in report.gate_failures],
                "",
            ])

        lines.extend([
            "## 4. Multi-Agent Reasoning Dossier",
            f"### Physicochemical & Efficiency Specialist\n```\n{report.agent_reasoning.get('PhysChem_Specialist', '')}\n```\n",
            f"### Kinase Potency & Selectivity Specialist\n```\n{report.agent_reasoning.get('Kinase_Specialist', '')}\n```\n",
            f"### Toxicology & Safety Specialist\n```\n{report.agent_reasoning.get('Toxicology_Specialist', '')}\n```\n",
            f"### Portfolio Governance Lead\n```\n{report.agent_reasoning.get('Governance', '')}\n```\n"
        ])

        return "\n".join(lines)
