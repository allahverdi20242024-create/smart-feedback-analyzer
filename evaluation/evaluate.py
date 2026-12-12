"""Sabit modelin və sadə baseline-ın müstəqil qiymətləndirilməsi."""

import hashlib
import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from sklearn.preprocessing import MultiLabelBinarizer

from src.analyzer import analyze
from src.baseline import baseline
from src.inputs import valid_review
from src.preprocessing import az_lower
from src.sentiment_analyzer import LABELS, REVISIONS, SELECTED, SentimentModel
from src.topic_classifier import TOPICS

ROOT = Path(__file__).resolve().parents[1]


def read_test() -> pd.DataFrame:
    """Etiketlər, sətir sayı və dəstlər arasında təkrarı proqnozdan əvvəl yoxlayır."""
    data = pd.read_csv(ROOT / "data/test_reviews.csv", keep_default_na=False)
    reviews = set(data.review.map(az_lower))
    if len(data) != 20 or len(reviews) != 20 or not data.review.map(valid_review).all():
        raise ValueError("Dəstdə 20 unikal və etibarlı rəy olmalıdır.")
    if set(data.expected_sentiment) != set(LABELS):
        raise ValueError("Sentiment etiketləri natamam və ya yanlışdır.")
    for labels in data.expected_topics:
        if labels and not set(labels.split("|")).issubset(TOPICS):
            raise ValueError(f"Naməlum mövzu {labels}")
    for other in (
        ROOT / "data/development_reviews.csv",
        ROOT / "data/sample_reviews.csv",
        ROOT / "data/regression_reviews.csv",
        ROOT / "data/context_checks.csv",
        ROOT / "results/previous/test_reviews.csv",
        ROOT / "results/previous/v2/test_reviews.csv",
    ):
        if reviews.intersection(pd.read_csv(other).review.map(az_lower)):
            raise ValueError(f"{other} daxilində test mətni tapıldı.")
    return data


def topic_metrics(expected: list[set[str]], predicted: list[set[str]]) -> dict:
    """Exact match bütöv çoxluğu, micro göstəriciləri hər mövzunu ölçür."""
    encoder = MultiLabelBinarizer(classes=TOPICS)
    truth = encoder.fit_transform(expected)
    guesses = encoder.transform(predicted)
    precision, recall, f1, _ = precision_recall_fscore_support(
        truth, guesses, average="micro", zero_division=0
    )
    return {
        "exact_match_accuracy": accuracy_score(truth, guesses),
        "micro_precision": float(precision),
        "micro_recall": float(recall),
        "micro_f1": float(f1),
    }


def main() -> None:
    data = read_test()
    expected = [set(s.split("|")) if s else set() for s in data.expected_topics]
    results = analyze(data.review.tolist(), SentimentModel(SELECTED))
    predicted = [set(row.topics) for row in results]
    data["predicted_sentiment"] = [row.sentiment for row in results]
    data["model_sentiment"] = [row.model_sentiment for row in results]
    data["reason"] = [row.reason for row in results]
    data["warning"] = [row.warning for row in results]
    data["confidence"] = [row.confidence for row in results]
    data["predicted_topics"] = ["|".join(row.topics) for row in results]
    data["sentiment_correct"] = data.predicted_sentiment == data.expected_sentiment
    data["topic_correct"] = [a == b for a, b in zip(expected, predicted, strict=True)]
    data["baseline_sentiment"] = data.review.map(baseline)
    data["baseline_correct"] = data.baseline_sentiment == data.expected_sentiment
    metrics = {
        "model": SELECTED,
        "revision": REVISIONS[SELECTED],
        "test_sha256": hashlib.sha256(
            (ROOT / "data/test_reviews.csv").read_bytes()
        ).hexdigest(),
        "total": len(data),
        "class_counts": {
            name: int((data.expected_sentiment == name).sum()) for name in LABELS
        },
        "confusion_matrix": {
            actual: {
                predicted_label: int(
                    (
                        (data.expected_sentiment == actual)
                        & (data.predicted_sentiment == predicted_label)
                    ).sum()
                )
                for predicted_label in LABELS
            }
            for actual in LABELS
        },
        "mean_model_confidence": float(data.confidence.mean()),
        "raw_errors_above_90pct": int(
            (
                (data.confidence > 0.90)
                & (data.model_sentiment != data.expected_sentiment)
            ).sum()
        ),
        "review_flags": int((data.warning != "").sum()),
        "decision_changes": int(
            (data.model_sentiment != data.predicted_sentiment).sum()
        ),
        "raw_model_accuracy": float(
            (data.model_sentiment == data.expected_sentiment).mean()
        ),
        "sentiment_correct": int(data.sentiment_correct.sum()),
        "sentiment_accuracy": float(data.sentiment_correct.mean()),
        "baseline_correct": int(data.baseline_correct.sum()),
        "baseline_accuracy": float(data.baseline_correct.mean()),
        "topic_correct": int(data.topic_correct.sum()),
        "topics": topic_metrics(expected, predicted),
    }
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    data.to_csv(out / "predictions.csv", index=False, lineterminator="\n")
    report = json.dumps(metrics, indent=2, ensure_ascii=False, allow_nan=False)
    (out / "evaluation_results.json").write_text(
        report + "\n", encoding="utf-8", newline="\n"
    )
    print(report)


if __name__ == "__main__":
    main()
