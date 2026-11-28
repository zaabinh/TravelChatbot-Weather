"""Resolve user-typed location names (with/without diacritics, any case) to canonical names."""
import re
import unicodedata
from difflib import get_close_matches


def normalize_text(s: str) -> str:
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


class LocationResolver:
    def __init__(self, names):
        self._by_norm = {normalize_text(n): n for n in names}

    def resolve(self, query: str) -> str | None:
        q = normalize_text(query)
        if q in self._by_norm:
            return self._by_norm[q]
        m = get_close_matches(q, self._by_norm, n=1, cutoff=0.85)  # typo tolerance; strict to avoid wrong city
        return self._by_norm[m[0]] if m else None
