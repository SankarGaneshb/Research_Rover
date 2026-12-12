"""Native Google ADK BaseAgent workflow with explicit session.state hand-offs."""

from typing import Any, AsyncGenerator, Callable, Dict, Optional
from pydantic import BaseModel, ConfigDict, Field

from google.adk.agents import BaseAgent, InvocationContext
from google.adk.events import Event, EventActions
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from .agents import GovernanceAgent, KinaseAgent, PhysChemAgent, ToxAgent
from .config import DEFAULT_TPP, TargetProductProfile
from .models import (
    ADKReadinessReport,
    CandidateEvaluationReport,
    CandidateInput,
    EfficiencyMetrics,
    SelectivityMetrics,
    ToxicologyEvaluation,
)


class ADKStateKeys:
    """Explicit session.state keys for stage-to-stage data hand-offs."""

    CANDIDATE_INPUT = "candidate_input"
    EFFICIENCY_METRICS = "efficiency_metrics"
    PHYSCHEM_REASONING = "physchem_reasoning"
    SELECTIVITY_METRICS = "selectivity_metrics"
    KINASE_REASONING = "kinase_reasoning"
    TOXICOLOGY_EVALUATION = "toxicology_evaluation"
    TOX_REASONING = "tox_reasoning"
    FINAL_REPORT = "final_report"


NarrativeHook = Callable[[str, Dict[str, Any]], str]


class _StageBaseAgent(BaseAgent):
    """Shared base for deterministic-tool-backed ADK workflow stages."""

    model_config = ConfigDict(arbitrary_types_allowed=True)
    tpp: TargetProductProfile = Field(default=DEFAULT_TPP)
    narrative_hook: Optional[NarrativeHook] = Field(default=None)

    def _make_state_event(
        self,
        ctx: InvocationContext,
        state_delta: Dict[str, Any],
        summary_text: str,
    ) -> Event:
        return Event(
            author=self.name,
            invocation_id=ctx.invocation_id,
            actions=EventActions(state_delta=state_delta),
            content=types.Content(
                role="model",
                parts=[types.Part(text=summary_text)],
            ),
        )


class PhysChemStageAgent(_StageBaseAgent):
    """Stage 1 ADK agent: reads candidate_input, writes efficiency_metrics."""

    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        raw_candidate = ctx.session.state.get(ADKStateKeys.CANDIDATE_INPUT)
        if not raw_candidate:
            raise RuntimeError(f"Missing required state key '{ADKStateKeys.CANDIDATE_INPUT}'")
        candidate = CandidateInput.model_validate(raw_candidate)
        metrics, notes = PhysChemAgent(tpp=self.tpp).analyze(candidate)
        if self.narrative_hook is not None:
            extra = self.narrative_hook(self.name, {"candidate": candidate.candidate_id, "metrics": metrics.model_dump()})
            if extra:
                notes = f"{notes}\n[LLM Narrative]: {extra}"
        yield self._make_state_event(
            ctx,
            {
                ADKStateKeys.EFFICIENCY_METRICS: metrics.model_dump(),
                ADKStateKeys.PHYSCHEM_REASONING: notes,
            },
            notes,
        )


class KinaseStageAgent(_StageBaseAgent):
    """Stage 2 ADK agent: reads candidate_input, writes selectivity_metrics."""

    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        raw_candidate = ctx.session.state.get(ADKStateKeys.CANDIDATE_INPUT)
        if not raw_candidate:
            raise RuntimeError(f"Missing required state key '{ADKStateKeys.CANDIDATE_INPUT}'")
        candidate = CandidateInput.model_validate(raw_candidate)
        metrics, notes = KinaseAgent(tpp=self.tpp).analyze(candidate)
        if self.narrative_hook is not None:
            extra = self.narrative_hook(self.name, {"candidate": candidate.candidate_id, "metrics": metrics.model_dump()})
            if extra:
                notes = f"{notes}\n[LLM Narrative]: {extra}"
        yield self._make_state_event(
            ctx,
            {
                ADKStateKeys.SELECTIVITY_METRICS: metrics.model_dump(),
                ADKStateKeys.KINASE_REASONING: notes,
            },
            notes,
        )


class ToxStageAgent(_StageBaseAgent):
    """Stage 3 ADK agent: reads candidate_input, writes toxicology_evaluation."""

    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        raw_candidate = ctx.session.state.get(ADKStateKeys.CANDIDATE_INPUT)
        if not raw_candidate:
            raise RuntimeError(f"Missing required state key '{ADKStateKeys.CANDIDATE_INPUT}'")
        candidate = CandidateInput.model_validate(raw_candidate)
        evaluation, notes = ToxAgent(tpp=self.tpp).analyze(candidate)
        if self.narrative_hook is not None:
            extra = self.narrative_hook(self.name, {"candidate": candidate.candidate_id, "evaluation": evaluation.model_dump()})
            if extra:
                notes = f"{notes}\n[LLM Narrative]: {extra}"
        yield self._make_state_event(
            ctx,
            {
                ADKStateKeys.TOXICOLOGY_EVALUATION: evaluation.model_dump(),
                ADKStateKeys.TOX_REASONING: notes,
            },
            notes,
        )


class GovernanceStageAgent(_StageBaseAgent):
    """Stage 4 ADK agent: consumes all upstream state keys, writes final_report."""

    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        state = ctx.session.state
        for key in (
            ADKStateKeys.CANDIDATE_INPUT,
            ADKStateKeys.EFFICIENCY_METRICS,
            ADKStateKeys.SELECTIVITY_METRICS,
            ADKStateKeys.TOXICOLOGY_EVALUATION,
        ):
            if key not in state:
                raise RuntimeError(f"GovernanceStageAgent missing upstream state key '{key}'")

        candidate = CandidateInput.model_validate(state[ADKStateKeys.CANDIDATE_INPUT])
        efficiency = EfficiencyMetrics.model_validate(state[ADKStateKeys.EFFICIENCY_METRICS])
        selectivity = SelectivityMetrics.model_validate(state[ADKStateKeys.SELECTIVITY_METRICS])
        toxicology = ToxicologyEvaluation.model_validate(state[ADKStateKeys.TOXICOLOGY_EVALUATION])

        agent_reasoning = {
            "PhysChem_Specialist": str(state.get(ADKStateKeys.PHYSCHEM_REASONING, "")),
            "Kinase_Specialist": str(state.get(ADKStateKeys.KINASE_REASONING, "")),
            "Toxicology_Specialist": str(state.get(ADKStateKeys.TOX_REASONING, "")),
        }

        report = GovernanceAgent(tpp=self.tpp).synthesize(
            candidate=candidate,
            efficiency=efficiency,
            selectivity=selectivity,
            toxicology=toxicology,
            agent_reasoning=agent_reasoning,
        )
        if self.narrative_hook is not None:
            extra = self.narrative_hook(
                self.name,
                {"candidate": candidate.candidate_id, "verdict": report.verdict.value, "mpo": report.composite_mpo},
            )
            if extra:
                report.agent_reasoning["Governance"] = f"{report.agent_reasoning.get('Governance', '')}\n[LLM Narrative]: {extra}"

        report = report.model_copy(update={"execution_mode": "adk"})
        yield self._make_state_event(
            ctx,
            {ADKStateKeys.FINAL_REPORT: report.model_dump()},
            report.agent_reasoning.get("Governance", ""),
        )


class JAK2CascadeWorkflowAgent(BaseAgent):
    """Non-deprecated Google ADK BaseAgent workflow orchestrating the 4 screening stages."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        for sub_agent in self.sub_agents:
            async for event in sub_agent.run_async(ctx):
                yield event


def build_adk_workflow_agent(
    tpp: TargetProductProfile = DEFAULT_TPP,
    narrative_hook: Optional[NarrativeHook] = None,
) -> JAK2CascadeWorkflowAgent:
    """Construct the supported BaseAgent-based ADK workflow with explicit state hand-offs."""
    stages = [
        PhysChemStageAgent(
            name=PhysChemAgent.NAME,
            description=PhysChemAgent.ROLE,
            tpp=tpp,
            narrative_hook=narrative_hook,
        ),
        KinaseStageAgent(
            name=KinaseAgent.NAME,
            description=KinaseAgent.ROLE,
            tpp=tpp,
            narrative_hook=narrative_hook,
        ),
        ToxStageAgent(
            name=ToxAgent.NAME,
            description=ToxAgent.ROLE,
            tpp=tpp,
            narrative_hook=narrative_hook,
        ),
        GovernanceStageAgent(
            name=GovernanceAgent.NAME,
            description=GovernanceAgent.ROLE,
            tpp=tpp,
            narrative_hook=narrative_hook,
        ),
    ]
    return JAK2CascadeWorkflowAgent(
        name="JAK2_Screening_Cascade_Workflow",
        description="Google ADK BaseAgent screening cascade with explicit session.state hand-offs",
        sub_agents=stages,
    )


async def run_adk_workflow_async(
    candidate: CandidateInput,
    tpp: TargetProductProfile = DEFAULT_TPP,
    narrative_hook: Optional[NarrativeHook] = None,
) -> tuple[CandidateEvaluationReport, Dict[str, Any]]:
    """Execute the ADK workflow via Runner + InMemorySessionService and return (report, final_state)."""
    app_name = "jak2_screening_cascade"
    user_id = "research_triage"
    session_id = f"session_{candidate.candidate_id}"

    session_service = InMemorySessionService()
    await session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id,
        state={ADKStateKeys.CANDIDATE_INPUT: candidate.model_dump()},
    )

    workflow = build_adk_workflow_agent(tpp=tpp, narrative_hook=narrative_hook)
    runner = Runner(app_name=app_name, agent=workflow, session_service=session_service)

    trigger_msg = types.Content(
        role="user",
        parts=[types.Part(text=f"Evaluate candidate {candidate.candidate_id}")],
    )
    async for _ in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=trigger_msg,
    ):
        pass

    final_session = await session_service.get_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id,
    )
    if final_session is None or ADKStateKeys.FINAL_REPORT not in final_session.state:
        raise RuntimeError("ADK workflow completed without producing final_report in session.state")

    report = CandidateEvaluationReport.model_validate(final_session.state[ADKStateKeys.FINAL_REPORT])
    return report, dict(final_session.state)
