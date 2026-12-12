"""Physicochemical & Binding Efficiency Agent."""

from typing import Any, Optional, Tuple
from ..config import DEFAULT_TPP, TargetProductProfile
from ..models import CandidateInput, EfficiencyMetrics
from ..tools.efficiency_tools import calculate_efficiency_metrics


class PhysChemAgent:
    """Agent responsible for Tier 1: Physicochemical profiling & efficiency metrics (LipE, LE, BEI)."""

    NAME = "PhysChem_Efficiency_Specialist"
    ROLE = "Physicochemical Properties and Ligand Efficiency Specialist"

    def __init__(self, tpp: TargetProductProfile = DEFAULT_TPP):
        self.tpp = tpp
        self.instructions = (
            "You are an expert medicinal chemistry profiler specializing in physical properties and ligand efficiency. "
            "Your mission is to evaluate kinase inhibitors against the JAK2 Target Product Profile: "
            f"ensure cLogP <= {tpp.clogp_ideal_max} (acceptable <= {tpp.clogp_acceptable_max}) to avoid lipophilicity-driven toxicity, "
            f"verify molecular weight <= {tpp.mw_ideal_max} Da (acceptable <= {tpp.mw_acceptable_max} Da), "
            f"TPSA in [{tpp.tpsa_min}, {tpp.tpsa_max}] Å², HBD <= {tpp.hbd_max}, HBA <= {tpp.hba_max}, rotatable bonds <= {tpp.rot_bonds_max}, "
            f"and enforce LipE >= {tpp.lipe_acceptable_min} (ideal >= {tpp.lipe_ideal_min}) and "
            f"LE >= {tpp.le_acceptable_min} (ideal >= {tpp.le_ideal_min}). "
            "Flag any greasy modifications that attempt to achieve potency through non-specific hydrophobic bulk."
        )

    def analyze(self, candidate: CandidateInput) -> Tuple[EfficiencyMetrics, str]:
        """Perform deterministic efficiency calculations and scientific reasoning."""
        metrics = calculate_efficiency_metrics(
            jak2_ic50_nm=candidate.jak2_ic50_nm,
            clogp=candidate.clogp,
            heavy_atom_count=candidate.heavy_atom_count,
            mw=candidate.mw,
            tpp=self.tpp,
        )

        reasoning_lines = [
            f"[{self.NAME}] Evaluation for candidate {candidate.candidate_id}:",
            f"- Lipophilic Ligand Efficiency (LipE): {metrics.lipe if metrics.lipe is not None else 'MISSING'} "
            f"(Target >= {self.tpp.lipe_acceptable_min}, Ideal >= {self.tpp.lipe_ideal_min})",
            f"- Ligand Efficiency (LE): {metrics.le if metrics.le is not None else 'MISSING'} kcal/mol/HA "
            f"(Target >= {self.tpp.le_acceptable_min}, Ideal >= {self.tpp.le_ideal_min})",
            f"- cLogP: {candidate.clogp if candidate.clogp is not None else 'MISSING'} "
            f"(Ideal <= {self.tpp.clogp_ideal_max}, Acceptable <= {self.tpp.clogp_acceptable_max})",
            f"- Molecular Weight: {candidate.mw if candidate.mw is not None else 'MISSING'} g/mol, "
            f"TPSA: {candidate.tpsa if candidate.tpsa is not None else 'MISSING'} Å² "
            f"(Target [{self.tpp.tpsa_min}, {self.tpp.tpsa_max}] Å²)",
            f"- HBD/HBA/RotBonds: {candidate.hbd}/{candidate.hba}/{candidate.rot_bonds} "
            f"(Limits <= {self.tpp.hbd_max}/{self.tpp.hba_max}/{self.tpp.rot_bonds_max})",
        ]

        if metrics.insufficient_data:
            reasoning_lines.append("  ⚠️ INSUFFICIENT_DATA: Missing critical physicochemical or potency inputs.")
        else:
            if candidate.clogp is not None and candidate.clogp > self.tpp.clogp_ideal_max:
                reasoning_lines.append(
                    f"  ⚠️ WARNING: cLogP exceeds ideal threshold of {self.tpp.clogp_ideal_max}. High risk of lipophilicity trap."
                )
            if not metrics.passes_efficiency_gate:
                reasoning_lines.append(
                    "  ❌ GATE FAILED: Candidate does not meet minimum efficiency criteria (LipE/LE)."
                )
            else:
                reasoning_lines.append(
                    "  ✅ GATE PASSED: Excellent binding efficiency per heavy atom and well-balanced lipophilicity."
                )

        return metrics, "\n".join(reasoning_lines)

    def create_adk_agent(self, model: str = "gemini-2.5-flash") -> Optional[Any]:
        """Instantiate a Google ADK Agent object if google-adk is available."""
        try:
            from google.adk.agents import Agent
            return Agent(
                name=self.NAME,
                model=model,
                instruction=self.instructions,
                tools=[calculate_efficiency_metrics],
            )
        except (ImportError, Exception):
            return None
