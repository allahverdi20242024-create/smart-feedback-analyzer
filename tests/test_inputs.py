"""Rəy və fayl yoxlamaları üçün kiçik texniki nümunələr."""

import pytest

from src.inputs import MAX_BYTES, csv_reviews, filter_reviews, valid_review


def test_bom_multiline_and_invalid_values():
    blob = '\ufeffid,review\r\n1,"Gözəl,\nsağ ol"\r\n2,\r\n\r\n3,123\r\n4,null'
    assert filter_reviews(csv_reviews(blob.encode())) == (["Gözəl,\nsağ ol"], 4)


@pytest.mark.parametrize(
    "data",
    [
        b"",
        b"review,review\nx,x",
        b"title\nHi",
        b"review\n\xff",
        b"review\n\x00",
        b'review\n"broken',
        b"review\n1,2",
        b"review,id\nshort",
        b"x" * (MAX_BYTES + 1),
    ],
    ids=[
        "empty",
        "duplicate",
        "missing",
        "encoding",
        "nul",
        "quotes",
        "extra",
        "short",
        "large",
    ],
)
def test_bad_csv(data):
    with pytest.raises(ValueError):
        csv_reviews(data)


@pytest.mark.parametrize(
    "value", [None, "", " ", "NULL", "NaN", "1234", "x" * 4001, 3.5]
)
def test_invalid(value):
    assert not valid_review(value)


def test_limits():
    with pytest.raises(ValueError):
        filter_reviews(["", "..."])
    with pytest.raises(ValueError):
        filter_reviews(["x"] * 501)
    assert filter_reviews(["x"] * 500)[1] == 0
