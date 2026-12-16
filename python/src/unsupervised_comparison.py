"""Compare four exploratory anomaly and density signals without voting.

Design Pattern:
    None.

Pattern Rationale:
    Reuse existing models and keep comparison separate from labelling.

Typical Usage:
    Compare historical synthetic vehicle-day feature observations.
"""

from itertools import combinations

import pandas as pd

from src.density_clustering import (
    cluster_hdbscan_features,
    cluster_vehicle_day_features,
)
from src.pattern_detection import FEATURES, score_anomalies, score_lof_anomalies

METHODS = ("isolation_forest", "lof", "dbscan", "hdbscan")
_RESULT_COLUMNS = {
    f"{method}_{field}" for method in METHODS for field in ("flag", "status")
}
_MODEL_COLUMNS = {
    "anomaly_score", "anomaly_suspicious", "model_status",
    "lof_score", "lof_suspicious", "lof_status",
    "dbscan_cluster", "dbscan_noise", "dbscan_status",
    "hdbscan_cluster", "hdbscan_noise", "hdbscan_status", "hdbscan_membership",
}


def compare_unsupervised_methods(features: pd.DataFrame) -> pd.DataFrame:
    """Return aligned nullable anomaly and noise flags with statuses.

    Args:
        features: Pseudonymous historical vehicle-day feature table.

    Returns:
        Original rows with separate BooleanDtype flags and scoring statuses.
        NA means unavailable, not a negative prediction.

    Raises:
        TypeError: If features is not a DataFrame.
        ValueError: If the approved feature schema is invalid, contains
            raw identifiers, or already contains model output columns.

    Note:
        Every model uses its existing default configuration on the same
        observations. Results describe in-sample patterns only.
    """
    if not isinstance(features, pd.DataFrame):
        raise TypeError("Expected a pandas DataFrame")
    if (_RESULT_COLUMNS | _MODEL_COLUMNS).intersection(features.columns):
        raise ValueError("Input already contains model output columns")

    # DBSCAN validates the original schema and numeric types. Preserve its
    # positional mapping, then pass only approved numeric features to IF/LOF.
    dbscan = cluster_vehicle_day_features(features).observations
    hdbscan = cluster_hdbscan_features(features).observations
    matrix = features[list(FEATURES)].astype(float).reset_index(drop=True)
    references = (
        (score_anomalies(matrix), "anomaly_suspicious", "model_status"),
        (score_lof_anomalies(matrix), "lof_suspicious", "lof_status"),
        (dbscan, "dbscan_noise", "dbscan_status"),
        (hdbscan, "hdbscan_noise", "hdbscan_status"),
    )

    result = features.copy()
    for method, (reference, flag, status) in zip(METHODS, references):
        statuses = reference[status].to_numpy()
        flags = pd.array(reference[flag], dtype="boolean")
        flags[statuses != "scored"] = pd.NA
        result[f"{method}_flag"] = flags
        result[f"{method}_status"] = statuses
    return result


def _checked_flags(signals: pd.DataFrame) -> dict[str, pd.Series]:
    """Validate comparison outputs and return positionally aligned flags."""
    if not signals.columns.is_unique or not _RESULT_COLUMNS.issubset(
        signals.columns
    ):
        raise ValueError("Missing or duplicate comparison columns")
    flags = {}
    for method in METHODS:
        flag = signals[f"{method}_flag"].reset_index(drop=True)
        status = signals[f"{method}_status"].reset_index(drop=True)
        if not pd.api.types.is_bool_dtype(flag.dtype):
            raise ValueError("Comparison flags must be boolean")
        if status.isna().any() or not (
            flag.notna() == (status == "scored")
        ).all():
            raise ValueError("Flag availability must match scoring status")
        flags[method] = flag.astype("boolean")
    return flags


def _ratio(numerator: int, denominator: int) -> float:
    """Return an undefined fraction when its denominator is zero."""
    return numerator / denominator if denominator else float("nan")


def summarize_model_signals(signals: pd.DataFrame) -> pd.DataFrame:
    """Summarize scoring coverage and positive flags by method.

    Args:
        signals: Aligned output of compare_unsupervised_methods.

    Returns:
        One row per method with counts, coverage, positive flag fraction
        among scored rows, and a deterministic status-count breakdown.

    Raises:
        ValueError: If signal columns or flag/status consistency are invalid.
    """
    rows = []
    for method, flags in _checked_flags(signals).items():
        total = len(flags)
        scored = int(flags.notna().sum())
        flagged = int(flags.sum())
        counts = signals[f"{method}_status"].value_counts().sort_index()
        rows.append({
            "method": method,
            "total_rows": total,
            "scored_rows": scored,
            "unscored_rows": total - scored,
            "coverage": _ratio(scored, total),
            "flagged_rows": flagged,
            "flag_fraction": _ratio(flagged, scored),
            "status_counts": ";".join(f"{key}:{n}" for key, n in counts.items()),
        })
    return pd.DataFrame(rows)


def summarize_pair_agreement(signals: pd.DataFrame) -> pd.DataFrame:
    """Compare binary flags only where both methods scored.

    Args:
        signals: Aligned output of compare_unsupervised_methods.

    Returns:
        Six unordered method pairs with shared coverage, four binary
        contingency counts, agreement, and positive-set Jaccard overlap.
        Agreement is undefined without common scored rows; Jaccard is
        undefined if neither method flags a common observation.

    Raises:
        ValueError: If signal columns or flag/status consistency are invalid.

    Note:
        Neither method is a reference truth. Agreement is not accuracy,
        and positive flags are not verified violations.
    """
    flags = _checked_flags(signals)
    rows = []
    for a, b in combinations(METHODS, 2):
        common = flags[a].notna() & flags[b].notna()
        first, second = flags[a][common], flags[b][common]
        count = int(common.sum())
        both = int((first & second).sum())
        only_a = int((first & ~second).sum())
        only_b = int((~first & second).sum())
        neither = count - both - only_a - only_b
        rows.append({
            "method_a": a,
            "method_b": b,
            "total_rows": len(signals),
            "common_scored_rows": count,
            "common_coverage": _ratio(count, len(signals)),
            "both_flagged": both,
            "only_a": only_a,
            "only_b": only_b,
            "neither": neither,
            "agreement": _ratio(both + neither, count),
            "positive_jaccard": _ratio(both, both + only_a + only_b),
        })
    return pd.DataFrame(rows)
