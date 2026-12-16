"""Summarize hierarchical clustering sensitivity on fictional parking data.

Design Pattern:
    None.

Pattern Rationale:
    Reuse feature extraction and hierarchical clustering in a report entry point.

Typical Usage:
    Run python -m reports.build_hdbscan_report from the python directory.
"""

import argparse
from collections.abc import Sequence
from itertools import product
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter
from sklearn.metrics import adjusted_rand_score

from src.density_clustering import HDBSCANResult, cluster_hdbscan_features
from src.pattern_detection import build_vehicle_day_features
from src.synthetic_data import SyntheticConfig, generate_synthetic_data


def _summarize(result: HDBSCANResult) -> dict:
    """Summarize mapped observation counts, not just fitted pattern counts."""
    scored = result.observations["hdbscan_cluster"].dropna()
    sizes = scored[scored >= 0].value_counts().sort_values(ascending=False)
    noise = int((scored == -1).sum())
    return {
        "fit_rows": result.fit_rows,
        "eligible_rows": result.eligible_rows,
        "unique_patterns": result.unique_patterns,
        "scored_rows": len(scored),
        "clustered_rows": len(scored) - noise,
        "noise_rows": noise,
        "noise_fraction": noise / len(scored) if len(scored) else float("nan"),
        "cluster_count": len(sizes),
        "cluster_sizes": ";".join(str(size) for size in sizes),
        "largest_cluster": int(sizes.max()) if len(sizes) else 0,
    }


def _compare(full: HDBSCANResult, unique: HDBSCANResult) -> dict:
    """Compare only jointly scored rows, avoiding arbitrary cluster IDs."""
    first = full.observations["hdbscan_cluster"]
    second = unique.observations["hdbscan_cluster"]
    common = first.notna() & second.notna()
    a, b = first[common].to_numpy(dtype=int), second[common].to_numpy(dtype=int)
    count = len(a)
    return {
        "common_scored_rows": count,
        "noise_disagreements": int(((a == -1) != (b == -1)).sum())
        if count else float("nan"),
        # ARI regards the noise label as one group, not separate singletons.
        "adjusted_rand": float(adjusted_rand_score(a, b))
        if count >= 2 else float("nan"),
    }


def collect_hdbscan_sensitivity(
    configs: Sequence[SyntheticConfig],
    *,
    cluster_sizes: Sequence[int] = (3, 5, 10, 20),
    sample_sizes: Sequence[int] = (3, 5, 10),
) -> pd.DataFrame:
    """Compare representations under the same scaling and parameter grid.

    Args:
        configs: Fictional inspection and occupancy scenarios.
        cluster_sizes: Candidate minimum cluster sizes.
        sample_sizes: Candidate minimum neighborhood sample counts.

    Returns:
        Aggregate paired results with observation and fit counts, cluster
        sizes, noise fractions, and agreement on jointly scored rows.
        No individual vehicle records are returned.
    """
    rows = []
    for config in configs:
        data = generate_synthetic_data(config)
        features = build_vehicle_day_features(data.checks, data.sightings)
        for cluster_size, sample_size in product(cluster_sizes, sample_sizes):
            kwargs = {
                "min_cluster_size": cluster_size, "min_samples": sample_size,
            }
            full = cluster_hdbscan_features(features, **kwargs)
            unique = cluster_hdbscan_features(features, unique_only=True, **kwargs)
            rows.append({
                "seed": config.seed,
                "days": config.days,
                "one_check_probability": config.one_check_probability,
                "third_check_probability": config.third_check_probability,
                "complaint_probability": config.complaint_probability,
                "occupancy_rate": config.occupancy_rate,
                "checks": len(data.checks),
                "vehicle_day_rows": len(features),
                "used_features": ";".join(full.used_features),
                **kwargs,
                **{f"full_{k}": v for k, v in _summarize(full).items()},
                **{f"unique_{k}": v for k, v in _summarize(unique).items()},
                **_compare(full, unique),
            })
    return pd.DataFrame(rows)


def create_hdbscan_chart(results: pd.DataFrame) -> Figure:
    """Plot mean noise fractions for each inspection scenario.

    Args:
        results: Aggregate paired HDBSCAN sensitivity results.

    Returns:
        Figure with full-row and distinct-pattern curves. Missing fractions
        are gaps, not zero noise.

    Raises:
        ValueError: If there are no sensitivity results to display.
    """
    if results.empty:
        raise ValueError("No HDBSCAN sensitivity results")
    groups = list(results.groupby("one_check_probability", sort=True))
    figure, axes = plt.subplots(
        1, len(groups), figsize=(5.2 * len(groups), 4.5),
        sharey=True, squeeze=False, layout="constrained",
    )
    for ax, (probability, scenario) in zip(axes[0], groups):
        for sample_size, subset in scenario.groupby("min_samples", sort=True):
            means = subset.groupby("min_cluster_size")[
                ["full_noise_fraction", "unique_noise_fraction"]
            ].mean()
            line, = ax.plot(
                means.index, means["full_noise_fraction"], marker="o",
                label=f"Full, samples={sample_size}",
            )
            ax.plot(
                means.index, means["unique_noise_fraction"],
                color=line.get_color(), linestyle="--", marker="x",
                label=f"Unique, samples={sample_size}",
            )
        ax.set(
            title=f"Synthetic: one-check probability {probability:.0%}",
            xlabel="Minimum cluster size (fitted samples)",
            ylim=(-0.02, 1.02),
            xticks=sorted(scenario["min_cluster_size"].unique()),
        )
        ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
        ax.grid(alpha=0.2)
        ax.legend(fontsize=8)
    axes[0, 0].set_ylabel("Mean noise fraction among scored rows")
    figure.suptitle("HDBSCAN sensitivity — full rows vs unweighted patterns")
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
    results = collect_hdbscan_sensitivity(configs)
    args.output.mkdir(parents=True, exist_ok=True)
    results.to_csv(args.output / "hdbscan_sensitivity.csv", index=False)
    figure = create_hdbscan_chart(results)
    figure.savefig(args.output / "hdbscan_sensitivity.png", dpi=180)
    plt.close(figure)
    print(f"Generated {len(results)} paired HDBSCAN comparisons.")
    print(f"Jointly scored comparisons: {(results.common_scored_rows > 0).sum()}")


if __name__ == "__main__":
    main()
