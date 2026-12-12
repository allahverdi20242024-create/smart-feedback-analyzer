"""Modelin qərarını az sayda izah edilə bilən hallarda dəqiqləşdirir."""

import re
from dataclasses import dataclass

from src.baseline import balanced_contrast
from src.preprocessing import tokens
from src.topic_classifier import clauses, service_hours

# Bu hədd kalibrasiya deyil, yalnız insan yoxlamasına yönləndirmək üçündür.
REVIEW_THRESHOLD = 0.60
REJECTION = re.compile(
    r"\b(?:almaram|almayacam|almayacagam|qaytaracam|qaytaracagam|"
    r"tovsiye (?:etmirem|etmerem)|bir daha \w+ (?:vermerem|etmerem)|"
    r"pesmanam|naraziyam|razi (?:deyilem|qalmadim)|pulumu geri isteyirem)\b"
)
FAILURE = re.compile(
    r"\b(?:catla(?:yib|di|mis|yaraq)|sin(?:ib|di|iq)|qiril(?:ib|di)|"
    r"sokul(?:ub|du)|yirtil(?:ib|di)|xarab (?:oldu|olub|cixdi)|"
    r"islemir|islemedi|acilmir|yanmir|qopdu|qopub|nasazdir|"
    r"cizildi|cizilib|catismir|eskikdir|eksikdir|"
    r"cavab (?:yoxdur|yox|vermediler|vermir|vermedi)|catmadi|catmayib)\b"
)
# Müsbət səslənən ifadə təkbaşına sarkazm sübutu deyil.
PRAISE = re.compile(
    r"\b(?:ela|super|mohtesem|bravo|aferin|ne gozel|ne suretli|tesekkur\w*)\b"
)
WAIT = re.compile(
    r"\b(?:gozle\w*|gecik\w*|sifaris\w*|catdir\w*|kuryer\w*|cavab\w*|baglama\w*)\b"
)
DURATION = re.compile(
    r"\b(\d{1,3}|bir|iki|uc|dord|bes|alti|yeddi|on) (gun|hefte|ay)(?:ye|ya|e|a|dir|dan|den)?\b"
)
NUMBERS = {
    "bir": 1,
    "iki": 2,
    "uc": 3,
    "dord": 4,
    "bes": 5,
    "alti": 6,
    "yeddi": 7,
    "on": 10,
}


@dataclass(frozen=True)
class Decision:
    label: str
    reason: str = ""
    warning: str = ""


def long_wait(phrase: str) -> bool:
    """Müddət yalnız sifariş və ya gözləmə kontekstində yoxlanır."""
    if not WAIT.search(phrase):
        return False
    for amount, unit in DURATION.findall(phrase):
        count = int(amount) if amount.isdigit() else NUMBERS[amount]
        if count * {"gun": 1, "hefte": 7, "ay": 30}[unit] >= 5:
            return True
    return False


def decide(text: str, model_label: str, confidence: float) -> Decision:
    """Aydın yekun fikri qoruyur, şübhəli tərifi ayrıca işarələyir."""
    phrase = " ".join(tokens(text))
    warning = "Modelin balı aşağıdır." if confidence < REVIEW_THRESHOLD else ""
    # İki zidd sifət inkar edilibsə və ayrıca hökm yoxdursa ton neytraldır.
    both = re.fullmatch(r"ne (yaxsi|pis)\w* ne (?:de )?(pis|yaxsi)\w*", phrase)
    if both and both[1] != both[2]:
        return Decision("Neutral", "Hər iki qiymətləndirmə inkar edilir.", warning)
    if REJECTION.search(phrase) and not re.search(
        r"\b(?:eger|olsa|evvel|dusunurdum|fikrimi deyisdim|amma indi)\b", phrase
    ):
        return Decision("Negative", "Açıq imtina və ya narazılıq var.", warning)

    # Şərt, sonradan həll edilmiş problem və inkar qəti hökm üçün uyğun deyil.
    uncertain = re.search(
        r"\b(?:eger|olsa|deyildi|deyil|duzeldi|duzeltdiler|deyisdiler|hell etdiler|indi isleyir|sikayetim yoxdur)\b",
        phrase,
    )
    # “Xidmət mərkəzi bazar günü işləmir” cihaz nasazlığı demək deyil.
    failure = False
    if not uncertain:
        for part in clauses(text):
            segment = " ".join(tokens(part))
            if service_hours(segment):
                segment = re.sub(r"\b(?:islemir|islemedi|acilmir)\b", "", segment)
            if FAILURE.search(segment):
                failure = True
                break
    contrast = balanced_contrast(text)
    delay = long_wait(phrase)
    if PRAISE.search(phrase) and (failure or delay) and not contrast and not uncertain:
        warning = "Sarkazm ehtimalı var. Təriflə problemin kontekstini yoxlayın."
        irony = re.search(r"\b(?:cemi|topu topu|nece de|lap|bravo|imis|guya)\b", phrase)
        # Bayram və ya tədbir üçün gözlənilən tarix artıq keçib.
        missed_event = re.search(
            r"\b(?:ad gun\w*|toy\w*|bayram\w*|tedbir\w*|ved edilen tarix\w*|vaxt\w* bitdi\w*) "
            r"(?:\w+ ){0,4}sonra\b",
            phrase,
        )
        if failure or (delay and (irony or missed_event)):
            return Decision(
                "Negative", "Tərif şikayətlə ziddiyyət təşkil edir.", warning
            )
    if failure:
        return Decision(
            "Negative", "Rəydə açıq nasazlıq və ya xidmət problemi var.", warning
        )
    # Aydın yekun məmnunluq varsa onu balans kimi neytrallaşdırmırıq.
    verdict = re.search(
        r"\b(?:yene alaram|yeniden alaram|memnunam|razi qaldim|tovsiye edirem|tam raziyam)\b",
        phrase,
    )
    if contrast and not uncertain and not verdict:
        return Decision("Neutral", "Müsbət və mənfi fikirlər tarazdır.", warning)
    return Decision(model_label, warning=warning)
