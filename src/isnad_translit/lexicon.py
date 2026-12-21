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
    "صَفَحَات": "ṣafaḥât",
    # source: TDV DİA, "Zeydiyye" bibliography
    "أَخْبَار": "aḫbâr",
    "فِرَق": "fıraḳ",
    "مَصَابِيح": "meṣâbîḥ",
    "مَقَاتِل": "meḳātil",
    "عِقْد": "ʿiḳd",
    "رَبّ": "rabb",
    "بُلُوغ": "bulûġ",
    "مُرَاد": "murâd",
    # source: ISNAD 2nd Edition guide (isnadsistemi.org), section 8 and examples
    "سَعَادَة": "saʿâde",
    "عَرَب": "ʿarab",
    "عَرَبِيّ": "ʿarabiyy",
    "عَرَبِيَّة": "ʿarabiyye",
    "مَقَاصِد": "maḳāṣıd",
    # source: TDV DİA, "Zeydiyye" and "İbnü'l-Murtazâ" articles
    "مَقَالَات": "maḳālât",
    "لَطِيف": "laṭîf",
    # source: TDV DİA, "el-Burhân fî ʿulûmi'l-Ḳurʾân"
    "بُرْهَان": "burhân",
    # source: TDV DİA, "Şevkânî" and "Hâdî-İlelhak" articles
    "وَطَر": "vaṭar",
    "رَبَّانِيّ": "rabbânî",
    "مُنْتَقَى": "münteḳā",
    "مُنْتَهَى": "müntehe",
    "نَضِيد": "nażîd",
    "صَادِق": "ṣâdıḳ",
    # source: TDV DİA headwords "el-Ahkâmü's-Sultâniyye", "Islâhu'l-Mantık"
    "سُلْطَان": "sulṭân",
    "سُلْطَانِيَّة": "sulṭâniyye",
    "مَنْطِق": "manṭıḳ",
    # source: TDV DİA headword "Arafâtü'l-Ârifîn"
    "عَرَفَات": "ʿarafât",
    # source: TDV DİA headword "Semnûn b. Hamza"
    "حَمْزَة": "ḥamza",
    # names: silent waw of ʿAmr
    "عَمْرو": "ʿamr",
    "فَاسِق": "fâsıḳ",
}
# DİA plain spelling that is not the plain form of the isnad-tr spelling (e.g. ض as d).
# Source: TDV DİA headwords.
LEXICON_DIA: dict[str, str] = {
    "قُضَاة": "kudât",          # "Ahbârü'l-Kudât"
    # Common personal names in their Turkish DİA form (DİA headwords, e.g. "Abdullah b. Ali
    # b. Abdullah", "Abdurrahman b. Ebû Bekir", "Yûsuf b. Ömer", "Mâlik b. Osman").
    "مُحَمَّد": "muhammed",
    "أَحْمَد": "ahmed",
    "عَلِيّ": "ali",
    "حَسَن": "hasan",
    "عُثْمَان": "osman",
    "عُمَر": "ömer",
    "بَكْر": "bekir",
    "إِبْرَاهِيم": "ibrâhim",
    "إِسْمَاعِيل": "ismâil",
    "عَمْرو": "amr",
    "رَحْمَٰن": "rahman",
    "رَحْمَان": "rahman",
}

# Words in the list whose case vowel also follows usage: stem -> case vowel
CASE_TR: dict[str, str] = {}

# Particles: (form in pause, form before a joined article). Source: TDV DİA, "Şevkânî".
PARTICLE_TR: dict[str, tuple[str, str]] = {
    "عَلَى": ("ʿalâ", "ʿale"),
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
LEXICON_DIA = {_canon(k): v for k, v in LEXICON_DIA.items()}
CASE_TR = {_canon(k): v for k, v in CASE_TR.items()}
PARTICLE_TR = {_canon(k): v for k, v in PARTICLE_TR.items()}
