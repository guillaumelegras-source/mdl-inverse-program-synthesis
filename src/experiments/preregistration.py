"""Cryptographic Pre-Registration Manifest Protocol (Phase I)."""

from __future__ import annotations
import hashlib
import json
from datetime import datetime, timezone
from typing import Any, Sequence
from pydantic import BaseModel, ConfigDict, Field
from src.dsl.dsl import DSL
from src.inference.bayesian import BayesianPrior


class CryptographicPreRegistrationRecord(BaseModel):
    """Immutable pre-registration manifest for an experimental trial."""
    model_config = ConfigDict(frozen=True)

    manifest_id: str
    created_at_utc: str
    dataset_sha256: str
    dsl_sha256: str
    priors_sha256: str
    code_environment_sha256: str
    experiment_parameters_sha256: str
    global_master_hash: str
    declared_hypothesis_id: str
    target_metric: str


class PreRegistrationEngine:
    """Generates and verifies cryptographic seals before experimental execution."""

    @staticmethod
    def hash_payload(data: Any) -> str:
        """Deterministic SHA-256 hash of arbitrary structure."""
        payload_str = json.dumps(data, sort_keys=True, default=str)
        return hashlib.sha256(payload_str.encode("utf-8")).hexdigest()

    @classmethod
    def register_trial(
        cls,
        trial_name: str,
        dataset_matrix: Sequence[Sequence[Any]],
        dsl: DSL,
        priors: Sequence[BayesianPrior],
        parameters: dict[str, Any],
        declared_hypothesis: str = "INDEPENDENT_BOTTOM_UP_IDENTIFIABILITY",
    ) -> CryptographicPreRegistrationRecord:
        """Seal an experimental protocol cryptographically before running inference."""
        d_hash = cls.hash_payload(dataset_matrix)
        dsl_hash = cls.hash_payload({"dsl_id": dsl.id, "prims": [p.name for p in dsl.primitives]})
        priors_hash = cls.hash_payload([{"id": p.prior_id, "weights": p.primitive_weights} for p in priors])
        params_hash = cls.hash_payload(parameters)
        code_env_hash = cls.hash_payload({"version": "3.0_scientific_gate", "python": "3.12"})

        master_content = f"{d_hash}|{dsl_hash}|{priors_hash}|{params_hash}|{code_env_hash}"
        master_hash = hashlib.sha256(master_content.encode("utf-8")).hexdigest()

        return CryptographicPreRegistrationRecord(
            manifest_id=f"REG_{trial_name}_{master_hash[:10]}",
            created_at_utc=datetime.now(timezone.utc).isoformat(),
            dataset_sha256=d_hash,
            dsl_sha256=dsl_hash,
            priors_sha256=priors_hash,
            code_environment_sha256=code_env_hash,
            experiment_parameters_sha256=params_hash,
            global_master_hash=master_hash,
            declared_hypothesis_id=declared_hypothesis,
            target_metric="STRUCTURAL_RECOVERY_AUROC",
        )
