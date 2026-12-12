"""Yalnız təhlil edilmiş rəylərə əsaslanan say və faizlər."""

from collections import Counter
from dataclasses import dataclass

from src.analyzer import Result
from src.topic_classifier import TOPICS

SENTIMENTS = ("Positive", "Neutral", "Negative")


@dataclass(frozen=True)
class Summary:
    total: int
    counts: dict[str, int]
    percentages: dict[str, float]
    mentions: dict[str, int]
    top_topics: list[str]


def summarize(results: list[Result]) -> Summary:
    """Bərabərlikdə bütün liderləri, mövzu yoxdursa boş siyahı qaytarır."""
    total = len(results)
    tones = Counter(row.sentiment for row in results)
    topics = Counter(topic for row in results for topic in set(row.topics))
    counts = {label: tones[label] for label in SENTIMENTS}
    percentages = {k: v * 100 / total if total else 0.0 for k, v in counts.items()}
    mentions = {label: topics[label] for label in TOPICS}
    peak = max(mentions.values())
    leaders = [label for label, count in mentions.items() if peak and count == peak]
    return Summary(total, counts, percentages, mentions, leaders)
