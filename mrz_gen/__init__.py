"""Build valid TD1 / TD3 MRZ lines with ICAO 9303 check digits (for test data)."""
import re
import unicodedata

__all__ = ["check_digit", "build_mrz"]

_W = (7, 3, 1)


def check_digit(text):
    total = 0
    for i, ch in enumerate(text):
        if ch == "<":
            v = 0
        elif "0" <= ch <= "9":
            v = ord(ch) - 48
        elif "A" <= ch <= "Z":
            v = ord(ch) - 55
        else:
            raise ValueError("character not allowed in an MRZ field: %r" % ch)
        total += v * _W[i % 3]
    return total % 10


def _norm(value):
    text = unicodedata.normalize("NFKD", str(value or "")).upper()
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return re.sub(r"[^A-Z0-9]", "<", text)


def _fit(value, width):
    return _norm(value)[:width].ljust(width, "<")


def _name(surname, given, width):
    s = "<".join(w for w in re.split(r"\s+", str(surname or "").strip()) if w)
    g = "<".join(w for w in re.split(r"\s+", str(given or "").strip()) if w)
    return _fit(s + "<<" + g if g else s, width)


def _ymd(iso):
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", str(iso or ""))
    if not m:
        return None
    return m.group(1)[2:] + m.group(2) + m.group(3)


def _sex(v):
    v = str(v or "").upper()[:1]
    return v if v in ("M", "F") else "<"


def build_mrz(fields, fmt="TD3"):
    """Return {"format", "lines", "text", "errors"}. `fields` uses ISO dates and plain (non MRZ) names."""
    errors = []
    dob, exp = _ymd(fields.get("birth_date")), _ymd(fields.get("expiry_date"))
    if dob is None:
        errors.append("birth_date must be YYYY-MM-DD")
    if exp is None:
        errors.append("expiry_date must be YYYY-MM-DD")
    number = _norm(fields.get("document_number"))
    if len(number) > 9:
        errors.append("document_number is longer than 9 characters")
    if fmt not in ("TD1", "TD3"):
        errors.append("format must be TD1 or TD3")
    if errors:
        return {"format": fmt, "lines": None, "text": None, "errors": errors}
    number = number.ljust(9, "<")
    doc_type = _fit(fields.get("document_type") or "P", 2)
    country = _fit(fields.get("issuing_country"), 3)
    nat = _fit(fields.get("nationality") or fields.get("issuing_country"), 3)
    sex = _sex(fields.get("sex"))
    optional = _norm(fields.get("optional_data"))
    dcd, ecd, ncd = check_digit(dob), check_digit(exp), check_digit(number)
    if fmt == "TD3":
        l1 = doc_type + country + _name(fields.get("surname"), fields.get("given_names"), 39)
        opt = optional[:14].ljust(14, "<")
        ocd = str(check_digit(opt)) if optional else "0"
        body = number + str(ncd) + nat + dob + str(dcd) + sex + exp + str(ecd) + opt + ocd
        comp = check_digit(body[0:10] + body[13:20] + body[21:43])
        lines = [l1, body + str(comp)]
    else:
        opt1 = optional[:15].ljust(15, "<")
        l1 = doc_type + country + number + str(ncd) + opt1
        l2a = dob + str(dcd) + sex + exp + str(ecd) + nat
        opt2 = "<" * 11
        comp = check_digit(l1[5:30] + l2a[0:7] + l2a[8:15] + opt2)
        lines = [l1, l2a + opt2 + str(comp), _name(fields.get("surname"), fields.get("given_names"), 30)]
    return {"format": fmt, "lines": lines, "text": "\n".join(lines), "errors": []}
