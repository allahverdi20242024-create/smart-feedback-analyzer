"""Sadə lüğət müqayisəsi. Öyrədilmiş model və ya ehtiyat proqnoz deyil."""

from src.preprocessing import tokens

POSITIVE = (
    "ela",
    "yaxsi",
    "super",
    "gozel",
    "mohtesem",
    "beyen",
    "razi",
    "munasib",
    "ucuz",
    "serfeli",
    "keyfiyyetli",
    "mohkem",
    "rahat",
    "nezaket",
    "mehriban",
    "tesekkur",
    "sevind",
    "vaxtinda",
    "suretli",
)
NEGATIVE = (
    "pis",
    "berbad",
    "bahali",
    "bahadir",
    "gecik",
    "narazi",
    "kobud",
    "keyfiyyetsiz",
    "xarab",
    "sinib",
    "qusurlu",
    "dehset",
    "islemir",
    "catmadi",
    "bezd",
    "beyenme",
    "beyenmi",
    "bosa",
    "zeyif",
    "yararsiz",
    "pesman",
)


def polarity_votes(words: list[str]) -> list[int]:
    """Söz köklərinin səsini toplayır, yanaşı inkar işarəni dəyişir."""
    votes = []
    for i, word in enumerate(words):
        if word.startswith(NEGATIVE) or word == "baha":
            vote = -1
        elif word.startswith(POSITIVE):
            vote = 1
        else:
            continue
        if i + 1 < len(words) and words[i + 1].startswith(("deyil", "yox")):
            vote *= -1
        votes.append(vote)
    return votes


def balanced_contrast(text: str) -> bool:
    """İki hissədə bir-birinə zidd tək qiymətləndirmə varsa balans qəbul edir."""
    words = tokens(text)
    pivots = [i for i, word in enumerate(words) if word in {"amma", "lakin", "ancaq"}]
    if len(pivots) != 1:
        return False
    i = pivots[0]
    left = polarity_votes(words[:i])
    right = polarity_votes(words[i + 1 :])
    return len(left) == len(right) == 1 and left[0] == -right[0]


def baseline(text: str) -> str:
    """Sözlərin səs çoxluğuna görə sadə müqayisə nəticəsi."""
    score = sum(polarity_votes(tokens(text)))
    if score == 0:
        return "Neutral"
    return "Positive" if score > 0 else "Negative"
