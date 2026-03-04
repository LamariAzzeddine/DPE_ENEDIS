import re
from unidecode import unidecode

def clean_text(s):
    if s is None:
        return ""
    s = unidecode(str(s)).upper().strip()
    s = re.sub(r"[^A-Z0-9\s\-']", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s

def normalize_number(n):
    s = clean_text(n).replace(" ", "")
    return s.replace("BIS", "B").replace("TER", "T")

def normalize_voie(type_voie, libelle_voie):
    tv = clean_text(type_voie)
    lv = clean_text(libelle_voie)
    return f"{tv} {lv}".strip()
