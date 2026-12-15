"""Verify the supervised comparative experiment.

Design Pattern:
    None.

Pattern Rationale:
    Independent tests verify experimental integrity,
    temporal separation and reproducibility.

Typical Usage:
    Run with pytest before conducting comparative
    supervised learning experiments.
"""

import pandas as pd

from src.pattern_detection import (
    build_vehicle_day_features,
)
from src.supervised_experiment import (
    run_supervised_experiment,
)
from src.synthetic_data import (
    SyntheticConfig,
    generate_synthetic_data,
)


def test_future_observations_do_not_change_past_features():
    """Verify that future observations do not alter past features."""

    data = generate_synthetic_data(
        SyntheticConfig(
            days=90,
            seed=42,
        )
    )

    cutoff = pd.Timestamp(
        "2026-12-31",
        tz="America/Edmonton",
    )

    historical_checks = data.checks.loc[
        data.checks["check_at"] < cutoff
        ].copy()

    historical_sightings = data.sightings.loc[
        data.sightings["check_id"].isin(
            historical_checks["check_id"]
        )
    ].copy()

    historical_features = build_vehicle_day_features(
        historical_checks,
        historical_sightings,
    )

    full_features = build_vehicle_day_features(
        data.checks,
        data.sightings,
    )

    historical_from_full = full_features.loc[
        full_features["day"] < "2026-12-31"
        ].copy()

    sort_columns = ["vehicle_id", "day"]

    pd.testing.assert_frame_equal(
        historical_features.sort_values(
            sort_columns
        ).reset_index(drop=True),
        historical_from_full.sort_values(
            sort_columns
        ).reset_index(drop=True),
    )


def test_run_supervised_experiment():
    """Verify all four classifiers complete the experiment."""

    config = SyntheticConfig(
        days=90,
        seed=42,
        one_check_probability=0.25,
        third_check_probability=0.25,
        complaint_probability=0.25,
        occupancy_rate=0.65,
    )

    results = run_supervised_experiment(
        config,
        training_days=60,
        random_state=42,
    )

    expected_models = {
        "majority",
        "decision_tree",
        "bagging",
        "random_forest",
    }

    assert set(results) == expected_models

    for model_results in results.values():
        assert set(model_results) == {
            "train",
            "test",
            "generalization_gap",
        }

        assert model_results["train"]["sample_count"] > 0
        assert model_results["test"]["sample_count"] > 0

        assert set(model_results["train"]["metrics"]) == {
            "accuracy",
            "precision",
            "recall",
            "f1",
        }
