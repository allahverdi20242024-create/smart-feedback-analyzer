"""Modul testləri model yükləmir. İnteqrasiya testi real model tələb edir."""

import os

import pytest

from src.analyzer import analyze
from src.baseline import balanced_contrast, baseline
from src.inputs import filter_reviews
from src.statistics import summarize


class TestDouble:
    def predict(self, texts):
        assert texts == ["Əla!", "Qiymət yaxşıdır, amma xidmət pisdir."]
        return [("Positive", 0.72), ("Negative", 0.53)]


def test_pipeline_preserves_input_and_raw_scores():
    valid, skipped = filter_reviews(
        [" Əla! ", "", "Qiymət yaxşıdır, amma xidmət pisdir."]
    )
    results = analyze(valid, TestDouble())
    assert skipped == 1
    assert results[0].review == " Əla! "
    assert results[0].topics == []
    assert results[1].sentiment == "Neutral"
    assert results[1].model_sentiment == "Negative"
    assert results[1].confidence == 0.53
    assert summarize(results).percentages["Positive"] == 50


def test_negation_and_contrast():
    assert baseline("Yaxşı deyil") == "Negative"
    assert baseline("Pis deyil") == "Positive"
    assert balanced_contrast("Çatdırılma çox gecikdi, amma məhsul keyfiyyətlidir.")
    assert not balanced_contrast("Bahadır, amma çox rahat və möhkəmdir, yenə alaram.")
    assert not balanced_contrast("Bahadır, lakin keyfiyyətsizdir.")


def test_empty_rejected():
    with pytest.raises(ValueError):
        analyze(["  "], TestDouble())


@pytest.mark.skipif(
    os.getenv("RUN_MODEL_TESTS") != "1", reason="Real model üçün RUN_MODEL_TESTS=1"
)
def test_real_model_cpu():
    from src.sentiment_analyzer import LABELS, SentimentModel

    model = SentimentModel()
    assert not model.model.training and model.model.device.type == "cpu"
    example = "Çatdırılma çox gecikdi, amma məhsul keyfiyyətlidir."
    single = analyze([example], model)[0]
    assert single.sentiment == "Neutral"
    assert set(single.topics) == {"Quality", "Delivery"}
    rows = analyze(["Xidmətdən razı deyiləm.", example, "Əla!"] * 3, model)
    assert len(rows) == 9
    assert rows[1].model_sentiment == single.model_sentiment
    assert rows[1].confidence == pytest.approx(single.confidence, abs=1e-5)
    assert all(
        0 <= row.confidence <= 1 and row.model_sentiment in LABELS for row in rows
    )
    assert len({row.confidence for row in rows}) > 1
