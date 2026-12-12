import pytest

from src.analyzer import Result
from src.charts import sentiment_chart, topic_chart
from src.statistics import summarize


def test_summary_and_plots():
    rows = [
        Result("a", "Negative", ["Price", "Delivery"], 0.7, "Negative"),
        Result("b", "Positive", ["Price", "Delivery"], 0.8, "Positive"),
        Result("c", "Positive", [], 0.8, "Positive"),
    ]
    stats = summarize(rows)
    assert stats.total == 3
    assert stats.counts == {"Negative": 1, "Positive": 2, "Neutral": 0}
    assert stats.percentages["Positive"] == pytest.approx(200 / 3)
    assert sum(stats.percentages.values()) == pytest.approx(100)
    assert stats.mentions == {"Price": 2, "Service": 0, "Quality": 0, "Delivery": 2}
    assert stats.top_topics == ["Price", "Delivery"]
    pie = sentiment_chart(stats).data[0]
    bars = topic_chart(stats).data[0]
    assert pie.hole > 0 and dict(zip(pie.labels, pie.values)) == stats.counts
    assert dict(zip(bars.y, bars.x)) == stats.mentions


def test_empty_or_no_topic():
    empty = summarize([])
    assert empty.total == 0 and sum(empty.percentages.values()) == 0
    assert not empty.top_topics
    assert not summarize([Result("a", "Neutral", [], 0.4, "Neutral")]).top_topics
