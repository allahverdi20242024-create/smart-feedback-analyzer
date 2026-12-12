"""Model və qaydalar üçün mətnin ayrı təqdimatları."""

import re
import unicodedata

AZ_CASE = str.maketrans({"I": "ı", "İ": "i"})
ASCII = str.maketrans("əıöüğşç", "eiougsc")


def normalize(text: str) -> str:
    """Durğu işarələrini, inkarı, emojiləri və registri model üçün saxlayır."""
    return " ".join(unicodedata.normalize("NFC", text).split())


def az_lower(text: str) -> str:
    """Azərbaycan dilində I və İ müxtəlif kiçik hərflərə çevrilir."""
    return normalize(text).translate(AZ_CASE).lower()


def tokens(text: str) -> list[str]:
    """Yalnız qaydalarda diakritikasız yazılışları da müqayisə edir."""
    return re.findall(r"[a-z0-9]+", az_lower(text).translate(ASCII))
