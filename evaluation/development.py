"""Yalnız development nümunələrində model seçimi."""

from pathlib import Path
from time import perf_counter

import pandas as pd

from src.baseline import baseline
from src.decisions import decide
from src.sentiment_analyzer import CARDIFF, LOCALDOC, SentimentModel


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    data = pd.read_csv(root / "data/development_reviews.csv")
    for name in (CARDIFF, LOCALDOC):
        start = perf_counter()
        model = SentimentModel(name)
        ready = perf_counter()
        predictions = model.predict(data.review.tolist())
        elapsed = perf_counter() - ready
        column = name.split("/")[0]
        data[column], data[column + "_score"] = zip(*predictions)
        correct = (data[column] == data.expected_sentiment).sum()
        print(
            f"{name} {correct}/{len(data)} load={ready - start:.2f}s CPU={elapsed:.2f}s"
        )
        del model
    data["baseline"] = data.review.map(baseline)
    decisions = [
        decide(text, label, score)
        for text, label, score in zip(
            data.review, data.LocalDoc, data.LocalDoc_score, strict=True
        )
    ]
    data["hybrid"] = [d.label for d in decisions]
    data["warning"] = [d.warning for d in decisions]
    for key in ("baseline", "hybrid"):
        print(key, (data[key] == data.expected_sentiment).sum(), "/", len(data))
    (root / "results").mkdir(exist_ok=True)
    data.to_csv(root / "results/development.csv", index=False, lineterminator="\n")


if __name__ == "__main__":
    main()
