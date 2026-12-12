"""Sərhəd halları development və ayrıca reqressiya nümunələri ilə yoxlanır."""

import csv
import os
from pathlib import Path

import pytest

from src.analyzer import Result, analyze
from src.decisions import decide
from src.topic_classifier import classify_topics
from src.ui import explanation


@pytest.mark.parametrize(
    ("text", "initial", "final", "warn"),
    [
        ("Əla, sifarişim cəmi 3 həftəyə gəldi.", "Positive", "Negative", True),
        ("Əla, sifarişim cəmi 3 saata gəldi.", "Positive", "Positive", False),
        ("Məhsulu bir aydır istifadə edirəm, əladır!", "Positive", "Positive", False),
        ("Əla xidmət, kuryeri bir həftə gözlədim.", "Positive", "Positive", True),
        ("Sifarişi iki həftəyə çatdıracaqlar.", "Neutral", "Neutral", False),
        ("Bravo, düymə yenə qopdu!", "Positive", "Negative", True),
        ("Ucuzdur, amma işləmir. Bir daha almaram!", "Negative", "Negative", False),
        ("Ucuzdur, amma işləmir.", "Positive", "Negative", False),
        ("Bahadır, amma keyfiyyətlidir.", "Positive", "Neutral", False),
        ("Bahadır, amma keyfiyyətlidir, yenə alaram.", "Positive", "Positive", False),
        ("Əvvəl işləmədi, indi işləyir.", "Positive", "Positive", False),
        ("Əgər işləmir deyə qaytarsam necə?", "Neutral", "Neutral", False),
        ("Qutunu açanda gördüm ki, ekran çatlayıb.", "Neutral", "Negative", False),
        ("Məhsul sınmayıb.", "Neutral", "Neutral", False),
        ("Filial bazar günü işləmir.", "Neutral", "Neutral", False),
        ("Operator cavab verdi, amma cihaz işləmir.", "Neutral", "Negative", False),
        ("Əla, bağlama toydan iki həftə sonra gəldi.", "Positive", "Negative", True),
        (
            "Əla, bağlama sifarişdən bir həftə sonra gəldi.",
            "Positive",
            "Positive",
            True,
        ),
        ("Pis deyil.", "Positive", "Positive", False),
        ("Nə yaxşı, nə də pis.", "Positive", "Neutral", False),
    ],
)
def test_decisions(text, initial, final, warn):
    decision = decide(text, initial, 0.99)
    assert decision.label == final
    assert bool(decision.warning) == warn


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Bağlamanı evimə gətirəcəklər.", {"Delivery"}),
        ("Köynəyin boyası yox, rəngi solub.", {"Quality"}),
        ("Məhsulun özü də xoşuma gəldi.", set()),
        ("İşçi seçim etməkdə kömək etdi.", {"Service"}),
        ("Aldığım dəftər 3AZN idi.", {"Price"}),
        ("Pula qənaət etdim.", {"Price"}),
        ("Operatorun cavabı gecikdi.", {"Service"}),
        ("Məhsulu yoldaşım bəyəndi.", set()),
        ("Servis mərkəzi bazar günü işləyir?", {"Service"}),
        ("Yeni cihaz işləyir.", {"Quality"}),
        ("Satıcı telefonun işləmədiyini dedi.", {"Quality", "Service"}),
        ("Operator cavab verdi, amma adapter işləmir.", {"Quality", "Service"}),
        ("Geri ödəniş nə vaxt olacaq?", {"Service"}),
        ("40 manat geri ödəniş aldım.", {"Service", "Price"}),
        ("Pulumu geri qaytardılar.", {"Service"}),
        ("Dəstəkdən cavab yoxdur.", {"Service"}),
        ("Qutuda iki detal çatışmır.", {"Quality"}),
        ("Dabanı bir həftəyə ayrıldı.", {"Quality"}),
        ("Kuryer gecikdi və kobud idi.", {"Service", "Delivery"}),
    ],
)
def test_morphology(text, expected):
    assert set(classify_topics(text)) == expected


def test_warning_is_not_an_override():
    result = decide("Çətin seçimdir.", "Neutral", 0.41)
    assert result.warning and result.label == "Neutral"
    assert not decide("Çətin seçimdir.", "Neutral", 0.90).warning


def test_explanations_are_escaped():
    row = Result("x", "Negative", [], 0.51, "Positive", "<b>qayda</b>", "<i>yoxla</i>")
    assert "&lt;b&gt;" in explanation(row) and "<i>" not in explanation(row)


@pytest.mark.skipif(
    os.getenv("RUN_MODEL_TESTS") != "1", reason="Real model üçün RUN_MODEL_TESTS=1"
)
def test_regression_and_sarcasm_real_model():
    from src.sentiment_analyzer import SentimentModel

    data = Path(__file__).resolve().parents[1] / "data"
    cases = []
    for file in ("regression_reviews.csv", "context_checks.csv"):
        with (data / file).open(encoding="utf-8") as handle:
            cases.extend(csv.DictReader(handle))
    texts = [r["review"] for r in cases]
    results = analyze(
        texts + ["Əla, sifarişim cəmi 3 həftəyə gəldi."], SentimentModel()
    )
    for case, row in zip(cases, results[:-1], strict=True):
        assert row.sentiment == case["expected_sentiment"]
        assert set(row.topics) == set(case["expected_topics"].split("|"))
    sarcasm = results[-1]
    assert sarcasm.sentiment == "Negative" and sarcasm.topics == ["Delivery"]
    assert sarcasm.model_sentiment == "Positive" and sarcasm.confidence > 0.9
    assert sarcasm.warning and sarcasm.reason
