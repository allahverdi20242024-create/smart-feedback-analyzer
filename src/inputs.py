"""CSV və sətir siyahısı üçün ortaq yoxlamalar."""

import csv
from io import StringIO

MAX_BYTES = 2 * 1024 * 1024
MAX_REVIEWS = 500
MAX_LENGTH = 4000
MISSING = {"na", "nan", "n/a", "null", "none", "<na>"}


def valid_review(value: object) -> bool:
    """Boş, xüsusi itkin dəyərli və mətnsiz sətirləri tanıyır."""
    return (
        isinstance(value, str)
        and len(value) <= MAX_LENGTH
        and value.strip().lower() not in MISSING
        and any(c.isalpha() for c in value)
        and not any(ord(c) < 32 and c not in "\r\n\t" for c in value)
    )


def csv_reviews(content: bytes) -> list[str]:
    """UTF-8 CSV-də boş sətirləri saymaq üçün saxlayır, pozulmuş strukturu rədd edir."""
    if len(content) > MAX_BYTES:
        raise ValueError("CSV faylının ölçüsü 2 MB-dan çox olmamalıdır.")
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("CSV faylını UTF-8 formatında saxlayın.") from exc
    if "\0" in text:
        raise ValueError("Faylda etibarsız simvol var. UTF-8 CSV seçin.")
    reader = csv.reader(StringIO(text, newline=""), strict=True)
    try:
        header = [name.strip() for name in next(reader, [])]
        if (
            header.count("review") != 1
            or "" in header
            or len(set(header)) != len(header)
        ):
            raise ValueError("Unikal başlıqlar və bir 'review' sütunu tələb olunur.")
        column = header.index("review")
        reviews = []
        for row in reader:
            if not row or (len(row) == 1 and not row[0].strip()):
                reviews.append("")
            elif len(row) != len(header):
                raise ValueError(
                    f"CSV sətri {reader.line_num} – sütun sayı yanlışdır. "
                    "Vergüllü rəyi dırnağa alın."
                )
            else:
                reviews.append(row[column])
        return reviews
    except csv.Error as exc:
        raise ValueError(
            f"CSV formatı yanlışdır. {reader.line_num}-ci sətri yoxlayın."
        ) from exc


def filter_reviews(rows: list[str]) -> tuple[list[str], int]:
    """Etibarlı rəyləri və ötürülmüş sətir sayını qaytarır."""
    valid = [row for row in rows if valid_review(row)]
    if not valid:
        raise ValueError(
            "Ən azı bir mətn rəyi daxil edin (1–4000 simvol, ən azı bir hərf)."
        )
    if len(valid) > MAX_REVIEWS:
        raise ValueError("Bir dəfəyə ən çox 500 etibarlı rəy göndərin.")
    return valid, len(rows) - len(valid)
