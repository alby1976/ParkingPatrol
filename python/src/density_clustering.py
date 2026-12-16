"""Explore density clusters in vehicle-day observations.

Keep exploratory clustering independent of the academic anomaly models.
DBSCAN and HDBSCAN describe feature density, not parking violations.

Design Pattern:
    None.

Pattern Rationale:
    A focused function isolates clustering from feature extraction and
    downstream pseudo-labelling.

Typical Usage:
    Cluster an already prepared, pseudonymous historical feature table.
    Compare full-row, weighted DBSCAN and hierarchical clustering.
"""

from dataclasses import dataclass
from numbers import Integral, Real

import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN, HDBSCAN
from sklearn.preprocessing import StandardScaler

from src.pattern_detection import FEATURES, PRIVATE

_OUTPUT_COLUMNS = ("dbscan_cluster", "dbscan_noise", "dbscan_status")
_HDBSCAN_COLUMNS = (
    "hdbscan_cluster", "hdbscan_noise", "hdbscan_status", "hdbscan_membership",
)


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


@dataclass(frozen=True)
class HDBSCANResult:
    """Hold aligned hierarchical clusters and representation diagnostics.

    Attributes:
        observations: Original rows with nullable cluster, noise, membership
            strength and scoring status.
        used_features: Nonconstant feature columns used in the analysis.
        eligible_rows: Number of finite observation rows.
        unique_patterns: Number of distinct eligible patterns.
        fit_rows: Number of rows actually supplied to HDBSCAN; zero on
            abstention.
    """

    observations: pd.DataFrame
    used_features: tuple[str, ...]
    eligible_rows: int
    unique_patterns: int
    fit_rows: int


def _validate_schema(features: pd.DataFrame, outputs: tuple[str, ...]) -> None:
    """Protect source columns and restrict the numerical feature schema."""
    if not isinstance(features, pd.DataFrame):
        raise TypeError("Expected a pandas DataFrame")
    if not features.columns.is_unique:
        raise ValueError("Duplicate feature columns")
    if {str(name).lower() for name in features.columns} & PRIVATE:
        raise ValueError("Input contains private raw identifier columns")
    if not set(FEATURES).issubset(features.columns):
        raise ValueError("Missing approved parking features")
    if set(outputs).intersection(features.columns):
        raise ValueError("Input already contains clustering result columns")

def _validate_inputs(
    features: pd.DataFrame,
    eps: float,
    min_samples: int,
    weighted_unique: bool,
) -> None:
    """Require a safe feature schema and finite density parameters."""
    _validate_schema(features, _OUTPUT_COLUMNS)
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
    _validate_numeric(features)


def _validate_numeric(features: pd.DataFrame) -> None:
    """Require real numerical measurements when observations exist."""
    if not features.empty:
        for column in FEATURES:
            dtype = features[column].dtype
            if (
                not pd.api.types.is_numeric_dtype(dtype)
                or pd.api.types.is_bool_dtype(dtype)
                or pd.api.types.is_complex_dtype(dtype)
            ):
                raise ValueError("Approved features must be real numeric data")


def _prepare_patterns(
    features: pd.DataFrame,
) -> tuple[np.ndarray, tuple[str, ...], np.ndarray, np.ndarray, np.ndarray]:
    """Share finite-row filtering and canonical pattern order across models."""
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
    return eligible, used, patterns, inverse, counts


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
    eligible, used, patterns, inverse, counts = _prepare_patterns(features)
    eligible_rows = len(inverse)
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


def cluster_hdbscan_features(
    features: pd.DataFrame,
    *,
    min_cluster_size: int = 5,
    min_samples: int = 5,
    unique_only: bool = False,
) -> HDBSCANResult:
    """Explore hierarchical density on historical observation features.

    Preserve observation frequencies by default. The optional unique-only
    experiment gives each pattern equal density weight, which is NOT
    equivalent to fitting the original rows. Both representations use the
    same frequency-aware scaler for comparability.

    Args:
        features: Pseudonymous vehicle-day table with approved numeric fields.
        min_cluster_size: Minimum number of fitted samples in a cluster.
        min_samples: Neighborhood sample count including the point itself.
        unique_only: Fit unweighted unique patterns instead of all rows.

    Returns:
        Original rows with nullable cluster, noise, membership and status
        columns, along with eligibility and representation diagnostics.

    Raises:
        TypeError: If features is not a DataFrame.
        ValueError: If schema, numeric fields or configuration is invalid.

    Note:
        Membership strength is not a probability of a violation. Noise
        (-1) is distinct from unscored rows. This fits in-sample only;
        there is no future-point scoring or enforcement integration.
    """
    _validate_schema(features, _HDBSCAN_COLUMNS)
    for value, lower, name in (
        (min_cluster_size, 2, "min_cluster_size"),
        (min_samples, 1, "min_samples"),
    ):
        if (
            not isinstance(value, Integral)
            or isinstance(value, (bool, np.bool_))
            or value < lower
        ):
            raise ValueError(f"{name} must be an integer of at least {lower}")
    if not isinstance(unique_only, bool):
        raise ValueError("unique_only must be a boolean")
    _validate_numeric(features)

    out = features.copy()
    eligible, used, patterns, inverse, counts = _prepare_patterns(features)
    eligible_rows = len(inverse)
    unique_patterns = len(patterns)
    labels = pd.array([pd.NA] * len(out), dtype="Int64")
    noise = pd.array([pd.NA] * len(out), dtype="boolean")
    membership = pd.array([pd.NA] * len(out), dtype="Float64")
    status = np.full(len(out), "insufficient_coverage", dtype=object)
    minimum = max(min_cluster_size, min_samples)
    fit_rows = 0

    if len(out) < minimum:
        status[:] = "insufficient_samples"
    elif eligible_rows >= minimum:
        if not used:
            status[eligible] = "no_feature_variation"
        elif unique_only and unique_patterns < minimum:
            status[eligible] = "insufficient_unique_patterns"
        else:
            scaled = StandardScaler().fit(
                patterns, sample_weight=counts,
            ).transform(patterns)
            fit = scaled if unique_only else np.repeat(scaled, counts, axis=0)
            model = HDBSCAN(
                min_cluster_size=min_cluster_size, min_samples=min_samples,
                metric="euclidean", cluster_selection_method="eom",
                allow_single_cluster=False, n_jobs=1, copy=True,
            ).fit(fit)
            fit_rows = len(fit)
            if unique_only:
                row_labels = model.labels_[inverse]
                strengths = model.probabilities_[inverse]
            else:
                # Reverse canonical sorting positionally, without collapsing
                # tied rows or assuming that duplicate labels agree.
                order = np.argsort(inverse, kind="stable")
                row_labels = np.empty(eligible_rows, dtype=int)
                strengths = np.empty(eligible_rows, dtype=float)
                row_labels[order] = model.labels_
                strengths[order] = model.probabilities_
            labels[eligible] = row_labels
            noise[eligible] = row_labels == -1
            membership[eligible] = strengths
            status[eligible] = "scored"

    out["hdbscan_cluster"] = labels
    out["hdbscan_noise"] = noise
    out["hdbscan_status"] = status
    out["hdbscan_membership"] = membership
    return HDBSCANResult(out, used, eligible_rows, unique_patterns, fit_rows)
