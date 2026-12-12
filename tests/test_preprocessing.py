import unicodedata

from src.preprocessing import az_lower, normalize, tokens


def test_az_unicode():
    raw = unicodedata.normalize("NFD", "ƏİIÖÜĞŞÇ")
    assert az_lower(raw) == "əiıöüğşç"
    assert tokens("QİYMƏT CATDIRILMA") == ["qiymet", "catdirilma"]


def test_keep_meaning():
    assert (
        normalize("  Yox,  yaxşı\ndeyil! amma... lakin 🙂")
        == "Yox, yaxşı deyil! amma... lakin 🙂"
    )
