"""Text normalisation against simple obfuscation: look-alike letters, spaced-out letters,
zero-width characters and digit-for-letter swaps."""
import re
import unicodedata

# Cyrillic/Greek letters that look like Latin letters
HOMOGLYPHS = {
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p", "\u0441": "c",
    "\u0445": "x", "\u0443": "y", "\u0456": "i", "\u0455": "s", "\u0458": "j",
    "\u03bf": "o", "\u03b1": "a", "\u03b5": "e", "\u03c1": "p",
}
ZERO_WIDTH = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff"), None)
SPACED = re.compile(r"\b(?:[A-Za-z] ){3,}[A-Za-z]\b")
LEET = re.compile(r"(?<=[A-Za-z])[0@](?=[A-Za-z])")


def normalize(text: str) -> str:
    t = unicodedata.normalize("NFKC", str(text))
    t = t.translate(ZERO_WIDTH)
    t = "".join(HOMOGLYPHS.get(c, c) for c in t)
    t = SPACED.sub(lambda m: m.group(0).replace(" ", ""), t)
    t = LEET.sub(lambda m: {"0": "o", "@": "a"}[m.group(0)], t)
    return re.sub(r"\s+", " ", t).strip()