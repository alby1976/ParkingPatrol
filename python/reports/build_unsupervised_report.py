"""Generate aggregate four-method comparison reports on synthetic data.

Design Pattern:
    None.

Pattern Rationale:
    Reuse existing feature extraction, models and comparison functions.

Typical Usage:
    Run python -m reports.build_unsupervised_report from the python directory.
"""

import argparse
from collections.abc import Sequence
from itertools import product
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter

from src.pattern_detection import FEATURES, build_vehicle_day_features
from src.synthetic_data import SyntheticConfig, generate_synthetic_data
from src.unsupervised_comparison import (
    METHODS,
    compare_unsupervised_methods,
    summarize_model_signals,
    summarize_pair_agreement,
)


def default_scenarios() -> list[SyntheticConfig]:
    """Return the fixed short and longer synthetic comparison scenarios."""
    short = [
        SyntheticConfig(
            days=10, seed=seed, one_check_probability=probability,
            third_check_probability=extra, complaint_probability=extra,
        )
        for seed, probability, extra in product(
            (120, 42, 19), (0.0, 0.25, 0.75), (0.0, 0.25)
        )
    ]
    # The longer design matches the prior supervised simulation settings.
    return short + [
        SyntheticConfig(
            days=90, seed=seed, one_check_probability=0.25,
            third_check_probability=0.25, complaint_probability=0.25,
        )
        for seed in (120, 42, 19)
    ]


def collect_unsupervised_results(
    configs: Sequence[SyntheticConfig],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Collect method and pair summaries for each scenario.

    Args:
        configs: Synthetic data configurations, in reproducible run order.

    Returns:
        Method and pair DataFrames, each with run metadata and aggregate
        diagnostics. No per-vehicle records are exported.

    Raises:
        ValueError: If no scenario is supplied.
    """
    if not configs:
        raise ValueError("At least one synthetic scenario is required")
    methods, pairs = [], []
    for run_id, config in enumerate(configs, start=1):
        data = generate_synthetic_data(config)
        features = build_vehicle_day_features(data.checks, data.sightings)
        signals = compare_unsupervised_methods(features)
        matrix = features[list(FEATURES)]
        valid = matrix[np.isfinite(matrix).all(axis=1)]
        metadata = {
            "run_id": run_id,
            "seed": config.seed,
            "days": config.days,
            "capacity": config.capacity,
            "occupancy_rate": config.occupancy_rate,
            "one_check_probability": config.one_check_probability,
            "third_check_probability": config.third_check_probability,
            "complaint_probability": config.complaint_probability,
            "incomplete_probability": config.incomplete_probability,
            "checks": len(data.checks),
            "sightings": len(data.sightings),
            "eligible_rows": len(valid),
            "unique_patterns": len(valid.drop_duplicates()),
        }
        methods.append(summarize_model_signals(signals).assign(**metadata))
        pairs.append(summarize_pair_agreement(signals).assign(**metadata))
    return pd.concat(methods, ignore_index=True), pd.concat(pairs, ignore_index=True)


def create_comparison_chart(
    methods: pd.DataFrame, pairs: pd.DataFrame,
) -> Figure:
    """Visualize coverage, flag fractions, and positive overlap.

    Args:
        methods: Per-run model summaries.
        pairs: Per-run jointly scored pair summaries.

    Returns:
        Three-panel figure showing equally weighted scenario means.
        Undefined rates are marked N/A; counts show the contributing runs.
    """
    colors = ["#4477AA", "#AA3377", "#228833", "#CCBB44"]
    names = ["IF", "LOF", "DBSCAN", "HDBSCAN"]
    figure, axes = plt.subplots(1, 3, figsize=(15, 5), layout="constrained")
    for ax, metric, title in zip(
        axes[:2], ("coverage", "flag_fraction"),
        ("Scoring coverage", "Positive fraction among scored"),
    ):
        summary = methods.groupby("method")[metric].agg(["mean", "count"])
        summary = summary.reindex(METHODS)
        for i, (mean, n) in enumerate(summary.itertuples(index=False, name=None)):
            if pd.isna(mean):
                ax.text(i, 0.03, "N/A", ha="center", color="#555555")
            else:
                ax.bar(i, mean, color=colors[i], width=0.65)
                ax.text(
                    i, mean + 0.025, f"{mean:.1%}\nn={int(n)}",
                    ha="center", fontsize=9,
                )
        ax.set(title=title, xticks=range(4), xticklabels=names, ylim=(0, 1.16))
        ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
        ax.set_yticks(np.arange(0, 1.01, 0.2))
        ax.grid(axis="y", alpha=0.18)
        ax.set_axisbelow(True)

    ax = axes[2]
    overlap = pairs.groupby(["method_a", "method_b"])["positive_jaccard"]
    summary = overlap.agg(["mean", "count"])
    values = np.full((4, 4), np.nan)
    for i, first in enumerate(METHODS):
        for j, second in enumerate(METHODS):
            if i == j:
                ax.text(j, i, "—", ha="center", va="center")
            else:
                key = (first, second) if i < j else (second, first)
                mean, n = summary.loc[key]
                values[i, j] = mean
                label = f"{mean:.2f}\nn={int(n)}" if pd.notna(mean) else "N/A"
                ax.text(
                    j, i, label, ha="center", va="center", fontsize=9,
                    color="white" if pd.notna(mean) and mean > 0.6 else "black",
                )
    ax.imshow(values, cmap="Blues", vmin=0, vmax=1)
    ax.set(
        title="Positive overlap (Jaccard, 0–1)",
        xticks=range(4), xticklabels=names,
        yticks=range(4), yticklabels=names,
    )
    figure.suptitle("Exploratory comparison on synthetic parking observations")
    figure.supxlabel(
        "Equal-weight run means • n = runs with defined rates • "
        "Noise/anomaly flags are not verified violations"
    )
    return figure


def main() -> None:
    """Reproduce the comparison CSVs and chart without individual records."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("generated"))
    args = parser.parse_args()
    methods, pairs = collect_unsupervised_results(default_scenarios())
    args.output.mkdir(parents=True, exist_ok=True)
    methods.to_csv(args.output / "unsupervised_methods.csv", index=False)
    pairs.to_csv(args.output / "unsupervised_pairs.csv", index=False)
    figure = create_comparison_chart(methods, pairs)
    figure.savefig(args.output / "unsupervised_comparison.png", dpi=180)
    plt.close(figure)
    print(f"Generated {len(methods)} method and {len(pairs)} pair summaries.")


if __name__ == "__main__":
    main()
