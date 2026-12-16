"""Verify hierarchical density clustering with fictional measurements.

Design Pattern:
    None.

Pattern Rationale:
    Tests specify the independent observable clustering contract.

Typical Usage:
    Run pytest tests/test_hdbscan_clustering.py.
"""

import numpy as np
import pandas as pd
import pytest
from sklearn.cluster import HDBSCAN
from sklearn.preprocessing import StandardScaler

from src.density_clustering import cluster_hdbscan_features
from src.pattern_detection import FEATURES


def feature_frame(values: list[float]) -> pd.DataFrame:
    """Create numerical features with one varying fictional measurement.

    Args:
        values: Fictional distinct-day counts.

    Returns:
        A feature frame with the shared schema.
    """
    frame = pd.DataFrame(
        {column: 1.0 for column in FEATURES}, index=range(len(values)),
    )
    frame["distinct_days_30d"] = values
    return frame


def test_full_rows_detect_clusters_and_keep_lineage():
    """Preserve repeated observations, index, strength and noise meaning."""
    frame = feature_frame([8, 1, 8, 1, 8, 1, 30])
    frame.index = [5, 5, 7, 1, 2, 8, 0]
    original = frame.copy()
    result = cluster_hdbscan_features(frame, min_cluster_size=3, min_samples=3)
    out = result.observations

    pd.testing.assert_frame_equal(frame, original)
    pd.testing.assert_frame_equal(out[list(FEATURES)], original)
    labels = out["hdbscan_cluster"].tolist()
    assert labels[0] == labels[2] == labels[4] >= 0
    assert labels[1] == labels[3] == labels[5] >= 0
    assert labels[0] != labels[1]
    assert labels[6] == -1
    assert out["hdbscan_noise"].tolist() == [False] * 6 + [True]
    assert out["hdbscan_membership"].tolist() == [1.0] * 6 + [0.0]
    assert out["hdbscan_status"].eq("scored").all()
    assert result.used_features == ("distinct_days_30d",)
    assert result.eligible_rows == 7
    assert result.unique_patterns == 3
    assert result.fit_rows == 7


def test_full_fit_matches_direct_hdbscan():
    """Compare full-row labels and strengths with the installed estimator."""
    values = [1, 1, 2, 3, 8, 8, 9, 10, 30]
    frame = feature_frame(values)
    direct = HDBSCAN(
        min_cluster_size=3, min_samples=3, n_jobs=1, copy=True,
    ).fit(
        StandardScaler().fit_transform(np.array(values).reshape(-1, 1))
    )
    out = cluster_hdbscan_features(
        frame, min_cluster_size=3, min_samples=3,
    ).observations
    # IDs themselves are arbitrary; compare partition and noise masks.
    expected, actual = direct.labels_, out["hdbscan_cluster"].to_numpy()
    np.testing.assert_array_equal(actual == -1, expected == -1)
    np.testing.assert_array_equal(
        actual[:, None] == actual[None, :],
        expected[:, None] == expected[None, :],
    )
    np.testing.assert_allclose(
        out["hdbscan_membership"].to_numpy(dtype=float),
        direct.probabilities_,
    )


def test_unique_patterns_are_not_frequency_equivalent():
    """Expose changed density and retain row multiplicity in the output."""
    frame = feature_frame([1] * 6 + [8] * 6 + [30])
    full = cluster_hdbscan_features(
        frame, min_cluster_size=3, min_samples=3,
    )
    distinct = cluster_hdbscan_features(
        frame, min_cluster_size=3, min_samples=3, unique_only=True,
    )
    assert full.fit_rows == 13
    assert distinct.fit_rows == 3
    assert len(distinct.observations) == 13
    assert full.observations["hdbscan_noise"].sum() == 1
    assert distinct.observations["hdbscan_noise"].all()


def test_shuffled_rows_keep_results():
    """Use canonical fitting order rather than arbitrary source row order."""
    frame = feature_frame([1, 1, 2, 3, 8, 8, 9, 10, 30])
    kwargs = {"min_cluster_size": 3, "min_samples": 3}
    baseline = cluster_hdbscan_features(frame, **kwargs).observations
    shuffled = cluster_hdbscan_features(
        frame.sample(frac=1, random_state=19), **kwargs,
    ).observations.sort_index()
    pd.testing.assert_frame_equal(baseline, shuffled)


def test_nonfinite_input_is_not_noise():
    """Abstain on missing or infinite rows without changing good rows."""
    frame = feature_frame([1, 1, 1, 8, 8, 8, np.nan, np.inf, -np.inf])
    frame["distinct_days_30d"] = frame["distinct_days_30d"].astype("Float64")
    out = cluster_hdbscan_features(
        frame, min_cluster_size=3, min_samples=3,
    ).observations
    assert out["hdbscan_status"].iloc[:6].eq("scored").all()
    assert out["hdbscan_status"].iloc[6:].eq("insufficient_coverage").all()
    assert out.iloc[6:][[
        "hdbscan_cluster", "hdbscan_noise", "hdbscan_membership",
    ]].isna().all().all()


@pytest.mark.parametrize("values,unique,status", [
    ([], False, "insufficient_samples"),
    ([1, 2], False, "insufficient_samples"),
    ([1, 1, 1, 1], False, "no_feature_variation"),
    ([1, np.nan, np.inf], False, "insufficient_coverage"),
    ([1, 1, 8, 8], True, "insufficient_unique_patterns"),
])
def test_unavailable_clustering(values, unique, status):
    """Separate insufficient samples, coverage, variation and patterns.

    Args:
        values: Synthetic measurements.
        unique: Whether to collapse repeated patterns.
        status: Expected reason for withholding a result.
    """
    result = cluster_hdbscan_features(
        feature_frame(values), min_cluster_size=3, min_samples=3,
        unique_only=unique,
    )
    out = result.observations
    assert len(out) == len(values)
    assert out["hdbscan_status"].eq(status).all()
    assert out[[
        "hdbscan_cluster", "hdbscan_noise", "hdbscan_membership",
    ]].isna().all().all()
    assert result.fit_rows == 0


@pytest.mark.parametrize("kwargs", [
    {"min_cluster_size": 1}, {"min_cluster_size": True},
    {"min_cluster_size": 2.5}, {"min_samples": 0},
    {"min_samples": False}, {"min_samples": 1.5},
    {"unique_only": "yes"},
])
def test_invalid_configuration(kwargs: dict):
    """Reject invalid thresholds and representation flags.

    Args:
        kwargs: Invalid configuration.
    """
    with pytest.raises(ValueError):
        cluster_hdbscan_features(feature_frame([1, 2, 3]), **kwargs)


def test_invalid_schema():
    """Reject unsafe, missing, duplicate, text and result fields."""
    frame = feature_frame([1, 2, 3])
    candidates = [
        frame.drop(columns=[FEATURES[0]]),
        pd.concat([frame, frame[[FEATURES[0]]]], axis=1),
        frame.assign(plate="SYN_PLACEHOLDER"),
        frame.assign(distinct_days_30d=["1", "bad", "3"]),
        frame.assign(hdbscan_membership=0.0),
        frame.assign(distinct_days_30d=True),
        frame.assign(distinct_days_30d=1j),
    ]
    for candidate in candidates:
        with pytest.raises(ValueError):
            cluster_hdbscan_features(candidate)
    with pytest.raises(TypeError):
        cluster_hdbscan_features([1, 2, 3])


def test_minimum_cluster_size_and_sample_threshold():
    """Demonstrate sensitivity and distinguish all noise from abstention."""
    frame = feature_frame([1] * 6 + [8] * 6 + [30])
    small = cluster_hdbscan_features(
        frame, min_cluster_size=3, min_samples=3,
    ).observations
    large = cluster_hdbscan_features(
        frame, min_cluster_size=7, min_samples=3,
    ).observations
    assert small["hdbscan_noise"].sum() == 1
    assert large["hdbscan_noise"].all()
    assert large["hdbscan_status"].eq("scored").all()
    unavailable = cluster_hdbscan_features(
        frame, min_cluster_size=3, min_samples=14,
    ).observations
    assert unavailable["hdbscan_noise"].isna().all()
    assert unavailable["hdbscan_status"].eq("insufficient_samples").all()


def test_empty_feature_builder_schema():
    """Allow an empty feature table with object-typed schema columns."""
    result = cluster_hdbscan_features(pd.DataFrame(columns=FEATURES))
    assert result.observations.empty
    assert result.unique_patterns == 0
    assert result.fit_rows == 0


def test_unique_cluster_membership_maps_to_all_original_rows():
    """Keep distinct fitted clusters and their strengths across duplicates."""
    frame = feature_frame([8, 1, 2, 1, 9, 3, 10, 30, 8, 1])
    result = cluster_hdbscan_features(
        frame, min_cluster_size=3, min_samples=3, unique_only=True,
    )
    out = result.observations
    assert result.fit_rows == 7
    assert out["hdbscan_cluster"].nunique() >= 2
    assert out.loc[[0, 8], "hdbscan_cluster"].nunique() == 1
    assert out.loc[[1, 3, 9], "hdbscan_cluster"].nunique() == 1
    assert out.loc[[1, 3, 9], "hdbscan_membership"].nunique() == 1
    assert out["hdbscan_membership"].between(0, 1).all()


def test_partial_unique_coverage_preserves_missing_status():
    """Abstain on insufficient patterns without relabelling missing rows."""
    result = cluster_hdbscan_features(
        feature_frame([1, 1, 8, 8, np.nan]),
        min_cluster_size=3, min_samples=3, unique_only=True,
    )
    assert result.fit_rows == 0
    assert result.observations["hdbscan_status"].tolist() == [
        "insufficient_unique_patterns",
    ] * 4 + ["insufficient_coverage"]


def test_explicit_copy_setting_across_sklearn_versions(monkeypatch):
    """Pin the estimator's copy behavior independently of library defaults.

    Args:
        monkeypatch: Fixture for inspecting the real estimator configuration.
    """
    from src import density_clustering

    captured = {}

    def observed_estimator(**kwargs):
        captured.update(kwargs)
        return HDBSCAN(**kwargs)

    monkeypatch.setattr(density_clustering, "HDBSCAN", observed_estimator)
    cluster_hdbscan_features(
        feature_frame([1] * 4 + [8] * 4 + [30]),
        min_cluster_size=3, min_samples=3,
    )
    assert captured.get("copy") is True
