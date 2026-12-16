"""Test aggregate-only reporting for synthetic DBSCAN experiments.

Design Pattern:
    None.

Pattern Rationale:
    Small synthetic experiments exercise the real reporting pipeline.

Typical Usage:
    Run pytest tests/test_build_dbscan_report.py.
"""

import matplotlib.pyplot as plt
import pandas as pd

from reports.build_dbscan_report import (
    collect_dbscan_sensitivity,
    create_dbscan_noise_chart,
)
from src.synthetic_data import SyntheticConfig


def test_collect_dbscan_sensitivity():
    """Compare identical synthetic rows and conserve observation counts."""
    config = SyntheticConfig(days=10, seed=120)
    results = collect_dbscan_sensitivity(
        [config], eps_values=(0.25, 1.0), min_samples_values=(3, 5),
    )

    assert len(results) == 4
    assert results["seed"].eq(120).all()
    assert set(results["eps"]) == {0.25, 1.0}
    assert results["eligible_rows"].eq(results["scored_rows"]).all()
    assert results["unique_patterns"].lt(results["eligible_rows"]).all()
    assert results["scored_rows"].eq(
        results["noise_rows"] + results["clustered_rows"],
    ).all()
    assert results["weighted_noise_rows"].eq(results["noise_rows"]).all()
    assert results["weighted_cluster_count"].eq(results["cluster_count"]).all()
    assert results["label_disagreements"].eq(0).all()
    assert not {"vehicle_id", "day", "plate"}.intersection(results.columns)


def test_dbscan_chart_uses_report_values():
    """Show all tested radius values and the correct noise fractions."""
    results = pd.DataFrame({
        "seed": [120, 120],
        "one_check_probability": [0.25, 0.25],
        "min_samples": [5, 5],
        "eps": [0.25, 1.0],
        "noise_fraction": [0.4, 0.1],
        "weighted_noise_fraction": [0.4, 0.1],
    })
    figure = create_dbscan_noise_chart(results)
    try:
        assert len(figure.axes) == 1
        lines = figure.axes[0].lines
        assert len(lines) == 2
        for line in lines:
            assert list(line.get_xdata()) == [0.25, 1.0]
            assert list(line.get_ydata()) == [0.4, 0.1]
        assert "synthetic" in figure.axes[0].get_title().lower()
    finally:
        plt.close(figure)


def test_report_cli_writes_aggregate_artifacts(tmp_path, monkeypatch):
    """Verify the command entry point writes reproducible report artifacts.

    Args:
        tmp_path: Isolated temporary output directory.
        monkeypatch: Pytest fixture for replacing command-line arguments.
    """
    import sys

    from reports.build_dbscan_report import main

    monkeypatch.setattr(sys, "argv", ["build_dbscan_report", "--output",
                                    str(tmp_path)])
    main()
    report = pd.read_csv(tmp_path / "dbscan_sensitivity.csv")
    assert len(report) == 108
    assert report["label_disagreements"].eq(0).all()
    assert set(report["seed"]) == {120, 42, 19}
    assert (tmp_path / "dbscan_sensitivity.png").stat().st_size > 0
