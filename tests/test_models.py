"""Validation tests for Pydantic data schemas."""

import pytest
from pydantic import ValidationError
from jak2_adk.models import CandidateInput, DecisionVerdict


def test_candidate_input_valid():
    candidate = CandidateInput(
        candidate_id="TEST-001",
        mw=400.0,
        clogp=2.5,
        tpsa=80.0,
        hbd=2,
        hba=5,
        rot_bonds=4,
        heavy_atom_count=29,
        jak2_ic50_nm=10.0,
        jak1_ic50_nm=300.0,
        jak3_ic50_nm=500.0,
        tyk2_ic50_nm=100.0,
        cellular_pstat5_ic50_nm=60.0,
        hlm_half_life_min=45.0,
        solubility_ug_ml=40.0,
        cyp3a4_ic50_um=20.0,
        cyp2d6_ic50_um=15.0,
        cyp2c9_ic50_um=12.0,
        herg_ic50_um=25.0
    )
    assert candidate.candidate_id == "TEST-001"
    assert candidate.reactive_metabolite_risk is False


def test_candidate_input_missing_required():
    with pytest.raises(ValidationError):
        CandidateInput(
            candidate_id="INVALID-001",
            mw=400.0
            # missing required fields
        )


import math
from jak2_adk.config import TargetProductProfile


def _valid_candidate_kwargs():
    return dict(
        candidate_id="TEST-001",
        mw=400.0,
        clogp=2.5,
        tpsa=80.0,
        hbd=2,
        hba=5,
        rot_bonds=4,
        heavy_atom_count=29,
        jak2_ic50_nm=10.0,
        jak1_ic50_nm=300.0,
        jak3_ic50_nm=500.0,
        tyk2_ic50_nm=100.0,
        cellular_pstat5_ic50_nm=60.0,
        hlm_half_life_min=45.0,
        solubility_ug_ml=40.0,
        cyp3a4_ic50_um=20.0,
        cyp2d6_ic50_um=15.0,
        cyp2c9_ic50_um=12.0,
        herg_ic50_um=25.0,
    )


@pytest.mark.parametrize("bad_id", ["", "   "])
def test_candidate_id_non_empty(bad_id):
    kwargs = _valid_candidate_kwargs()
    kwargs["candidate_id"] = bad_id
    with pytest.raises(ValidationError):
        CandidateInput(**kwargs)


@pytest.mark.parametrize(
    "field,bad_val",
    [
        ("jak2_ic50_nm", 0.0),
        ("jak2_ic50_nm", -5.0),
        ("jak2_ic50_nm", float("nan")),
        ("jak2_ic50_nm", float("inf")),
        ("clogp", float("nan")),
        ("clogp", float("-inf")),
        ("mw", -100.0),
        ("tpsa", -1.0),
        ("hbd", -1),
        ("hba", -1),
        ("rot_bonds", -1),
        ("heavy_atom_count", 0),
    ],
)
def test_candidate_invalid_numeric_constraints(field, bad_val):
    kwargs = _valid_candidate_kwargs()
    kwargs[field] = bad_val
    with pytest.raises(ValidationError):
        CandidateInput(**kwargs)


def test_candidate_contradictory_records_rejected():
    kwargs = _valid_candidate_kwargs()
    kwargs["hbd"] = 50
    kwargs["heavy_atom_count"] = 20
    with pytest.raises(ValidationError):
        CandidateInput(**kwargs)

    kwargs2 = _valid_candidate_kwargs()
    kwargs2["tpsa"] = 0.0
    kwargs2["hbd"] = 2
    with pytest.raises(ValidationError):
        CandidateInput(**kwargs2)


def test_tpp_validation_weights_and_thresholds():
    with pytest.raises(ValueError, match="sum to 1.0"):
        TargetProductProfile(
            weights={
                "potency": 0.50,
                "selectivity": 0.20,
                "safety_dili": 0.25,
                "physchem": 0.10,
                "developability": 0.10,
            }
        )

    with pytest.raises(ValueError, match="clogp_ideal_max"):
        TargetProductProfile(clogp_ideal_max=4.0, clogp_acceptable_max=3.0)


@pytest.mark.parametrize("field", ["hbd", "rot_bonds", "tpsa", "clogp", "jak2_ic50_nm"])
def test_candidate_rejects_bool_for_numeric_fields(field):
    kwargs = _valid_candidate_kwargs()
    kwargs[field] = True
    with pytest.raises(ValidationError):
        CandidateInput(**kwargs)


def test_tpp_rejects_bool_and_sub_unit_selectivity():
    with pytest.raises(ValueError, match="not bool"):
        TargetProductProfile(hbd_max=True)
    with pytest.raises(ValueError, match=">= 1.0"):
        TargetProductProfile(selectivity_jak1_fold_min=0.5)
