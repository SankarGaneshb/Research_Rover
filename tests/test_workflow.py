"""Integration tests for the JAK2 screening cascade orchestrator and Google ADK agent."""

import pytest
from jak2_adk.models import (
    CRITICAL_INPUT_FIELDS,
    CandidateInput,
    DecisionVerdict,
    EvidenceStatus,
    MeasurementProvenance,
)
from jak2_adk.tools.mpo_tools import EXPERIMENTAL_ASSAY_FIELDS
from jak2_adk.workflow import JAK2ScreeningOrchestrator


def _measured_provenance():
    return {
        fname: MeasurementProvenance(
            source_id="ELN-2026-001",
            assay_protocol="Validated biochemical/ADMET protocol",
            units="standard",
            replicate_count=3,
            status=EvidenceStatus.MEASURED,
        )
        for fname in CRITICAL_INPUT_FIELDS
    }


@pytest.fixture
def orchestrator():
    return JAK2ScreeningOrchestrator()


@pytest.fixture
def lead_candidate():
    return CandidateInput(
        candidate_id="LEAD-001",
        mw=410.0,
        clogp=2.2,
        tpsa=84.0,
        hbd=2,
        hba=5,
        rot_bonds=4,
        heavy_atom_count=30,
        jak2_ic50_nm=5.0,
        jak1_ic50_nm=300.0,
        jak3_ic50_nm=500.0,
        tyk2_ic50_nm=120.0,
        cellular_pstat5_ic50_nm=35.0,
        hlm_half_life_min=65.0,
        solubility_ug_ml=55.0,
        cyp3a4_ic50_um=25.0,
        cyp2d6_ic50_um=20.0,
        cyp2c9_ic50_um=18.0,
        herg_ic50_um=25.0,
        reactive_metabolite_risk=False,
        hepatotoxicity_alert=False,
        pains_alert=False,
        provenance=_measured_provenance(),
    )


@pytest.fixture
def greasy_candidate():
    return CandidateInput(
        candidate_id="GREASY-002",
        mw=510.0,
        clogp=4.8,
        tpsa=55.0,
        hbd=1,
        hba=4,
        rot_bonds=8,
        heavy_atom_count=38,
        jak2_ic50_nm=8.0,
        jak1_ic50_nm=40.0,
        jak3_ic50_nm=60.0,
        tyk2_ic50_nm=20.0,
        cellular_pstat5_ic50_nm=220.0,
        hlm_half_life_min=12.0,
        solubility_ug_ml=5.0,
        cyp3a4_ic50_um=2.5,
        cyp2d6_ic50_um=4.0,
        cyp2c9_ic50_um=3.0,
        herg_ic50_um=4.0,
        reactive_metabolite_risk=False,
        hepatotoxicity_alert=False,
        pains_alert=False,
        provenance=_measured_provenance(),
    )


@pytest.fixture
def tox_alert_candidate():
    return CandidateInput(
        candidate_id="TOX-003",
        mw=390.0,
        clogp=2.6,
        tpsa=80.0,
        hbd=2,
        hba=5,
        rot_bonds=4,
        heavy_atom_count=28,
        jak2_ic50_nm=8.0,
        jak1_ic50_nm=400.0,
        jak3_ic50_nm=600.0,
        tyk2_ic50_nm=150.0,
        cellular_pstat5_ic50_nm=50.0,
        hlm_half_life_min=45.0,
        solubility_ug_ml=40.0,
        cyp3a4_ic50_um=18.0,
        cyp2d6_ic50_um=15.0,
        cyp2c9_ic50_um=14.0,
        herg_ic50_um=20.0,
        reactive_metabolite_risk=True,
        hepatotoxicity_alert=True,
        pains_alert=False
    )


def test_evaluate_lead_candidate(orchestrator, lead_candidate):
    report = orchestrator.evaluate_candidate(lead_candidate)
    assert report.verdict == DecisionVerdict.ADVANCE
    assert report.composite_mpo >= 0.75
    assert report.efficiency.lipe >= 5.5
    assert report.efficiency.le >= 0.35
    assert report.toxicology.dili_risk_level == "LOW"
    assert len(report.gate_failures) == 0


def test_evaluate_greasy_candidate(orchestrator, greasy_candidate):
    report = orchestrator.evaluate_candidate(greasy_candidate)
    assert report.verdict in (DecisionVerdict.HOLD, DecisionVerdict.REJECT)
    assert report.composite_mpo < 0.60
    assert any("Lipophilicity trap" in f for f in report.gate_failures)


def test_evaluate_tox_alert_candidate(orchestrator, tox_alert_candidate):
    report = orchestrator.evaluate_candidate(tox_alert_candidate)
    assert report.verdict == DecisionVerdict.REJECT
    assert report.toxicology.dili_risk_level == "HIGH"
    assert any("Safety Gate" in f for f in report.gate_failures)


def test_build_adk_sequential_agent(orchestrator):
    adk_agent = orchestrator.build_adk_sequential_agent()
    assert adk_agent is not None
    assert adk_agent.name == "JAK2_Screening_Cascade_Workflow"
    assert len(adk_agent.sub_agents) == 4
    sub_names = [sub.name for sub in adk_agent.sub_agents]
    assert "PhysChem_Efficiency_Specialist" in sub_names
    assert "Kinase_Potency_Selectivity_Specialist" in sub_names
    assert "ADMET_DILI_Safety_Specialist" in sub_names
    assert "MPO_Governance_Decision_Specialist" in sub_names


def test_provenance_synthetic_missing_predicted_and_mixed(lead_candidate):
    orch = JAK2ScreeningOrchestrator()

    # 1. Illustrative / synthetic -> HOLD, never ADVANCE, visibly labelled in Markdown
    synth = lead_candidate.model_copy(update={"is_illustrative": True})
    r_synth = orch.evaluate_candidate(synth)
    assert r_synth.verdict == DecisionVerdict.HOLD
    assert any("Illustrative" in f for f in r_synth.gate_failures)
    md = orch.format_report_markdown(r_synth)
    assert "ILLUSTRATIVE / SYNTHETIC DEMO DATA" in md

    # 2. Missing provenance -> HOLD, never ADVANCE
    missing = lead_candidate.model_copy(update={"provenance": {}})
    r_missing = orch.evaluate_candidate(missing)
    assert r_missing.verdict == DecisionVerdict.HOLD
    assert any("Missing or unverified provenance" in f for f in r_missing.gate_failures)

    # 3. Predicted-only assays -> HOLD, never ADVANCE
    pred_prov = {
        fname: MeasurementProvenance(
            source_id="QSAR-MODEL-v2",
            assay_protocol="In silico prediction",
            units="standard",
            status=EvidenceStatus.PREDICTED,
        )
        for fname in CRITICAL_INPUT_FIELDS
    }
    pred_only = lead_candidate.model_copy(update={"provenance": pred_prov})
    r_pred = orch.evaluate_candidate(pred_only)
    assert r_pred.verdict == DecisionVerdict.HOLD
    assert any("Predicted-only assay" in f for f in r_pred.gate_failures)

    # 4. ASSUMED / MISSING status in provenance -> HOLD, never ADVANCE
    assumed_prov = _measured_provenance()
    assumed_prov["herg_ic50_um"] = MeasurementProvenance(
        source_id="INTERNAL-ESTIMATE",
        assay_protocol="Assumed clean",
        units="uM",
        status=EvidenceStatus.ASSUMED,
    )
    r_assumed = orch.evaluate_candidate(lead_candidate.model_copy(update={"provenance": assumed_prov}))
    assert r_assumed.verdict == DecisionVerdict.HOLD
    assert any("Missing or unverified provenance" in f for f in r_assumed.gate_failures)

    missing_prov = _measured_provenance()
    missing_prov["cyp3a4_ic50_um"] = MeasurementProvenance(
        source_id="ELN-MISSING",
        assay_protocol="Not run",
        units="uM",
        status=EvidenceStatus.MISSING,
    )
    r_missing_status = orch.evaluate_candidate(lead_candidate.model_copy(update={"provenance": missing_prov}))
    assert r_missing_status.verdict == DecisionVerdict.HOLD
    assert any("Missing or unverified provenance" in f for f in r_missing_status.gate_failures)

    # 5. Mixed-source (predicted physchem + measured experimental assays) -> ADVANCE
    mixed_prov = _measured_provenance()
    for fname in CRITICAL_INPUT_FIELDS:
        if fname not in EXPERIMENTAL_ASSAY_FIELDS:
            mixed_prov[fname] = MeasurementProvenance(
                source_id="RDKIT-CALC-v1",
                assay_protocol="Calculated descriptor",
                units="standard",
                status=EvidenceStatus.PREDICTED,
            )
    mixed = lead_candidate.model_copy(update={"provenance": mixed_prov})
    r_mixed = orch.evaluate_candidate(mixed)
    assert r_mixed.verdict == DecisionVerdict.ADVANCE


def test_adk_workflow_parity_and_state_handoffs(lead_candidate, greasy_candidate, tox_alert_candidate):
    import asyncio
    from jak2_adk.adk_workflow import ADKStateKeys, run_adk_workflow_async

    orch = JAK2ScreeningOrchestrator()
    readiness = orch.check_adk_readiness()
    assert readiness.import_ok is True
    assert readiness.construction_ok is True
    assert readiness.tools_registered_ok is True
    assert readiness.execution_ready is True

    stub_calls = []

    def stub_narrative(agent_name, payload):
        stub_calls.append(agent_name)
        return f"Stub explanation for {payload.get('candidate')}"

    for cand in (lead_candidate, greasy_candidate, tox_alert_candidate):
        det_report = orch.evaluate_candidate(cand, mode="deterministic")
        adk_report = orch.evaluate_candidate(cand, mode="adk", narrative_hook=stub_narrative)

        assert det_report.execution_mode == "deterministic"
        assert adk_report.execution_mode == "adk"
        assert adk_report.verdict == det_report.verdict
        assert adk_report.composite_mpo == det_report.composite_mpo
        assert adk_report.mpo_scores == det_report.mpo_scores
        assert adk_report.efficiency == det_report.efficiency
        assert adk_report.selectivity == det_report.selectivity
        assert adk_report.toxicology == det_report.toxicology
        assert adk_report.gate_failures == det_report.gate_failures

    assert len(stub_calls) == 12  # 4 stages x 3 candidates

    # Verify explicit session.state hand-offs
    _, final_state = asyncio.run(run_adk_workflow_async(lead_candidate))
    for key in (
        ADKStateKeys.CANDIDATE_INPUT,
        ADKStateKeys.EFFICIENCY_METRICS,
        ADKStateKeys.SELECTIVITY_METRICS,
        ADKStateKeys.TOXICOLOGY_EVALUATION,
        ADKStateKeys.FINAL_REPORT,
    ):
        assert key in final_state
