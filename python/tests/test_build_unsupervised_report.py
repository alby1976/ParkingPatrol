"""Verify aggregate exploratory model comparison reporting."""

import matplotlib.pyplot as plt
import pytest

from reports.build_unsupervised_report import (
    collect_unsupervised_results,
    create_comparison_chart,
)
from src.synthetic_data import SyntheticConfig
from src.unsupervised_comparison import METHODS


def test_collect_unsupervised_results():
    """Return complete method and pair summaries, without vehicle IDs."""
    configs = [
        SyntheticConfig(seed=42, days=10),
        SyntheticConfig(seed=19, days=10, third_check_probability=0.25),
    ]
    methods, pairs = collect_unsupervised_results(configs)
    assert len(methods) == 8
    assert len(pairs) == 12
    assert set(methods.method) == set(METHODS)
    assert set(methods.seed) == {42, 19}
    for frame in (methods, pairs):
        assert "vehicle_id" not in frame.columns
        assert frame.groupby("run_id").total_rows.nunique().eq(1).all()
    assert (methods.scored_rows + methods.unscored_rows == methods.total_rows).all()
    assert (pairs.common_scored_rows <= pairs.total_rows).all()
    assert (
        pairs.both_flagged + pairs.only_a + pairs.only_b + pairs.neither
        == pairs.common_scored_rows
    ).all()


def test_create_comparison_chart():
    """Plot three views and preserve undefined positive-overlap values."""
    methods, pairs = collect_unsupervised_results([SyntheticConfig(seed=42)])
    # Force one method to abstain in every run for a deterministic chart test.
    mask = methods.method == "lof"
    methods.loc[mask, ["coverage", "flagged_rows", "scored_rows"]] = 0
    methods.loc[mask, "flag_fraction"] = float("nan")
    pair_mask = (pairs.method_a == "lof") | (pairs.method_b == "lof")
    pairs.loc[pair_mask, ["positive_jaccard", "agreement"]] = float("nan")
    figure = create_comparison_chart(methods, pairs)
    try:
        assert len(figure.axes) == 3
        assert any("N/A" in t.get_text() for t in figure.axes[1].texts)
        assert any("N/A" in t.get_text() for t in figure.axes[2].texts)
        assert len(figure.axes[0].patches) == 4
    finally:
        plt.close(figure)


def test_empty_scenarios_rejected():
    """Require at least one synthetic scenario."""
    with pytest.raises(ValueError, match="scenario"):
        collect_unsupervised_results([])


def test_default_scenarios():
    """Preserve the predeclared short and longer experimental designs."""
    from reports.build_unsupervised_report import default_scenarios

    configs = default_scenarios()
    assert len(configs) == 21
    assert sum(c.days == 10 for c in configs) == 18
    assert sum(c.days == 90 for c in configs) == 3
    assert {c.seed for c in configs} == {120, 42, 19}
    assert len(set(configs)) == 21


def test_report_entrypoint(tmp_path, monkeypatch):
    """Write only aggregate CSVs and a chart from the report entry point."""
    import sys

    from reports import build_unsupervised_report as report

    monkeypatch.setattr(
        report, "default_scenarios", lambda: [SyntheticConfig(seed=19)]
    )
    monkeypatch.setattr(sys, "argv", ["report", "--output", str(tmp_path)])
    report.main()
    assert {path.name for path in tmp_path.iterdir()} == {
        "unsupervised_methods.csv",
        "unsupervised_pairs.csv",
        "unsupervised_comparison.png",
    }
    assert (tmp_path / "unsupervised_comparison.png").stat().st_size > 0
