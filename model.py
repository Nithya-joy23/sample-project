"""Train a Decision Tree model for fake productivity detection."""

from __future__ import annotations

import pickle
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

# added new files
DATASET_FILE = Path("dataset.csv")
MODEL_FILE = Path("fake_productivity_model.pkl")

APP_CATEGORY_MAP = {
    "productive": 0,
    "mixed": 1,
    "non_productive": 2,
}

FEATURE_COLUMNS = ["events_per_min", "idle_time", "app_category_code", "tab_switches"]


def encode_app_category(series: pd.Series) -> pd.Series:
    """Convert app category text into numeric values used by the model."""
    return series.astype(str).str.lower().map(APP_CATEGORY_MAP).fillna(APP_CATEGORY_MAP["mixed"])


def load_dataset(path: Path = DATASET_FILE) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path.resolve()}")

    data = pd.read_csv(path)
    expected_columns = {"events_per_min", "idle_time", "app_category", "tab_switches", "label"}
    missing = expected_columns.difference(data.columns)
    if missing:
        raise ValueError(f"Dataset is missing columns: {', '.join(sorted(missing))}")

    data["app_category_code"] = encode_app_category(data["app_category"])
    return data


def train_model() -> tuple[DecisionTreeClassifier, float, list[list[int]]]:
    """Train, evaluate, and save the classifier."""
    data = load_dataset()
    x = data[FEATURE_COLUMNS]
    y = data["label"]

    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y,
    )

    model = DecisionTreeClassifier(max_depth=4, random_state=42)
    model.fit(x_train, y_train)

    predictions = model.predict(x_test)
    accuracy = accuracy_score(y_test, predictions)
    matrix = confusion_matrix(y_test, predictions).tolist()

    with MODEL_FILE.open("wb") as file:
        pickle.dump(
            {
                "model": model,
                "feature_columns": FEATURE_COLUMNS,
                "app_category_map": APP_CATEGORY_MAP,
                "accuracy": accuracy,
                "confusion_matrix": matrix,
            },
            file,
        )

    return model, accuracy, matrix


if __name__ == "__main__":
    _, accuracy_value, confusion = train_model()
    print(f"Model saved to: {MODEL_FILE.resolve()}")
    print(f"Accuracy: {accuracy_value:.2%}")
    print("Confusion matrix:")
    print(pd.DataFrame(confusion, index=["Actual real", "Actual fake"], columns=["Pred real", "Pred fake"]))
