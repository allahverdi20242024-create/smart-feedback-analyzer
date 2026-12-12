"""Mövzuları hər cümlə hissəsi üçün ayrıca tapıb birləşdirir."""

import re

from src.preprocessing import az_lower, tokens

# Çoxmənalı sözlər kök siyahısından kənarda, yaxın sözlərlə birgə yoxlanır.
STEMS = {
    "Price": (
        "qiymet qiymat qiymt qimet giymet ucuz bahal bahad bahay bahac "
        "endirim serfeli manat mebleg budce xerci tarif neceye pulsuz "
        "kupon kampaniya guzest maliyet qepik odenis"
    ),
    "Service": (
        "xidmet xidmat xidmed xismet servis serviz destek satic operator konsultant "
        "isciler iscisi personal meslehetci emekdas menecer muamele davranis "
        "nezaket kobud mehriban cavab qaytarma refdar reftar kassir "
        "temsilci qaynarxett zemanet"
    ),
    "Quality": (
        "keyfiy keyfiet material materyal parca tikis mohkem davaml dozuml "
        "xarab qusur defekt zede siniq sinib sindi qirildi qirilib ciziq cizil yirtil "
        "soldu solub saxta orijinal nasaz qiris dagildi sokuldu sokulub qopdu qopub "
        "paslan catla deformas qirilgan sizdir soyuldu soyulub qalinliq yanmir "
        "ezil eyil lekeli desik natamam"
    ),
    "Delivery": (
        "catdir catiril kuryer kurier kargo karqo poct dasinma gonderis tehvil "
        "teslim unvana catdi catib catmadi catmayib catacaq catmir "
        "catanda catmasi catmag dagitim"
    ),
}
TOPICS = tuple(STEMS)
ROOTS = {name: tuple(stems.split()) for name, stems in STEMS.items()}
PARTS = re.compile(r"[,;.!?…]+|\b(?:amma|ancaq|lakin|halbuki|ve|və)\b")
MONEY = re.compile(
    r"\b(?:pul(?:u(?:m(?:a|u|un)?|na|nu|ndan|muz)?|a|dan|la|un)?|\d*(?:azn|manat))\b"
)
REFUND = re.compile(
    r"\b(?:geri (?:odenis|odeme|qaytar)\w*|(?:pul\w*|odenis\w*|vesait\w*) "
    r"(?:geri )?(?:qaytar\w*|qayit\w*|iade\w*|geri)|iade\w*)\b"
)
SHIPPING = re.compile(
    r"\b(?:sifaris\w*|baglama\w*|mehsul\w*|paket\w*|qapiya|unvan\w*|evime|eve)\b"
)
MOVEMENT = re.compile(
    r"\b(?:getir\w*|gonder\w*|yoldadir|gel(?:di\w*|ib|me\w*|en\w*|ecek\w*))\b"
)
STAFF = re.compile(
    r"\b(?:merkez\w*|ofis\w*|filial\w*|magaza\w*|satic\w*|operator\w*|isci\w*|komanda\w*|personal\w*|emekdas\w*|qaynar xett)\b"
)
OPERATION = re.compile(r"\b(?:isley\w*|islem\w*|isledi\w*|acilmir)\b")
# “Satıcı telefonun işləmədiyini dedi” cümləsində fel telefona aiddir.
DEVICE = re.compile(
    r"\b(?:cihaz\w*|telefon\w*|adapter\w*|mehsul\w*|aparat\w*|noutbuk\w*|"
    r"komputer\w*|duyme\w*|ekran\w*|lampa\w*|texnika\w*|motor\w*)\b"
)
DAMAGE = re.compile(
    r"\b(?:reng\w* (?:getdi|cixdi|atdi|sol\w*)|suyu kecir\w*|ses kesilir|"
    r"(?:alt\w*|daban\w*|yapisqan\w*|hisse\w*|qulp\w*) (?:\w+ ){0,3}ayril\w*|"
    r"(?:komplekt\w*|dest(?:in|den|de|i)?|qutu\w*|hisse\w*|detal\w*|aksesuar\w*|eded\w*) "
    r"(?:\w+ ){0,4}(?:eskik\w*|catism\w*|yox\w*|eksik\w*)|"
    r"(?:eskik|eksik) (?:hisse|detal)\w*)\b"
)


def clauses(text: str) -> list[str]:
    """Vergül və bağlayıcı iki fərqli obyektin əlamətlərini ayıra bilər."""
    return [part for part in PARTS.split(az_lower(text)) if part.strip()]


def service_hours(phrase: str) -> bool:
    """İş saatı ilə bağlı ifadəni cihazın işindən ayırır."""
    return bool(
        STAFF.search(phrase) and OPERATION.search(phrase) and not DEVICE.search(phrase)
    )


def _part_topics(part: str) -> set[str]:
    phrase = " ".join(tokens(part))
    found = set()
    if REFUND.search(phrase):
        found.add("Service")
        # Qaytarma proseduru təkbaşına qiymət haqqında məlumat vermir.
        phrase = REFUND.sub(" ", phrase)
    words = phrase.split()
    found.update(
        name for name, roots in ROOTS.items() if any(w.startswith(roots) for w in words)
    )
    if MONEY.search(phrase) or "₼" in part or "baha" in words:
        found.add("Price")
    if "isci" in words or re.search(
        r"\b(?:komek et\w*|yardim et\w*|canli cat|qaynar xett|zeng merkezi|is saat\w*)\b",
        phrase,
    ):
        found.add("Service")
    if OPERATION.search(phrase):
        found.add("Service" if service_hours(phrase) else "Quality")
    if DAMAGE.search(phrase):
        found.add("Quality")

    # “Məhsul xoşuma gəldi” və “məhsul gəldi” fərqli mənalar daşıyır.
    shipping = re.sub(r"\b(?:xos\w*|aglim\w*|ele) gel\w*\b", "", phrase)
    if SHIPPING.search(shipping) and MOVEMENT.search(shipping):
        found.add("Delivery")
    if any(w.startswith("gecik") for w in words) and (
        SHIPPING.search(phrase) or "Service" not in found
    ):
        found.add("Delivery")
    return found


def classify_topics(text: str) -> list[str]:
    """Hər uyğun mövzunu yalnız bir dəfə, sabit sıra ilə qaytarır."""
    found = set()
    for part in clauses(text):
        found.update(_part_topics(part))
    return [topic for topic in TOPICS if topic in found]
