"""Explore density clusters in vehicle-day observations.

Keep exploratory clustering independent of the academic anomaly models.
Cluster numbers and noise describe feature density, not parking violations.

Design Pattern:
    None.

Pattern Rationale:
    A focused function isolates clustering from feature extraction and
    downstream pseudo-labelling.

Typical Usage:
    Cluster an already prepared, pseudonymous historical feature table.
    Compare full-row and frequency-weighted unique-pattern clustering.
"""

from dataclasses import dataclass
from numbers import Integral, Real

import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler

from src.pattern_detection import FEATURES, PRIVATE

_OUTPUT_COLUMNS = ("dbscan_cluster", "dbscan_noise", "dbscan_status")


@dataclass(frozen=True)
class DBSCANResult:
    """Hold aligned clustering results and input diagnostics.

    Attributes:
        observations: Original rows with nullable cluster labels, noise
            indicators and scoring status.
        used_features: Nonconstant feature columns used for clustering.
        eligible_rows: Number of finite feature rows.
        unique_patterns: Number of distinct eligible feature patterns.
    """

    observations: pd.DataFrame
    used_features: tuple[str, ...]
    eligible_rows: int
    unique_patterns: int


def _validate_inputs(
    features: pd.DataFrame,
    eps: float,
    min_samples: int,
    weighted_unique: bool,
) -> None:
    """Require a safe feature schema and finite density parameters."""
    if not isinstance(features, pd.DataFrame):
        raise TypeError("Expected a pandas DataFrame")
    if not features.columns.is_unique:
        raise ValueError("Duplicate feature columns")
    if {str(name).lower() for name in features.columns} & PRIVATE:
        raise ValueError("Input contains private raw identifier columns")
    if not set(FEATURES).issubset(features.columns):
        raise ValueError("Missing approved parking features")
    if set(_OUTPUT_COLUMNS).intersection(features.columns):
        raise ValueError("Input already contains DBSCAN result columns")
    if (
        not isinstance(eps, Real)
        or isinstance(eps, (bool, np.bool_))
        or not np.isfinite(eps)
        or eps <= 0
    ):
        raise ValueError("eps must be a positive finite number")
    if (
        not isinstance(min_samples, Integral)
        or isinstance(min_samples, (bool, np.bool_))
        or min_samples < 2
    ):
        raise ValueError("min_samples must be an integer of at least two")
    if not isinstance(weighted_unique, bool):
        raise ValueError("weighted_unique must be a boolean")
    if not features.empty:
        for column in FEATURES:
            dtype = features[column].dtype
            if (
                not pd.api.types.is_numeric_dtype(dtype)
                or pd.api.types.is_bool_dtype(dtype)
                or pd.api.types.is_complex_dtype(dtype)
            ):
                raise ValueError("Approved features must be real numeric data")


def _labels_for_patterns(
    patterns: np.ndarray,
    counts: np.ndarray,
    *,
    eps: float,
    min_samples: int,
    weighted_unique: bool,
) -> np.ndarray:
    """Fit DBSCAN in canonical order with a common frequency-aware scaler."""
    scaled = StandardScaler().fit(
        patterns, sample_weight=counts,
    ).transform(patterns)
    model = DBSCAN(eps=eps, min_samples=min_samples, metric="euclidean")
    if weighted_unique:
        return model.fit_predict(scaled, sample_weight=counts)

    full_rows = np.repeat(scaled, counts, axis=0)
    full_labels = model.fit_predict(full_rows)
    starts = np.cumsum(counts) - counts
    return full_labels[starts]


def cluster_vehicle_day_features(
    features: pd.DataFrame,
    *,
    eps: float = 0.5,
    min_samples: int = 5,
    weighted_unique: bool = False,
) -> DBSCANResult:
    """Cluster historical observation features for exploratory analysis.

    Scale the approved varying features by frequency-aware means and
    variances. Fit DBSCAN using either all eligible rows or exact unique
    patterns with observation-frequency weights. Canonical pattern order
    reduces order-dependent border assignments. Map results by position,
    including when the input index contains duplicate values.

    Args:
        features: Pseudonymous vehicle-day features using the shared
            numerical feature schema.
        eps: Positive neighborhood radius in standardized Euclidean space.
        min_samples: Minimum number of observations, including the point
            itself, required for a dense neighborhood; at least two.
        weighted_unique: Collapse exact duplicates into weighted patterns.

    Returns:
        Aligned rows and diagnostics. Cluster -1 denotes scored noise.
        Unscored rows retain null cluster and noise fields; statuses
        distinguish insufficient samples, coverage and feature variation.

    Raises:
        TypeError: If features is not a DataFrame.
        ValueError: If the schema, numeric types or configuration are
            invalid or output fields already exist.

    Note:
        This is in-sample exploratory clustering, not a prospective model
        or an independently verified misconduct classifier. Missing values
        are not evidence of noise. No arrival or departure is inferred.
    """
    _validate_inputs(features, eps, min_samples, weighted_unique)
    out = features.copy()
    matrix = features[list(FEATURES)].to_numpy(dtype=float, na_value=np.nan)
    eligible = np.isfinite(matrix).all(axis=1)
    valid = matrix[eligible]
    eligible_rows = len(valid)
    varying = np.any(valid != valid[0], axis=0) if eligible_rows else (
        np.zeros(len(FEATURES), dtype=bool)
    )
    used = tuple(
        column for column, varies in zip(FEATURES, varying) if varies
    )
    patterns, inverse, counts = np.unique(
        valid[:, varying], axis=0, return_inverse=True, return_counts=True,
    )
    unique_patterns = len(patterns)

    labels = pd.array([pd.NA] * len(out), dtype="Int64")
    noise = pd.array([pd.NA] * len(out), dtype="boolean")
    status = np.full(len(out), "insufficient_coverage", dtype=object)
    if len(out) < min_samples:
        status[:] = "insufficient_samples"
    elif eligible_rows >= min_samples:
        if not used:
            status[eligible] = "no_feature_variation"
        else:
            pattern_labels = _labels_for_patterns(
                patterns, counts, eps=eps, min_samples=min_samples,
                weighted_unique=weighted_unique,
            )
            row_labels = pattern_labels[inverse]
            labels[eligible] = row_labels
            noise[eligible] = row_labels == -1
            status[eligible] = "scored"

    out["dbscan_cluster"] = labels
    out["dbscan_noise"] = noise
    out["dbscan_status"] = status
    return DBSCANResult(out, used, eligible_rows, unique_patterns)
