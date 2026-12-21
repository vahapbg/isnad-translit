"""Transliteration of vocalized Arabic into Latin script.

Input: Arabic with harakat (vowel marks). Write a case vowel (i'rab) only where
the Turkish style shows it, e.g. the izafet vowel in Telḫîṣü'l-edille.

Markers in the input:
  *word   capitalize this word (proper noun, book title inside a title)
  وَ+word  split a prefix (wa-, li-, bi-, fa-, ka-) from a word that is not
          written with the article. With the article (وال، لل، بال) no marker
          is needed.
  : ; , . ( )  punctuation ends a phrase and is copied to the output.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

FATHA, DAMMA, KASRA = "\u064e", "\u064f", "\u0650"
SUKUN, SHADDA = "\u0652", "\u0651"
TANWIN = {"\u064b": "a", "\u064c": "u", "\u064d": "i"}
DAGGER_ALIF = "\u0670"
MADDA = "\u0653"
SHORT = {FATHA: "a", DAMMA: "u", KASRA: "i"}
TATWEEL = "\u0640"

HAMZA_FORMS = {"أ": "a", "إ": "i", "ؤ": None, "ئ": None, "ء": None, "ٱ": None}
CONSONANTS = set("بتثجحخدذرزسشصضطظعغفقكلمنهوي" "پچژگڭ" "ة")
SUN = set("تثدذرزسشصضطظلن")
PREFIX_LETTERS = {"و": "wa", "ف": "fa", "ب": "bi", "ك": "ka", "ل": "li"}
PUNCT = set(":;,.()[]،؛")

# Words treated as particles: a preceding word does not keep its case vowel.
PARTICLES = {"في", "فى", "من", "عن", "على", "علي", "الى", "إلى", "إلي", "مع", "حتى", "ثم", "او", "أو",
             "ام", "أم", "بين", "عند", "لدى", "منذ", "قبل", "بعد", "حول", "دون", "نحو", "و", "ف"}


@dataclass
class Seg:
    cons: str            # Arabic consonant ("ء" for hamza, "ة" for ta marbuta)
    vowel: str | None    # a i u (short), A I U (long), None (no vowel)
    case: bool = False   # this is the final short vowel of the word (case ending)


@dataclass
class Word:
    raw: str
    prefix: str | None = None      # wa, li, bi, fa, ka
    article: bool = False
    sun: bool = False              # article assimilated to a sun letter
    segs: list[Seg] = field(default_factory=list)
    cap: bool = False
    punct_after: str = ""
    is_particle: bool = False
    final_iyy: bool = False        # ends in -iyy (nisba) -> long i in pause


def _strip(s: str) -> str:
    return re.sub("[\u064b-\u0652\u0670\u0653]", "", s)


def _letters(s: str):
    """Yield (letter, marks) pairs."""
    out = []
    for ch in s:
        if ch == TATWEEL:
            continue
        if "\u064b" <= ch <= "\u0653" or ch == DAGGER_ALIF:
            if out:
                out[-1][1].append(ch)
            continue
        out.append([ch, []])
    return out


def parse_word(token: str) -> Word:
    w = Word(raw=token)
    if token.startswith("*"):
        w.cap, token = True, token[1:]
    if "+" in token:
        p, token = token.split("+", 1)
        w.prefix = PREFIX_LETTERS.get(_strip(p))
    bare = _strip(token)
    w.is_particle = bare in PARTICLES and w.prefix is None
    if bare == "من" and FATHA in token:
        w.is_particle = False          # مَن (men) is a pronoun, not the particle مِن
    L = _letters(token)
    # prefix + article: وال فال بال كال, li + article: لل
    if w.prefix is None and len(L) >= 3 and L[0][0] in "وفبك" and L[1][0] in "اٱ" and L[2][0] == "ل" \
            and len(bare) > 3:
        w.prefix, w.article, L = PREFIX_LETTERS[L[0][0]], True, L[2:]
    elif w.prefix is None and len(L) >= 3 and L[0][0] == "ل" and L[1][0] == "ل" and KASRA in L[0][1]:
        w.prefix, w.article, L = "li", True, L[1:]
    elif len(L) >= 2 and L[0][0] in "اٱ" and L[1][0] == "ل" and len(bare) > 2:
        w.article, L = True, L[1:]
    if w.article:
        # L[0] is the lam of the article
        lam_marks = L[0][1]
        L = L[1:]
        if L and L[0][0] in SUN and SHADDA in L[0][1] and SUKUN not in lam_marks:
            w.sun = True
            L[0][1] = [m for m in L[0][1] if m != SHADDA]
    _segments(w, L)
    return w


def _segments(w: Word, L):
    segs: list[Seg] = []
    i = 0
    while i < len(L):
        ch, marks = L[i]
        vowel = next((SHORT[m] for m in marks if m in SHORT), None)
        tanwin = next((TANWIN[m] for m in marks if m in TANWIN), None)
        if ch == "آ":
            segs.append(Seg("ء", "A"))
            i += 1
            continue
        if ch in HAMZA_FORMS:
            cons = "ء"
            if vowel is None and tanwin is None and ch in "أإ" and SUKUN not in marks:
                vowel = HAMZA_FORMS[ch]
            if ch == "ا" or ch == "ٱ":
                cons = "ء"
        elif ch == "ا":
            # alif without hamza: long a after fatha, or word-initial wasla
            if segs and segs[-1].vowel in ("a", None):
                segs[-1].vowel = "A"
                i += 1
                continue
            cons = "ء"
            if vowel is None:
                vowel = "i"
        elif ch == "ى":
            if segs:
                segs[-1].vowel = "A"
            i += 1
            continue
        elif ch in ("ي", "و") and vowel is None and tanwin is None and SHADDA not in marks and segs:
            prev = segs[-1]
            if (ch == "ي" and prev.vowel == "i") or (ch == "و" and prev.vowel == "u"):
                prev.vowel = prev.vowel.upper()
                i += 1
                continue
            cons = ch
        elif ch in CONSONANTS:
            cons = ch
        else:
            i += 1
            continue
        if DAGGER_ALIF in marks:
            vowel = "A"
        if SHADDA in marks:
            segs.append(Seg(cons, None))
        if tanwin:
            vowel = tanwin
        segs.append(Seg(cons, vowel))
        i += 1
    # nisba -iyy at the end (يّ after kasra, no case vowel kept)
    if len(segs) >= 2 and segs[-1].cons == "ي" and segs[-2].cons == "ي" and segs[-2].vowel is None:
        w.final_iyy = True
    if segs and segs[-1].vowel in ("a", "i", "u"):
        segs[-1].case = True
    w.segs = segs


def tokenize(text: str) -> list[Word]:
    text = re.sub(r"\s+", " ", text.strip())
    words: list[Word] = []
    for tok in text.split(" "):
        punct = ""
        while tok and tok[-1] in PUNCT:
            punct = tok[-1] + punct
            tok = tok[:-1]
        if tok:
            w = parse_word(tok)
            w.punct_after = punct
            words.append(w)
        elif words:
            words[-1].punct_after += punct
    return words
