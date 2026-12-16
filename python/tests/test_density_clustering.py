"""Test density clustering on fictional feature patterns.

Design Pattern:
    None.

Pattern Rationale:
    Independent pytest functions specify observable behavior.

Typical Usage:
    Run pytest before and after changes to density clustering.
"""

import numpy as np
import pandas as pd
import pytest

from src.density_clustering import cluster_vehicle_day_features
from src.pattern_detection import FEATURES


def feature_frame(values: list[float]) -> pd.DataFrame:
    """Construct varied repeat-sighting counts with constant other fields.

    Args:
        values: Fictional distinct-day feature values.

    Returns:
        Synthetic feature table using the approved feature names.
    """
    frame = pd.DataFrame({column: 1.0 for column in FEATURES},
                         index=range(len(values)))
    frame["distinct_days_30d"] = values
    return frame


def test_clusters_noise_and_lineage():
    """Identify two clusters and an isolated pattern without changing rows."""
    frame = feature_frame([1, 1, 1, 8, 8, 8, 30])
    frame.index = [22, 5, 5, 7, 9, 3, 90]
    before = frame.copy(deep=True)

    result = cluster_vehicle_day_features(frame, eps=0.2, min_samples=3)
    out = result.observations

    assert out.index.equals(frame.index)
    pd.testing.assert_frame_equal(frame, before)
    pd.testing.assert_frame_equal(out[list(FEATURES)], before)
    assert out["dbscan_cluster"].tolist() == [0, 0, 0, 1, 1, 1, -1]
    assert out["dbscan_noise"].tolist() == [False] * 6 + [True]
    assert out["dbscan_status"].tolist() == ["scored"] * 7
    assert result.used_features == ("distinct_days_30d",)
    assert result.eligible_rows == 7
    assert result.unique_patterns == 3


@pytest.mark.parametrize("eps", [0.05, 0.2, 1.1, 10.0])
def test_weighted_duplicates_match_full_rows(eps: float):
    """Verify weighted unique fitting retains frequency and row membership.

    Args:
        eps: Standardized radius to compare.
    """
    frame = feature_frame([8, 1, 30, 8, 1, 1, 8, 2, 2, 2, 9, 9])
    full = cluster_vehicle_day_features(frame, eps=eps, min_samples=3)
    weighted = cluster_vehicle_day_features(
        frame, eps=eps, min_samples=3, weighted_unique=True,
    )
    pd.testing.assert_frame_equal(full.observations, weighted.observations)
    assert weighted.unique_patterns < weighted.eligible_rows


def test_weighted_duplicate_is_core():
    """Count repeated patterns as density, not just distinct coordinates."""
    frame = feature_frame([1, 1, 1, 1, 30])
    result = cluster_vehicle_day_features(
        frame, eps=0.05, min_samples=4, weighted_unique=True,
    )
    assert result.observations["dbscan_cluster"].tolist() == [0] * 4 + [-1]


def test_nonfinite_rows_are_unscored():
    """Keep unknown coverage distinct from noise and ordinary membership."""
    frame = feature_frame([1, 1, 1, 10, np.nan, np.inf, -np.inf])
    out = cluster_vehicle_day_features(
        frame, eps=0.1, min_samples=3,
    ).observations
    assert out["dbscan_cluster"].iloc[:4].tolist() == [0, 0, 0, -1]
    assert out["dbscan_cluster"].iloc[4:].isna().all()
    assert out["dbscan_noise"].iloc[4:].isna().all()
    assert out["dbscan_status"].iloc[4:].eq("insufficient_coverage").all()


@pytest.mark.parametrize("values,status", [
    ([], "insufficient_samples"),
    ([1, 2], "insufficient_samples"),
    ([1, 1, 1], "no_feature_variation"),
    ([1, np.nan, np.inf], "insufficient_coverage"),
])
def test_unavailable_clustering(values: list[float], status: str):
    """Abstain on empty, tiny, constant or insufficiently covered inputs.

    Args:
        values: Fictional input measurements.
        status: Expected reason for withholding clustering.
    """
    result = cluster_vehicle_day_features(
        feature_frame(values), eps=0.5, min_samples=3,
    )
    out = result.observations
    assert len(out) == len(values)
    assert out["dbscan_cluster"].isna().all()
    assert out["dbscan_noise"].isna().all()
    if status == "insufficient_coverage":
        assert out["dbscan_status"].eq(status).all()
    elif values:
        assert out["dbscan_status"].eq(status).all()


@pytest.mark.parametrize("kwargs", [
    {"eps": 0}, {"eps": float("nan")}, {"eps": float("inf")},
    {"eps": True}, {"min_samples": 1}, {"min_samples": 2.5},
    {"min_samples": True}, {"weighted_unique": "yes"},
])
def test_invalid_configuration(kwargs: dict):
    """Reject nonsensical clustering configurations.

    Args:
        kwargs: Invalid keyword configuration under test.
    """
    with pytest.raises(ValueError):
        cluster_vehicle_day_features(feature_frame([1, 2, 3]), **kwargs)


def test_reject_missing_duplicate_and_private_columns():
    """Prevent malformed schemas or raw plate fields from reaching output."""
    frame = feature_frame([1, 2, 3])
    missing = frame.drop(columns=[FEATURES[0]])
    duplicate = pd.concat([frame, frame[[FEATURES[0]]]], axis=1)
    unsafe = frame.assign(plate="SYN_PLACEHOLDER")
    for candidate in [missing, duplicate, unsafe]:
        with pytest.raises(ValueError):
            cluster_vehicle_day_features(candidate)


def test_reject_nonnumeric_features():
    """Reject text feature columns rather than guessing numeric meanings."""
    frame = feature_frame([1, 2, 3])
    frame["distinct_days_30d"] = ["1", "bad", "3"]
    with pytest.raises(ValueError):
        cluster_vehicle_day_features(frame)


def test_eps_sensitivity_and_repeatability():
    """Demonstrate distance sensitivity and deterministic assignments."""
    frame = feature_frame([1, 1, 1, 8, 8, 8, 30])
    small = cluster_vehicle_day_features(frame, eps=0.2, min_samples=3)
    large = cluster_vehicle_day_features(frame, eps=10.0, min_samples=3)
    repeated = cluster_vehicle_day_features(frame, eps=0.2, min_samples=3)
    assert small.observations["dbscan_noise"].sum() == 1
    assert large.observations["dbscan_noise"].sum() == 0
    pd.testing.assert_frame_equal(small.observations, repeated.observations)
    shuffled = frame.sample(frac=1, random_state=42)
    reordered = cluster_vehicle_day_features(
        shuffled, eps=0.2, min_samples=3,
    )
    pd.testing.assert_frame_equal(
        small.observations, reordered.observations.sort_index(),
    )


def test_all_scored_noise_is_not_unavailable():
    """Distinguish an all-noise fit from unscored observations."""
    out = cluster_vehicle_day_features(
        feature_frame([1, 8, 30]), eps=0.01, min_samples=2,
    ).observations
    assert out["dbscan_noise"].tolist() == [True, True, True]
    assert out["dbscan_status"].eq("scored").all()


def test_nullable_numeric_and_empty_schema():
    """Handle pandas missing numbers and empty feature-builder output."""
    frame = feature_frame([1, 1, 1, 8, np.nan])
    frame["distinct_days_30d"] = frame["distinct_days_30d"].astype("Float64")
    out = cluster_vehicle_day_features(frame, min_samples=3).observations
    assert out["dbscan_cluster"].iloc[-1] is pd.NA
    empty = pd.DataFrame(columns=FEATURES)
    assert cluster_vehicle_day_features(empty).observations.empty


def test_result_columns_are_not_overwritten():
    """Reject output field collisions so existing lineage is preserved."""
    frame = feature_frame([1, 2, 3]).assign(dbscan_cluster=-1)
    with pytest.raises(ValueError, match="already contains"):
        cluster_vehicle_day_features(frame)



def test_reject_non_dataframe():
    """Reject inputs that do not implement the feature-table contract."""
    with pytest.raises(TypeError, match="DataFrame"):
        cluster_vehicle_day_features([1, 2, 3])
