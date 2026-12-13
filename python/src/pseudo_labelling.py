"""Convert Isolation Forest predictions into pseudo-labels.

Support exploratory supervised learning without treating anomaly
predictions as independently verified parking violations.

Design Pattern:
    None.

Pattern Rationale:
    A standalone function keeps label conversion independent
    of model training and evaluation.

Typical Usage:
    Convert Isolation Forest predictions into binary labels
    for experimental supervised learning.
"""
import numpy as np
import pandas as pd
from pandas import Series, Timestamp
from sklearn.ensemble import IsolationForest
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import StandardScaler

from src.pattern_detection import FEATURES


def convert_isolation_labels(predictions: list[int]) -> list[int]:
    """Convert Isolation Forest predictions into binary pseudo-labels.

    Args:
        predictions: Isolation Forest predictions of +1 or -1.

    Returns:
        Binary pseudo-labels, where 0 represents normal and
        1 represents anomalous observations.
    Raises:
        ValueError: If a prediction is neither +1 nor -1.
    """
    labels = []

    for prediction in predictions:
        if prediction == -1:
            labels.append(1)
        elif prediction == 1:
            labels.append(0)
        else:
            raise ValueError("Invalid Isolation Forest prediction")

    return labels


def extract_scored_predictions(
        predictions: list[int],
        statuses: list[str],
) -> list[int]:
    """Extract predictions from successfully scored observations.

    Args:
        predictions: Isolation Forest predictions.
        statuses: Model scoring status for each observation.

    Returns:
        Predictions associated with successfully scored observations,
        preserving their original order.

    Raises:
        ValueError: If predictions and statuses have unequal lengths.
    """
    if len(predictions) != len(statuses):
        raise ValueError(
            "Predictions and statuses must have equal lengths"
        )

    scored_predictions = []

    for prediction, status in zip(predictions, statuses):
        if status == "scored":
            scored_predictions.append(prediction)

    return scored_predictions


def prepare_pseudo_labelled_data(
        frame: pd.DataFrame,
        feature_columns: list[str],
) -> tuple[pd.DataFrame, pd.Series]:
    """Prepare aligned features and binary pseudo-labels.

    Exclude unscored observations while preserving the
    correspondence between features and labels.

    Args:
        frame: Feature records containing anomaly flags
            and model scoring statuses.
        feature_columns: Numerical feature columns to retain.

    Returns:
        Feature DataFrame (X) and binary pseudo-label
        Series (y) with matching indexes.

    Raises:
        ValueError: If a requested feature is not in the approved
            parking behaviour feature list.
    """
    for column in feature_columns:
        if column not in FEATURES:
            raise ValueError(
                f"Invalid training feature: {column}"
            )
    scored = frame.loc[
        frame["model_status"] == "scored"
        ].copy()

    X: pd.DataFrame = scored[feature_columns].copy()

    y: pd.Series[int] = (scored["anomaly_suspicious"].astype(int))

    return X, y


def validate_training_labels(
        labels: pd.Series,
        *,
        min_samples: int = 20,
) -> None:
    """Validate pseudo-labels before supervised model training.

    Args:
        labels: Binary pseudo-labels from scored observations.
        min_samples: Minimum required training observations.

    Returns:
        None if validation succeeds.

    Raises:
        ValueError: If the number of training labels is below
            the required minimum sample size, or the labels
            do not contain exactly the binary classes 0 and 1.
    """
    if len(labels) < min_samples:
        raise ValueError(
            "Insufficient training samples"
        )

    if set[int](labels) != {0, 1}:
        raise ValueError(
            "Training labels must contain both binary classes"
        )


def split_chronologically(
        frame: pd.DataFrame,
        *,
        cutoff: str,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split observations chronologically for model evaluation.

    Separate historical training observations from later testing
    observations to support temporal leakage prevention.

    Args:
        frame: DataFrame containing observation dates and features.
        cutoff: Date marking the beginning of the testing period.

    Returns:
        Training and testing DataFrames. Training observations
        precede the cutoff, while testing observations occur
        on or after the cutoff.

    Raises:
        ValueError: If observation dates are missing, cannot
            be parsed as valid dates, or either the training
            or testing partition is empty.
    """
    days: Series[Timestamp] = pd.to_datetime(frame["day"])
    if days.isna().any():
        raise ValueError("Observation dates must not be missing")
    cutoff_date = pd.Timestamp(cutoff)

    train: pd.DataFrame = frame.loc[days < cutoff_date].copy()
    test: pd.DataFrame = frame.loc[days >= cutoff_date].copy()

    if train.empty or test.empty:
        raise ValueError(
            "Training and testing partitions must not be empty"
        )
    return train, test


def fit_isolation_teacher(
        X_train: pd.DataFrame,
        *,
        contamination: float = 0.10,
        random_state: int = 42,
) -> Pipeline:
    """Fit an Isolation Forest teacher on training features.

    Support exploratory pseudo-labelling without fitting
    model parameters on future testing observations.

    Args:
        X_train: Historical numerical training features.
        contamination: Expected proportion of anomalies.
        random_state: Seed for reproducible model fitting.

    Returns:
        A fitted preprocessing and Isolation Forest pipeline.

    Raises:
        ValueError: If training features contain missing
            or infinite numerical values.
    """
    if not np.isfinite(X_train.to_numpy()).all():
        raise ValueError(
            "Training features must contain finite values"
        )
    teacher: Pipeline = make_pipeline(
        StandardScaler(),
        IsolationForest(
            contamination=contamination,
            n_estimators=100,
            random_state=random_state,
        ),
    )

    teacher.fit(X_train)

    return teacher
