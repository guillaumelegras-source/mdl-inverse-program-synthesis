"""Prediction Engine with Pre-Registered Frozen Manifests and Falsification (Phase 27 & 28)."""

from __future__ import annotations
import hashlib
import json
from enum import Enum
from typing import Any, Optional, Sequence
from datetime import datetime, timezone
from pydantic import BaseModel, ConfigDict, Field
from src.dsl.models import ASTNode


class FalsificationStatus(str, Enum):
    """Outcome of confronting a frozen prediction against independent test observations."""
    CONFIRMED = "CONFIRMED"
    PARTIALLY_CONFIRMED = "PARTIALLY_CONFIRMED"
    FALSIFIED = "FALSIFIED"
    UNDETERMINED = "UNDETERMINED"


class FrozenPredictionRecord(BaseModel):
    """A pre-registered, cryptographically hashed prediction generated before test access."""
    model_config = ConfigDict(frozen=True)

    prediction_id: str
    source_model_str: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    input_vector: tuple[str, ...]
    predicted_target_value: str
    confidence: float
    cryptographic_hash: str
    train_data_hash: str


class FalsificationResult(BaseModel):
    """Outcome report of a falsification trial."""
    model_config = ConfigDict(frozen=True)

    prediction_record: FrozenPredictionRecord
    observed_test_value: Optional[str]
    status: FalsificationStatus
    absolute_residual: Optional[float]
    diagnostic: str


class PredictionEngine:
    """Generates frozen predictions and executes falsification verification."""

    @staticmethod
    def freeze_prediction(
        model_ast: ASTNode,
        test_inputs: Sequence[Any],
        train_data_signature: str,
        confidence: float = 1.0,
    ) -> FrozenPredictionRecord:
        """Pre-register a frozen prediction with SHA-256 hash before test inspection."""
        pred_val = model_ast.evaluate(test_inputs)
        pred_str = str(pred_val) if pred_val is not None else "NONE"
        inp_tuple = tuple(str(x) for x in test_inputs)
        
        # Cryptographic hash over model, inputs, prediction, and train signature
        payload = f"{model_ast.canonical_str()}|{inp_tuple}|{pred_str}|{train_data_signature}"
        crypto_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()

        return FrozenPredictionRecord(
            prediction_id=f"PRED_{crypto_hash[:12]}",
            source_model_str=model_ast.canonical_str(),
            input_vector=inp_tuple,
            predicted_target_value=pred_str,
            confidence=confidence,
            cryptographic_hash=crypto_hash,
            train_data_hash=train_data_signature,
        )

    @staticmethod
    def falsify_prediction(
        frozen_prediction: FrozenPredictionRecord,
        observed_test_value: Optional[Any],
        tolerance_eps: float = 1e-4,
    ) -> FalsificationResult:
        """Confront a frozen prediction against independent test ground truth."""
        obs_str = str(observed_test_value) if observed_test_value is not None else None

        if obs_str is None or frozen_prediction.predicted_target_value == "NONE":
            return FalsificationResult(
                prediction_record=frozen_prediction,
                observed_test_value=None,
                status=FalsificationStatus.UNDETERMINED,
                absolute_residual=None,
                diagnostic="Test value unobserved or prediction undefined (lacuna).",
            )

        try:
            pred_f = float(frozen_prediction.predicted_target_value)
            obs_f = float(obs_str)
            res = abs(pred_f - obs_f)
            
            if res <= tolerance_eps:
                status = FalsificationStatus.CONFIRMED
                diag = f"CONFIRMED: Predicted {pred_f} exactly matches observation {obs_f}."
            elif res <= 1.0:
                status = FalsificationStatus.PARTIALLY_CONFIRMED
                diag = f"PARTIALLY_CONFIRMED: Predicted {pred_f} is close to observation {obs_f} (residual {res})."
            else:
                status = FalsificationStatus.FALSIFIED
                diag = f"FALSIFIED: Predicted {pred_f} conflicts with observation {obs_f} (residual {res})."

            return FalsificationResult(
                prediction_record=frozen_prediction,
                observed_test_value=obs_str,
                status=status,
                absolute_residual=round(res, 4),
                diagnostic=diag,
            )
        except Exception:
            # String matching fallback
            if frozen_prediction.predicted_target_value == obs_str:
                status = FalsificationStatus.CONFIRMED
                diag = f"CONFIRMED: Categorical match {obs_str}."
            else:
                status = FalsificationStatus.FALSIFIED
                diag = f"FALSIFIED: Categorical mismatch (pred={frozen_prediction.predicted_target_value}, obs={obs_str})."

            return FalsificationResult(
                prediction_record=frozen_prediction,
                observed_test_value=obs_str,
                status=status,
                absolute_residual=None,
                diagnostic=diag,
            )
