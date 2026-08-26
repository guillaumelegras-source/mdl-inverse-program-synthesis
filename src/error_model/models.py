"""Discrete structural error channels from Paper A (domain-agnostic, Kraft/MDL likelihood)."""

from __future__ import annotations
import math
from enum import Enum
from typing import Any, Optional, Sequence
from fractions import Fraction
from pydantic import BaseModel, ConfigDict, Field


class ErrorType(str, Enum):
    """Discrete physical / transcription error categories (Paper A §2.4)."""
    NONE = "NONE"
    OMISSION = "OMISSION"
    DUPLICATION = "DUPLICATION"
    TRANSPOSITION = "TRANSPOSITION"
    SUBSTITUTION = "SUBSTITUTION"
    POSITIONAL_SHIFT = "POSITIONAL_SHIFT"  # scale drift or carry (legacy alias)
    SCALE_DRIFT = "SCALE_DRIFT"
    CARRY_SLIP = "CARRY_SLIP"
    ARITHMETIC_SLIP = "ARITHMETIC_SLIP"
    REGISTER_LEAKAGE = "REGISTER_LEAKAGE"
    APPROXIMATION = "APPROXIMATION"
    EXECUTION_FAILURE = "EXECUTION_FAILURE"
    UNKNOWN = "UNKNOWN"


class InferredScribalError(BaseModel):
    """An inferred residual explanation for one observed cell."""
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    line: int
    column: int
    error_type: ErrorType
    true_predicted_val: Any
    observed_val: Any
    log_likelihood: float
    description: str


def _as_float(val: Any) -> Optional[float]:
    if val is None:
        return None
    if isinstance(val, bool):
        return float(int(val))
    if isinstance(val, (int, float, Fraction)):
        return float(val)
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def _nearly_equal(a: float, b: float, atol: float = 1e-8, rtol: float = 1e-8) -> bool:
    return abs(a - b) <= atol + rtol * max(abs(a), abs(b))


class IndependentErrorModel(BaseModel):
    """Paper A mixture of discrete jump channels.

    Likelihood:
        P(y | yhat) = (1 - eps) if y = yhat, else eps * P_err(y | yhat, Z)
    P_err is a mixture of scale-drift, carry, geometric slip, and register leakage.
    Execution abort uses a 2^{-32} penalty.
    """
    model_config = ConfigDict(frozen=True)

    id: str = "ERR_PAPER_A_DISCRETE_V1"
    base_error_rate: float = Field(default=0.05, ge=0.0, le=0.5)
    positional_base: int = Field(default=10, ge=2)
    extra_scale_bases: tuple[int, ...] = (60,)  # keep sexagesimal detectable for companion tests
    slip_gamma: float = Field(default=0.5, gt=0.0, lt=1.0)
    fail_log_p: float = Field(default=-32.0 * math.log(2.0))  # ln(2^{-32})
    # Mixture weights over the four error supports (Paper A compound mixture).
    pi_drift: float = 0.25
    pi_carry: float = 0.25
    pi_slip: float = 0.35
    pi_reg: float = 0.15
    positional_shift_penalty_bits: float = 3.0
    substitution_penalty_bits: float = 4.0
    general_error_penalty_bits: float = 8.0

    def _bases(self) -> tuple[int, ...]:
        seen: list[int] = []
        for b in (self.positional_base, *self.extra_scale_bases):
            if b not in seen:
                seen.append(b)
        return tuple(seen)

    def _slip_prob(self, abs_diff: float) -> float:
        """Two-sided geometric on Z \\ {0}: P(k) = ((1-γ)/(2γ)) γ^{|k|}."""
        k = max(1, int(round(abs_diff)))
        g = self.slip_gamma
        return ((1.0 - g) / (2.0 * g)) * (g ** k)

    def evaluate_residual(
        self,
        predicted: Any,
        observed: Any,
        line: int,
        column: int,
        latents: Sequence[Any] = (),
    ) -> tuple[float, Optional[InferredScribalError]]:
        """Return natural-log likelihood of one cell and an optional error diagnosis."""
        if observed is None:
            return 0.0, None

        if predicted is None:
            err = InferredScribalError(
                line=line, column=column,
                error_type=ErrorType.EXECUTION_FAILURE,
                true_predicted_val=None, observed_val=observed,
                log_likelihood=self.fail_log_p,
                description=f"Execution abort (bot) on observed {observed}",
            )
            return self.fail_log_p, err

        pred_f = _as_float(predicted)
        obs_f = _as_float(observed)
        eps = min(max(self.base_error_rate, 1e-12), 1.0 - 1e-12)

        if pred_f is None or obs_f is None:
            log_p = math.log(max(eps * 1e-6, 1e-16))
            err = InferredScribalError(
                line=line, column=column,
                error_type=ErrorType.UNKNOWN,
                true_predicted_val=predicted, observed_val=observed,
                log_likelihood=log_p,
                description="Non-numeric residual",
            )
            return log_p, err

        if _nearly_equal(pred_f, obs_f):
            log_p = math.log(1.0 - eps)
            return log_p, None

        p_err = 0.0
        err_type = ErrorType.ARITHMETIC_SLIP
        desc = f"Arithmetic slip: observed {observed} vs predicted {predicted}"

        if pred_f != 0.0:
            ratio = obs_f / pred_f
            for b in self._bases():
                if _nearly_equal(ratio, float(b)) or _nearly_equal(ratio, 1.0 / float(b)):
                    p_err += self.pi_drift * 0.5
                    err_type = ErrorType.POSITIONAL_SHIFT
                    desc = f"Scale drift (base {b}): observed {observed} vs predicted {predicted}"
                    break

        diff = obs_f - pred_f
        for b in self._bases():
            if _nearly_equal(abs(diff), float(b)):
                p_err += self.pi_carry * 0.5
                if err_type != ErrorType.POSITIONAL_SHIFT:
                    err_type = ErrorType.POSITIONAL_SHIFT
                    desc = f"carry slip (+/-{b}): observed {observed} vs predicted {predicted}"
                else:
                    desc = f"scale/carry (base {b}): observed {observed} vs predicted {predicted}"
                break

        leaked = False
        latent_vals = [_as_float(z) for z in latents]
        latent_vals = [z for z in latent_vals if z is not None]
        if latent_vals:
            for z in latent_vals:
                if _nearly_equal(obs_f, z) and not _nearly_equal(z, pred_f):
                    leaked = True
                    break
            if leaked:
                p_err += self.pi_reg / max(len(latent_vals), 1)
                err_type = ErrorType.REGISTER_LEAKAGE
                desc = f"Register leakage: observed {observed} matches latent scratch-pad"

        p_err += self.pi_slip * self._slip_prob(abs(diff))
        p_mix = max(eps * max(p_err, 1e-16), math.pow(2.0, -32))
        log_p = math.log(p_mix)

        err = InferredScribalError(
            line=line, column=column,
            error_type=err_type,
            true_predicted_val=predicted, observed_val=observed,
            log_likelihood=log_p,
            description=desc,
        )
        return log_p, err

    def score_sequence(
        self,
        predicted_vals: Sequence[Any],
        observed_vals: Sequence[Any],
        latent_rows: Optional[Sequence[Sequence[Any]]] = None,
    ) -> tuple[float, list[InferredScribalError]]:
        """Score a full column under the discrete channel (natural log)."""
        total_log_p = 0.0
        errors: list[InferredScribalError] = []
        for i, (pred, obs) in enumerate(zip(predicted_vals, observed_vals)):
            latents: Sequence[Any] = ()
            if latent_rows is not None and i < len(latent_rows):
                latents = latent_rows[i]
            log_p, err = self.evaluate_residual(pred, obs, line=i + 1, column=1, latents=latents)
            total_log_p += log_p
            if err is not None:
                errors.append(err)
        return total_log_p, errors
