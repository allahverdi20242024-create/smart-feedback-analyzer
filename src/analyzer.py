"""Tək və toplu analiz üçün ortaq ardıcıllıq."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from src.decisions import decide
from src.inputs import valid_review
from src.preprocessing import normalize
from src.topic_classifier import classify_topics

if TYPE_CHECKING:
    from src.sentiment_analyzer import SentimentModel


@dataclass(frozen=True)
class Result:
    review: str
    sentiment: str
    topics: list[str]
    confidence: float
    model_sentiment: str
    reason: str = ""
    warning: str = ""


def analyze(reviews: list[str], model: "SentimentModel") -> list[Result]:
    """İlkin proqnozu, onun balını və yekun qərarı ayrı saxlayır."""
    if not reviews or not all(valid_review(text) for text in reviews):
        raise ValueError("Rəy mətni etibarsızdır.")
    texts = [normalize(text) for text in reviews]
    predictions = model.predict(texts)
    results = []
    for original, text, (label, score) in zip(reviews, texts, predictions, strict=True):
        decision = decide(text, label, score)
        results.append(
            Result(
                review=original,
                sentiment=decision.label,
                topics=classify_topics(text),
                confidence=score,
                model_sentiment=label,
                reason=decision.reason if decision.label != label else "",
                warning=decision.warning,
            )
        )
    return results
