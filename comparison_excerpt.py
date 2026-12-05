"""Two standalone routines from EurekaTrade's original forecast comparison.

The input window ends at the forecast origin. Its caller supplies aligned
covariates that were available by that origin.
"""

from typing import Any

import numpy as np


def supervised_table(window: dict[str, Any], horizon: int) -> dict[str, Any]:
    """Use matured returns only, with a horizon gap before interval calibration."""
    level = np.asarray(window["targets"][0], dtype=float)
    covariates = np.asarray(window["past_only_covariates"], dtype=float)
    if horizon < 1 or len(level) < 160 or not np.isfinite(level).all():
        raise ValueError("Need a positive horizon and 160 finite historical levels.")
    if covariates.size and (
        covariates.shape[1:] != (len(level),) or not np.isfinite(covariates).all()
    ):
        raise ValueError("Covariates must be finite and aligned.")
    daily = np.diff(level)
    positions = np.arange(60, len(level))
    columns = [
        level[positions] - level[positions - lag] for lag in (1, 2, 3, 5, 10, 20, 60)
    ]
    columns.extend(
        np.array([daily[t - lag : t].std() for t in positions]) for lag in (5, 20, 60)
    )
    for values in covariates:
        columns.append(values[positions])
        columns.extend(
            np.array([values[t - lag + 1 : t + 1].mean() for t in positions])
            for lag in (5, 20)
        )
    x = np.column_stack(columns)
    matured = positions[positions + horizon < len(level)]
    y = level[matured + horizon] - level[matured]
    split = int(len(y) * 0.7)
    train_end = split - horizon
    if train_end < 40 or len(y) - split < 20:
        raise ValueError("Insufficient training or calibration labels.")
    return {
        "horizon": horizon,
        "x_train": x[:train_end].tolist(),
        "y_train": y[:train_end].tolist(),
        "x_calibration": x[split : len(y)].tolist(),
        "y_calibration": y[split:].tolist(),
        "x_forecast": x[-1:].tolist(),
        "last_training_label_position": int(matured[train_end - 1] + horizon),
        "first_calibration_position": int(matured[split]),
        "last_calibration_label_position": int(matured[-1] + horizon),
    }


def paired_interval(
    errors: list[float], reference: list[float], *, seed: int = 0
) -> list[float]:
    """Descriptive 95% circular block-bootstrap interval for the paired MAE ratio."""
    values, baseline = np.asarray(errors), np.asarray(reference)
    if values.shape != baseline.shape or values.ndim != 1 or len(values) < 6:
        raise ValueError("Need at least six paired errors.")
    rng = np.random.default_rng(seed)
    block = 3
    starts = rng.integers(
        0, len(values), size=(5000, (len(values) + block - 1) // block)
    )
    indices = ((starts[..., None] + np.arange(block)) % len(values)).reshape(5000, -1)
    indices = indices[:, : len(values)]
    denominators = baseline[indices].mean(axis=1)
    if np.any(denominators <= 0):
        raise ValueError("Baseline resamples must have positive error.")
    return np.quantile(
        values[indices].mean(axis=1) / denominators, [0.025, 0.975]
    ).tolist()
