"""Run reproducible supervised learning experiments.

Compare Decision Tree, Bagging, Random Forest and
majority-class baseline using Isolation Forest pseudo-labels.

Design Pattern:
    None.

Pattern Rationale:
    Orchestrate existing data generation, feature extraction,
    pseudo-labelling, model training and evaluation functions
    without duplicating their implementations.

Typical Usage:
    Run a chronological synthetic parking experiment.
"""

from datetime import timedelta

import pandas as pd

from src.pattern_detection import (
    FEATURES,
    build_vehicle_day_features,
)
from src.pseudo_labelling import (
    convert_isolation_labels,
    fit_isolation_teacher,
    split_chronologically,
)
from src.supervised_ensemble import (
    fit_decision_tree,
    fit_bagging_classifier,
    fit_random_forest,
    fit_majority_baseline,
)
from src.supervised_evaluation import (
    calculate_generalization_gap,
    evaluate_predictions,
)
from src.synthetic_data import (
    SyntheticConfig,
    generate_synthetic_data,
)


def run_supervised_experiment(
        config: SyntheticConfig,
        *,
        training_days: int = 60,
        contamination: float = 0.10,
        random_state: int = 42,
) -> dict[str, dict]:
    """Run a chronological comparative supervised experiment.

    Fit the Isolation Forest teacher exclusively on training
    features. Generate pseudo-labels for both partitions,
    then compare four supervised classifiers.

    Args:
        config: Synthetic parking data configuration.
        training_days: Number of calendar days allocated
            to training.
        contamination: Expected teacher anomaly proportion.
        random_state: Random seed for model reproducibility.

    Returns:
        Dictionary containing training metrics, testing
        metrics and generalization gaps for four classifiers.

    Raises:
        ValueError: If the training period is invalid or
            the generated data cannot support training.

    Note:
        Testing pseudo-labels come from the training-only
        Isolation Forest teacher. They are not independently
        verified parking violations.
    """
    if not isinstance(training_days, int) or isinstance(training_days, bool):
        raise ValueError("training_days must be an integer")

    if not 1 <= training_days < config.days:
        raise ValueError(
            "training_days must be positive and less than total days"
        )

    # 1. Generate synthetic parking observations.
    data = generate_synthetic_data(config)

    # 2. Extract historical vehicle-day features.
    features = build_vehicle_day_features(
        data.checks,
        data.sightings,
    )

    if features.empty:
        raise ValueError("No vehicle-day features were generated")

    # 3. Separate training and testing chronologically.
    cutoff = (
            config.start_date + timedelta(days=training_days)
    ).isoformat()

    train, test = split_chronologically(
        features,
        cutoff=cutoff,
    )

    X_train = train[list(FEATURES)].copy()
    X_test = test[list(FEATURES)].copy()

    # 4. Fit the teacher using training data only.
    teacher = fit_isolation_teacher(
        X_train,
        contamination=contamination,
        random_state=random_state,
    )

    # 5. Generate pseudo-labels for both partitions.
    y_train = pd.Series(
        convert_isolation_labels(
            teacher.predict(X_train).tolist()
        ),
        index=X_train.index,
    )

    y_test = pd.Series(
        convert_isolation_labels(
            teacher.predict(X_test).tolist()
        ),
        index=X_test.index,
    )

    # 6. Define the four supervised classifiers.
    trainers = {
        "majority": fit_majority_baseline,
        "decision_tree": fit_decision_tree,
        "bagging": fit_bagging_classifier,
        "random_forest": fit_random_forest,
    }

    results = {}

    # 7. Train and evaluate each classifier.
    for name, trainer in trainers.items():

        if name == "majority":
            model = trainer(X_train, y_train)
        else:
            model = trainer(
                X_train,
                y_train,
                random_state=random_state,
            )

        train_predictions = model.predict(X_train).tolist()
        test_predictions = model.predict(X_test).tolist()

        train_results = evaluate_predictions(
            y_train.tolist(),
            train_predictions,
        )

        test_results = evaluate_predictions(
            y_test.tolist(),
            test_predictions,
        )

        # 8. Calculate training-testing performance gaps.
        gaps = calculate_generalization_gap(
            train_results["metrics"],
            test_results["metrics"],
        )

        results[name] = {
            "train": train_results,
            "test": test_results,
            "generalization_gap": gaps,
        }

    return results
