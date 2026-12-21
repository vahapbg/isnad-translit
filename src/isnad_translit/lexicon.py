"""Words whose Turkish vowels follow usage, not the general rules.

Key: the word's vocalized Arabic stem without article, prefix, final case vowel and
shadda-free spelling as typed. Value: the Turkish (ISNAD/DİA) stem without the case vowel.
Add entries with a source. Run tests after each change.
"""
from __future__ import annotations

import re

LEXICON_TR: dict[str, str] = {
    # source: TDV DİA, "İbnü'l-Murtazâ" bibliography
    "ثَقَافِيّ": "s̱eḳāfî",
    "مَصَادِر": "meṣâdir",
    "وُصُول": "vüṣûl",
    "أَطْهَار": "eṭhâr",
    "زَخَّار": "zeḫḫâr",
    "رَوْضَة": "ravża",
    "نَضِيرَة": "nażîre",
    "ضَوْء": "ḍavʾ",
    # source: TDV DİA, "Zeydiyye" bibliography
    "أَخْبَار": "aḫbâr",
    "فِرَق": "fıraḳ",
    "مَصَابِيح": "meṣâbîḥ",
    "مَقَاتِل": "meḳātil",
    "عِقْد": "ʿiḳd",
    "رَبّ": "rabb",
    "بُلُوغ": "bulûġ",
    "مُرَاد": "murâd",
}
# Words in the list whose case vowel also follows usage: stem -> case vowel
CASE_TR: dict[str, str] = {
    "أَخْبَار": "u",
}


def _canon(raw: str) -> str:
    """Canonical spelling: marks of each letter in a fixed order, no sukun."""
    out, marks = [], []
    for ch in raw:
        if "\u064b" <= ch <= "\u0652" or ch == "\u0670":
            if ch != "\u0652":
                marks.append(ch)
            continue
        out.append("".join(sorted(marks)))
        marks = []
        out.append(ch)
    out.append("".join(sorted(marks)))
    return "".join(out)


def lexicon_key(word) -> str:
    raw = word.raw.lstrip("*")
    if "+" in raw:
        raw = raw.split("+", 1)[1]
    if word.article:
        raw = re.sub("^(?:[وفبك][\u064e\u0650]?)?(?:ا|ٱ)[\u064e-\u0652]*ل[\u0652]?", "", raw)
        raw = re.sub("^ل\u0650?ل[\u0652]?", "", raw)
        if word.sun:
            raw = re.sub("^([^\u064b-\u0652])([\u064b-\u0652]*)", lambda m: m.group(1) + m.group(2).replace("\u0651", ""), raw)
    m = re.search("[\u064b-\u0651]+$", raw)               # final case vowel / tanwin (keep shadda)
    if m:
        raw = raw[:m.start()] + ("\u0651" if "\u0651" in m.group(0) else "")
    return _canon(raw)


LEXICON_TR = {_canon(k): v for k, v in LEXICON_TR.items()}
CASE_TR = {_canon(k): v for k, v in CASE_TR.items()}
