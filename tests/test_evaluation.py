import pytest

from evaluation.evaluate import topic_metrics


def test_topic_metrics_partial_match_and_empty():
    scores = topic_metrics(
        [{"Service", "Price"}, {"Quality", "Delivery"}, set()],
        [{"Price", "Service"}, {"Delivery"}, set()],
    )
    assert scores["exact_match_accuracy"] == pytest.approx(2 / 3)
    assert scores["micro_precision"] == 1
    assert scores["micro_recall"] == 0.75
    assert scores["micro_f1"] == pytest.approx(6 / 7)
