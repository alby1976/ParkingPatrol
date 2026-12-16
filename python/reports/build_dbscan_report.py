"""Compare density clustering sensitivity using synthetic parking features.

Design Pattern:
    None.

Pattern Rationale:
    Report orchestration reuses the synthetic generator and clustering API.

Typical Usage:
    Run python -m reports.build_dbscan_report from the python directory.
"""

import argparse
import math
from collections.abc import Sequence
from itertools import product
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter

from src.density_clustering import DBSCANResult, cluster_vehicle_day_features
from src.pattern_detection import build_vehicle_day_features
from src.synthetic_data import SyntheticConfig, generate_synthetic_data


def _summarize(result: DBSCANResult) -> dict:
    """Summarize scored observations, treating unscored noise as unknown."""
    labels = result.observations["dbscan_cluster"].dropna()
    sizes = labels[labels >= 0].value_counts().sort_values(ascending=False)
    noise = int((labels == -1).sum())
    scored = len(labels)
    return {
        "scored_rows": scored,
        "clustered_rows": scored - noise,
        "noise_rows": noise,
        "noise_fraction": noise / scored if scored else float("nan"),
        "cluster_count": len(sizes),
        "cluster_sizes": ";".join(str(size) for size in sizes),
        "largest_cluster": int(sizes.max()) if len(sizes) else 0,
    }


def collect_dbscan_sensitivity(
    configs: Sequence[SyntheticConfig],
    *,
    eps_values: Sequence[float] = (0.25, 0.5, 1.0, 2.0),
    min_samples_values: Sequence[int] = (3, 5, 10),
) -> pd.DataFrame:
    """Collect paired aggregate sensitivity results on synthetic data.

    Args:
        configs: Fictional lot simulation configurations.
        eps_values: Candidate standardized neighborhood radii.
        min_samples_values: Candidate neighborhood density thresholds.

    Returns:
        One row per simulation and parameter pair, containing aggregate
        coverage, density and full/weighted comparison statistics.
        No vehicle-level identifiers or ground-truth claims are included.
    """
    rows = []
    for config in configs:
        data = generate_synthetic_data(config)
        features = build_vehicle_day_features(data.checks, data.sightings)
        for eps, min_samples in product(eps_values, min_samples_values):
            full = cluster_vehicle_day_features(
                features, eps=eps, min_samples=min_samples,
            )
            weighted = cluster_vehicle_day_features(
                features, eps=eps, min_samples=min_samples, weighted_unique=True,
            )
            disagreement = (
                full.observations["dbscan_cluster"].fillna(-2)
                != weighted.observations["dbscan_cluster"].fillna(-2)
            ).sum()
            rows.append({
                "seed": config.seed,
                "days": config.days,
                "one_check_probability": config.one_check_probability,
                "third_check_probability": config.third_check_probability,
                "complaint_probability": config.complaint_probability,
                "occupancy_rate": config.occupancy_rate,
                "checks": len(data.checks),
                "vehicle_day_rows": len(features),
                "eligible_rows": full.eligible_rows,
                "unique_patterns": full.unique_patterns,
                "used_features": ";".join(full.used_features),
                "eps": eps,
                "min_samples": min_samples,
                **_summarize(full),
                **{
                    f"weighted_{key}": value
                    for key, value in _summarize(weighted).items()
                },
                "label_disagreements": int(disagreement),
            })
    return pd.DataFrame(rows)


def create_dbscan_noise_chart(results: pd.DataFrame) -> Figure:
    """Plot mean scored noise fractions across simulation seeds.

    Args:
        results: Aggregate paired sensitivity results.

    Returns:
        Matplotlib figure with a panel per inspection scenario.
        Weighted and full-row curves share a color for each min_samples.
    """
    groups = list(results.groupby("one_check_probability", sort=True))
    if not groups:
        raise ValueError("No DBSCAN sensitivity results")
    figure, axes = plt.subplots(
        1, len(groups), figsize=(5.0 * len(groups), 4.4),
        sharey=True, squeeze=False, layout="constrained",
    )
    all_noise = results[["noise_fraction", "weighted_noise_fraction"]]
    max_noise = all_noise.max().max()
    upper = (
        min(1.0, max(0.2, math.ceil(float(max_noise) * 10) / 10 + 0.02))
        if pd.notna(max_noise) else 1.0
    )
    for ax, (probability, scenario) in zip(axes[0], groups):
        for minimum, subset in scenario.groupby("min_samples", sort=True):
            means = subset.groupby("eps")[
                ["noise_fraction", "weighted_noise_fraction"]
            ].mean()
            line, = ax.plot(
                means.index, means["noise_fraction"], marker="o",
                label=f"Full, min={minimum}",
            )
            ax.plot(
                means.index, means["weighted_noise_fraction"],
                color=line.get_color(), linestyle="--", marker="x",
                label=f"Weighted, min={minimum}",
            )
        ax.set(
            title=f"Synthetic: one-check probability {probability:.0%}",
            xlabel="Standardized neighborhood radius (eps)",
            ylim=(-0.005, upper + 0.005),
            xticks=sorted(scenario["eps"].unique()),
        )
        ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
        ax.grid(alpha=0.2)
        ax.legend(fontsize=8)
    axes[0, 0].set_ylabel("Mean noise fraction among scored rows")
    figure.suptitle("DBSCAN sensitivity — descriptive patterns, not violations")
    return figure


def main() -> None:
    """Generate aggregate CSV and chart under the ignored generated folder."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("generated"))
    args = parser.parse_args()
    configs = [
        SyntheticConfig(days=10, seed=seed, one_check_probability=probability)
        for seed, probability in product((120, 42, 19), (0.0, 0.25, 0.75))
    ]
    results = collect_dbscan_sensitivity(configs)
    args.output.mkdir(parents=True, exist_ok=True)
    results.to_csv(args.output / "dbscan_sensitivity.csv", index=False)
    figure = create_dbscan_noise_chart(results)
    figure.savefig(args.output / "dbscan_sensitivity.png", dpi=180)
    plt.close(figure)
    print(f"Generated {len(results)} aggregate DBSCAN comparisons.")
    print(f"Full/weighted label disagreements: {results['label_disagreements'].sum()}")


if __name__ == "__main__":
    main()
