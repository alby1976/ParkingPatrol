"""Test aggregate sensitivity reporting for hierarchical density clustering.

Design Pattern:
    None.

Pattern Rationale:
    Exercise reporting through small deterministic synthetic experiments.

Typical Usage:
    Run pytest tests/test_build_hdbscan_report.py.
"""

import matplotlib.pyplot as plt
import pandas as pd
import pytest

from reports.build_hdbscan_report import (
    collect_hdbscan_sensitivity,
    create_hdbscan_chart,
    main,
)
from src.synthetic_data import SyntheticConfig


def test_collect_hdbscan_sensitivity():
    """Conserve row counts and distinguish missing from disagreement."""
    report = collect_hdbscan_sensitivity(
        [SyntheticConfig(days=10, seed=120)],
        cluster_sizes=(3, 1000), sample_sizes=(3, 5),
    )
    assert len(report) == 4
    assert set(report["min_cluster_size"]) == {3, 1000}
    assert report["full_scored_rows"].eq(
        report["full_noise_rows"] + report["full_clustered_rows"]
    ).all()
    assert report["unique_scored_rows"].eq(
        report["unique_noise_rows"] + report["unique_clustered_rows"]
    ).all()
    assert report["common_scored_rows"].le(report["full_scored_rows"]).all()
    assert report["common_scored_rows"].le(report["unique_scored_rows"]).all()
    assert report["noise_disagreements"].dropna().le(
        report.loc[report["noise_disagreements"].notna(), "common_scored_rows"]
    ).all()
    unavailable = report[report["min_cluster_size"] == 1000]
    assert unavailable["full_fit_rows"].eq(0).all()
    assert unavailable["unique_fit_rows"].eq(0).all()
    assert unavailable["noise_disagreements"].isna().all()
    assert unavailable["adjusted_rand"].isna().all()
    assert unavailable["full_noise_fraction"].isna().all()
    assert not {"vehicle_id", "day", "plate"}.intersection(report.columns)


def test_hdbscan_chart_uses_paired_values():
    """Display actual averages and preserve missing noise as gaps."""
    results = pd.DataFrame({
        "one_check_probability": [0.25, 0.25],
        "min_cluster_size": [3, 5],
        "min_samples": [3, 3],
        "full_noise_fraction": [0.2, 0.4],
        "unique_noise_fraction": [0.5, float("nan")],
    })
    fig = create_hdbscan_chart(results)
    try:
        assert len(fig.axes) == 1
        lines = fig.axes[0].lines
        assert len(lines) == 2
        assert list(lines[0].get_xdata()) == [3, 5]
        assert list(lines[0].get_ydata()) == [0.2, 0.4]
        assert lines[1].get_ydata()[0] == 0.5
        assert pd.isna(lines[1].get_ydata()[1])
    finally:
        plt.close(fig)
    with pytest.raises(ValueError):
        create_hdbscan_chart(results.iloc[:0])


def test_report_cli(tmp_path, monkeypatch):
    """Write the default synthetic sensitivity artifacts.

    Args:
        tmp_path: Isolated temporary directory.
        monkeypatch: Fixture for replacing CLI arguments.
    """
    import sys

    monkeypatch.setattr(
        sys, "argv", ["build_hdbscan_report", "--output", str(tmp_path)],
    )
    main()
    report = pd.read_csv(tmp_path / "hdbscan_sensitivity.csv")
    assert len(report) == 108
    assert set(report["seed"]) == {120, 42, 19}
    assert (tmp_path / "hdbscan_sensitivity.png").stat().st_size > 0
