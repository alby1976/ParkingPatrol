"""Test exploratory model comparison using fictional feature records."""

import numpy as np
import pandas as pd
import pytest

from src.density_clustering import (
    cluster_hdbscan_features,
    cluster_vehicle_day_features,
)
from src.pattern_detection import FEATURES, score_anomalies, score_lof_anomalies
from src.unsupervised_comparison import (
    METHODS,
    compare_unsupervised_methods,
    summarize_model_signals,
    summarize_pair_agreement,
)


def _features():
    """Create varied features, duplicate indexes and one unavailable row."""
    frame = pd.DataFrame({
        column: np.arange(31, dtype=float) + i
        for i, column in enumerate(FEATURES)
    }, index=[1] * 31)
    frame.iloc[-1, 0] = np.nan
    return frame


def _signals():
    """Create known positives, negatives and abstentions."""
    values = {
        "isolation_forest": [True, True, False, False, pd.NA],
        "lof": [True, False, True, pd.NA, True],
        "dbscan": [False, False, False, pd.NA, pd.NA],
        "hdbscan": [pd.NA, pd.NA, pd.NA, False, False],
    }
    frame = pd.DataFrame()
    for name, flags in values.items():
        frame[f"{name}_flag"] = pd.array(flags, dtype="boolean")
        frame[f"{name}_status"] = [
            "insufficient_coverage" if pd.isna(flag) else "scored"
            for flag in flags
        ]
    return frame


def test_matches_existing_models():
    """Compare aligned results to each independent model implementation."""
    features = _features()
    original = features.copy()
    result = compare_unsupervised_methods(features)
    assert result.index.equals(features.index)
    pd.testing.assert_frame_equal(features, original)
    refs = [
        (score_anomalies(features), "anomaly_suspicious", "model_status"),
        (score_lof_anomalies(features), "lof_suspicious", "lof_status"),
        (cluster_vehicle_day_features(features).observations,
         "dbscan_noise", "dbscan_status"),
        (cluster_hdbscan_features(features).observations,
         "hdbscan_noise", "hdbscan_status"),
    ]
    for name, (ref, flag, status) in zip(METHODS, refs):
        expected = pd.array(ref[flag], dtype="boolean")
        expected[ref[status].to_numpy() != "scored"] = pd.NA
        pd.testing.assert_extension_array_equal(
            result[f"{name}_flag"].array, expected
        )
        assert result[f"{name}_status"].tolist() == ref[status].tolist()
        assert result[f"{name}_flag"].notna().sum() == 30


def test_lof_abstention_is_not_negative():
    """Keep duplicate-neighborhood abstentions separate from non-noise."""
    features = _features().iloc[:25].copy()
    features.iloc[:23] = 1
    result = compare_unsupervised_methods(features)
    assert result.lof_flag.isna().all()
    assert set(result.lof_status) == {"duplicate_neighborhood"}
    assert result.isolation_forest_flag.notna().all()


@pytest.mark.parametrize("size", [0, 3])
def test_small_inputs(size):
    """Preserve rows when no method has sufficient observations."""
    result = compare_unsupervised_methods(_features().iloc[:size])
    for name in METHODS:
        assert result[f"{name}_flag"].isna().all()
    summary = summarize_model_signals(result)
    assert (summary.scored_rows == 0).all()
    assert summary.flag_fraction.isna().all()
    assert summarize_pair_agreement(result).agreement.isna().all()


@pytest.mark.parametrize("column", ["plate", "lof_flag", "model_status"])
def test_reject_unsafe_or_colliding_columns(column):
    """Do not overwrite existing signals or retain private raw identifiers."""
    with pytest.raises(ValueError):
        compare_unsupervised_methods(_features().assign(**{column: 1}))


def test_model_summary():
    """Distinguish coverage from the positive fraction among scored rows."""
    result = summarize_model_signals(_signals()).set_index("method")
    row = result.loc["lof"]
    assert row.total_rows == 5
    assert row.scored_rows == 4
    assert row.unscored_rows == 1
    assert row.coverage == pytest.approx(0.8)
    assert row.flagged_rows == 3
    assert row.flag_fraction == pytest.approx(0.75)
    assert "insufficient_coverage:1" in row.status_counts


def test_pair_summary():
    """Exclude abstentions from agreement and positive Jaccard denominators."""
    result = summarize_pair_agreement(_signals()).set_index(
        ["method_a", "method_b"]
    )
    assert len(result) == 6
    row = result.loc[("isolation_forest", "lof")]
    assert row.common_scored_rows == 3
    assert row.common_coverage == pytest.approx(0.6)
    assert (row.both_flagged, row.only_a, row.only_b, row.neither) == (1, 1, 1, 0)
    assert row.agreement == pytest.approx(1 / 3)
    assert row.positive_jaccard == pytest.approx(1 / 3)
    no_common = result.loc[("dbscan", "hdbscan")]
    assert no_common.common_scored_rows == 0
    assert pd.isna(no_common.agreement)
    assert pd.isna(no_common.positive_jaccard)
    neither = result.loc[("isolation_forest", "hdbscan")]
    assert neither.agreement == 1
    assert pd.isna(neither.positive_jaccard)


def test_inconsistent_status_rejected():
    """Reject a non-null flag presented as an unscored observation."""
    signals = _signals()
    signals.loc[0, "lof_status"] = "insufficient_coverage"
    with pytest.raises(ValueError, match="status"):
        summarize_model_signals(signals)


def test_nullable_numeric_and_constant_input():
    """Preserve missing cells and abstain on identical eligible patterns."""
    features = pd.DataFrame({
        column: pd.array([1] * 24 + [pd.NA], dtype="Int64")
        for column in FEATURES
    })
    result = compare_unsupervised_methods(features)
    for method in METHODS:
        assert result[f"{method}_flag"].isna().all()
        assert "no_feature_variation" in set(result[f"{method}_status"])


@pytest.mark.parametrize("invalid", ["nonframe", "missing", "nonnumeric"])
def test_invalid_feature_schema(invalid):
    """Reuse existing density validation before fitting any model."""
    features = _features()
    if invalid == "nonframe":
        with pytest.raises(TypeError):
            compare_unsupervised_methods([])
    else:
        if invalid == "missing":
            features = features.drop(columns=[FEATURES[0]])
        else:
            features[FEATURES[0]] = "not numeric"
        with pytest.raises(ValueError):
            compare_unsupervised_methods(features)


@pytest.mark.parametrize("invalid", ["missing", "numeric", "null_status"])
def test_invalid_comparison_schema(invalid):
    """Do not silently coerce invalid signal data into binary predictions."""
    signals = _signals()
    if invalid == "missing":
        signals = signals.drop(columns=["lof_flag"])
    elif invalid == "numeric":
        signals["lof_flag"] = 2
    else:
        signals.loc[0, "lof_status"] = None
    with pytest.raises(ValueError):
        summarize_pair_agreement(signals)
