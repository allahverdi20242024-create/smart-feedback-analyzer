import pytest

from src.topic_classifier import classify_topics


@pytest.mark.parametrize(
    ("text", "topics"),
    [
        (
            "Çatdırılma çox gecikdi, amma məhsul keyfiyyətlidir.",
            {"Delivery", "Quality"},
        ),
        ("Əla, sifarişim cəmi 3 həftəyə gəldi.", {"Delivery"}),
        ("QIYMETI, qiymətinə və XİDMƏTDƏN", {"Price", "Service"}),
        (
            "catdirilma, keyfiyet, xidmet, endirim",
            {"Delivery", "Quality", "Service", "Price"},
        ),
        ("Məhsulu aldım.", set()),
        ("Məhsul xoşuma gəldi.", set()),
        ("Bahar kolleksiyası", set()),
        ("Bunu sevdim!", set()),
        ("sifariş verdim", set()),
    ],
)
def test_topics(text, topics):
    predicted = classify_topics(text)
    assert set(predicted) == topics
    assert len(predicted) == len(topics)
