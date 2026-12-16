"""Generate reproducible supervised learning reports.

Compare supervised classifiers trained using Isolation
Forest pseudo-labels across multiple synthetic datasets.

Design Pattern:
    None.

Pattern Rationale:
    Separate reporting from model training and evaluation.

Typical Usage:
    Collect comparative experimental results across
    multiple simulation seeds.
"""

from collections.abc import Sequence

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.figure import Figure

from src.supervised_experiment import run_supervised_experiment
from src.synthetic_data import SyntheticConfig


def collect_seed_results(
        seeds: Sequence[int],
) -> pd.DataFrame:
    """Collect comparative model results across simulation seeds.

    Args:
        seeds: Random seeds for synthetic data generation.

    Returns:
        DataFrame containing one row per seed and classifier.

    Raises:
        NotImplementedError: Report collection is not yet implemented.
    """
    rows = []

    for seed in seeds:
        config = SyntheticConfig(
            days=90,
            seed=seed,
            one_check_probability=0.25,
            third_check_probability=0.25,
            complaint_probability=0.25,
            occupancy_rate=0.65,
        )

        results = run_supervised_experiment(
            config,
            training_days=60,
            contamination=0.10,
            random_state=42,
        )

        for model, result in results.items():
            train = result["train"]
            test = result["test"]

            rows.append({
                "seed": seed,
                "model": model,
                "train_accuracy": train["metrics"]["accuracy"],
                "test_accuracy": test["metrics"]["accuracy"],
                "test_precision": test["metrics"]["precision"],
                "test_recall": test["metrics"]["recall"],
                "train_f1": train["metrics"]["f1"],
                "test_f1": test["metrics"]["f1"],
                "f1_gap": result["generalization_gap"]["f1"],
                "false_positives": test["confusion_matrix"]["fp"],
                "false_negatives": test["confusion_matrix"]["fn"],
                "test_samples": test["sample_count"],
                "test_anomalies": test["reference_positive_count"],
            })

    return pd.DataFrame(rows)


def create_f1_comparison_chart(results: pd.DataFrame) -> Figure:
    """Visualize comparative F1 performance across simulation seeds.

    Args:
        results: Comparative model results across simulation seeds.

    Returns:
        Figure containing mean F1, standard deviation and
        individual simulation results.

    Note:
        F1 measures agreement with Isolation Forest pseudo-labels,
        not independently verified parking violations.
    """
    models = [
        "majority",
        "decision_tree",
        "bagging",
        "random_forest",
    ]

    labels = [
        "Majority",
        "Decision Tree",
        "Bagging",
        "Random Forest",
    ]

    colors = ["#999999", "#4477AA", "#EE8866", "#228833"]

    summary = (
        results.groupby("model")["test_f1"]
        .agg(["mean", "std"])
        .reindex(models)
    )

    figure, axes = plt.subplots(
        1, 2,
        figsize=(13, 6),
        layout="constrained",
    )

    # Panel 1: Mean performance and variability.
    axes[0].bar(
        labels,
        summary["mean"],
        yerr=summary["std"],
        color=colors,
        capsize=5,
    )

    for index, (mean, std) in enumerate(
            zip(summary["mean"], summary["std"])
    ):
        axes[0].text(
            index,
            mean + std + 0.025,
            f"{mean:.3f}",
            ha="center",
        )

    axes[0].set_title("Mean F1 and Standard Deviation")
    axes[0].set_ylabel("Test F1 Score")
    axes[0].set_ylim(0, 1.1)
    axes[0].tick_params(axis="x", rotation=15)
    axes[0].grid(axis="y", alpha=0.2)

    # Panel 2: Performance across individual simulation seeds.
    seeds = results["seed"].drop_duplicates().tolist()

    for index, (model, label, color) in enumerate(
            zip(models, labels, colors)
    ):
        scores = (
            results.loc[results["model"] == model]
            .set_index("seed")["test_f1"]
            .reindex(seeds)
        )

        positions = [
            position + (index - 1.5) * 0.13
            for position in range(len(seeds))
        ]

        axes[1].scatter(
            positions,
            scores,
            label=label,
            color=color,
            s=55,
        )

    axes[1].set_xticks(range(len(seeds)))
    axes[1].set_xticklabels(seeds)
    axes[1].set_xlabel("Simulation Seed")
    axes[1].set_ylabel("Test F1 Score")
    axes[1].set_title("Performance Across Simulation Seeds")
    axes[1].set_ylim(-0.05, 1.1)
    axes[1].grid(axis="y", alpha=0.2)
    axes[1].legend(loc="center right")
    figure.suptitle(
        "Supervised Model Agreement with Isolation Forest\n"
        "Synthetic Parking Simulations",
        fontsize=16,
        fontweight="bold",
    )

    return figure
