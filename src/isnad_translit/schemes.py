"""Output schemes. Each scheme renders a list of parsed words into Latin script.

isnad-tr : ISNAD, Turkish text (dotted transcription, as in TDV DİA bibliographies)
isnad-en : ISNAD, English text (follows Brill EI3)
dia      : TDV İslâm Ansiklopedisi plain spelling without dots (headwords, author names in ISNAD)
"""
from __future__ import annotations

import re

from .core import Seg, Word, tokenize
from .lexicon import CASE_TR, LEXICON_DIA, LEXICON_TR, PARTICLE_TR, lexicon_key

APOS = "\u2019"

TR_CONS = {"ء": "ʾ", "ب": "b", "ت": "t", "ث": "s̱", "ج": "c", "ح": "ḥ", "خ": "ḫ", "د": "d", "ذ": "ẕ",
           "ر": "r", "ز": "z", "س": "s", "ش": "ş", "ص": "ṣ", "ض": "ż", "ط": "ṭ", "ظ": "ẓ", "ع": "ʿ",
           "غ": "ġ", "ف": "f", "ق": "ḳ", "ك": "k", "ل": "l", "م": "m", "ن": "n", "ه": "h", "و": "v",
           "ي": "y", "پ": "p", "چ": "ç", "ژ": "j", "گ": "g", "ڭ": "ñ", "ة": "t"}
EN_CONS = dict(TR_CONS, **{"ث": "th", "ج": "j", "خ": "kh", "ذ": "dh", "ش": "sh", "ض": "ḍ", "غ": "gh",
                           "ق": "q", "و": "w", "ژ": "zh"})

# Turkish vowel quality rules (derived from ISNAD / TDV DİA examples)
HEAVY = set("صطظقغخعح")        # fatha -> a, damma -> u next to these
KASRA_HEAVY = set("صطظقغ")      # kasra -> ı after these
LONG_HEAVY = set("قغ")          # long vowels take a macron (ā ī ū) after these
FATHA_NEXT = set("صطظقغخ")      # fatha -> a before these
CASE_U = set("حعخغق")           # case damma -> u (not ü) after these

TR_PREFIX = {"wa": "ve", "li": "li", "bi": "bi", "fa": "fe", "ka": "ke"}
EN_PREFIX = {"wa": "wa", "li": "li", "bi": "bi", "fa": "fa", "ka": "ka"}


def _tr_upper(s: str) -> str:
    return s.replace("i", "İ").replace("ı", "I").upper() if s else s


def _cap(s: str, turkish: bool) -> str:
    """Capitalize the first letter, skipping ʿ and ʾ."""
    for k, ch in enumerate(s):
        if ch.isalpha() and ch not in "ʿʾ":
            up = _tr_upper(ch) if turkish else ch.upper()
            return s[:k] + up + s[k + 1:]
    return s


def _keep_final(words: list[Word], k: int) -> bool:
    """Does word k keep its final (case) vowel? Only if the vowel is written."""
    w = words[k]
    if not w.segs or not w.segs[-1].case or w.punct_after or k + 1 >= len(words):
        return False
    nxt = words[k + 1]
    if nxt.article and nxt.prefix is None:
        return True
    return not w.article and not nxt.is_particle and nxt.prefix is None


def _prev_back(out: list[str], k: int) -> bool:
    prev = next((out[j] for j in range(k - 1, -1, -1) if out[j]), "")
    return prev in ("a", "â", "ā", "ı", "u", "û", "ū")


def _tr_vowels(segs: list[Seg], keep_final: bool) -> list[str]:
    n = len(segs)
    out: list[str] = [""] * n
    for k, s in enumerate(segs):
        v = s.vowel
        if v is None:
            continue
        if k == n - 1 and s.case and not keep_final:
            continue
        on = s.cons
        nxt = segs[k + 1].cons if k + 1 < n else ""
        if v == "A":
            out[k] = "ā" if on in LONG_HEAVY else "â"
        elif v == "I":
            out[k] = "ī" if on in LONG_HEAVY else "î"
        elif v == "U":
            out[k] = "ū" if on in LONG_HEAVY else "û"
        elif v == "a":
            prev = next((out[j] for j in range(k - 1, -1, -1) if out[j]), "")
            # the next consonant closes the syllable (no vowel, or only a case vowel)
            nxt_closes = k + 1 < n and (segs[k + 1].vowel is None or (k + 1 == n - 1 and segs[k + 1].case))
            # before a heavy consonant: a if it closes the syllable, or after a back vowel (harmony)
            back_before = prev in ("a", "ā", "u", "ū", "ı")
            heavy = on in HEAVY or ((nxt in FATHA_NEXT or nxt in "عح") and nxt_closes) or \
                (nxt in FATHA_NEXT and back_before)
            out[k] = "a" if heavy else "e"
        elif v == "i":
            if s.case and k == n - 1:
                out[k] = "i"
            elif on in KASRA_HEAVY or (on == "ء" and k == 0 and nxt in KASRA_HEAVY) or \
                    (nxt in LONG_HEAVY and k + 2 < n and segs[k + 1].vowel is None):
                out[k] = "ı"
            else:
                out[k] = "i"
        elif v == "u":
            if s.case and k == n - 1:
                out[k] = "u" if on in CASE_U else "ü"
            else:
                nv = segs[k + 1].vowel if k + 1 < n else None
                nxt_fatha_a = nv == "a" and k + 1 < n and (segs[k + 1].cons in HEAVY or
                                                          (k + 2 < n and segs[k + 2].cons in HEAVY))
                prev = next((out[j] for j in range(k - 1, -1, -1) if out[j]), "")
                back_prev = prev in ("â", "ā", "û", "ū")     # harmony after a long back vowel (Yûnus)
                out[k] = "u" if (on in HEAVY or nxt in HEAVY or nxt_fatha_a or back_prev) else "ü"
    return out


def _render_body(w: Word, keep_final: bool, scheme: str, pausal_shorten: bool = False) -> str:
    tr = scheme in ("isnad-tr", "dia")
    cons_map = TR_CONS if tr else EN_CONS
    segs = list(w.segs)
    n = len(segs)
    if tr:
        vowels = _tr_vowels(segs, keep_final)
        key = lexicon_key(w)
        if w.is_particle and key in PARTICLE_TR:
            pause, joined = PARTICLE_TR[key]
            return joined if pausal_shorten else pause
        stem = LEXICON_DIA.get(key) if scheme == "dia" and key in LEXICON_DIA else LEXICON_TR.get(key)
        if stem is not None:
            # fixed Turkish form from the lexicon; add the case vowel by rule
            tail = ""
            if keep_final and segs and segs[-1].case:
                cv = vowels[-1]
                if key in CASE_TR and segs[-1].vowel == "u":
                    cv = CASE_TR[key]
                tail = ("t" if segs[-1].cons == "ة" else "") + cv
            if not tail and stem.endswith("iyy"):
                stem = stem[:-3] + "î"
            if not tail and len(stem) >= 2 and stem[-1] == stem[-2]:
                stem = stem[:-1]          # doubled final letter in pause
            body = stem + tail
            if pausal_shorten and body[-1] in "âîûāīū":
                body = body[:-1] + {"â": "a", "î": "i", "û": "u", "ā": "a", "ī": "i", "ū": "u"}[body[-1]]
            return body
    else:
        vowels = []
        for k, s in enumerate(segs):
            v = s.vowel
            if v is None or (k == n - 1 and s.case):
                vowels.append("")
            else:
                vowels.append({"a": "a", "i": "i", "u": "u", "A": "ā", "I": "ī", "U": "ū"}[v])
    parts = []
    for k, s in enumerate(segs):
        c = cons_map.get(s.cons, "")
        if s.cons == "ء" and k == 0:
            c = ""
        if s.cons == "ة":
            # ta marbuta: pausal -> nothing (vowel before it stays); construct -> t (+ case vowel)
            construct = keep_final and k == n - 1
            after_long_a = k > 0 and segs[k - 1].vowel == "A"     # -āt (zekât, ḳużât)
            if construct:
                parts.append("t" + (vowels[k] if tr else ""))
            else:
                parts.append("t" if after_long_a else "")
            continue
        parts.append(c + vowels[k])
    # doubled final letter in pause is written once (Faḫḫ -> Faḫ)
    if tr and n >= 2 and segs[-2].cons == segs[-1].cons and segs[-2].vowel is None \
            and not w.final_iyy and not (keep_final and segs[-1].case) and segs[-1].cons != "ي":
        parts = parts[:-2] + [parts[-1]]
    # nisba -iyy in pause -> long i
    if w.final_iyy and not (keep_final and segs[-1].case):
        parts = parts[:-2] + ["î" if tr else "ī"]
        # remove the kasra written before the doubled y
        prev = parts[-2] if len(parts) >= 2 else ""
        if prev.endswith(("i", "ı")):
            parts[-2] = prev[:-1]
    body = "".join(parts)
    if pausal_shorten:
        body = body[:-1] + {"â": "a", "î": "i", "û": "u", "ā": "a", "ī": "i", "ū": "u"}.get(body[-1], body[-1]) \
            if tr else body
    return body


def _bare(w: Word) -> str:
    from .core import _strip
    return _strip(w.raw.lstrip("*")).replace("أ", "ا").replace("إ", "ا").replace("ٱ", "ا")


def _ends_vowel(s: str) -> bool:
    return bool(s) and s[-1] in "aeiıuüâîûāīūoö"


def _is_vocalized(text: str) -> bool:
    """True if most Arabic consonants carry a vowel mark (or are long-vowel letters)."""
    letters = sum(1 for ch in text if "\u0621" <= ch <= "\u064a" and ch not in "اوىيآ")
    marks = sum(1 for ch in text if "\u064b" <= ch <= "\u0652" or ch == "\u0670")
    return letters == 0 or marks >= 0.5 * letters


SCHEMES = ("isnad-tr", "isnad-en", "dia")

DIA_PLAIN = {"ḥ": "h", "ḫ": "h", "ṣ": "s", "ṭ": "t", "ẓ": "z", "ż": "z", "ẕ": "z", "s̱": "s", "ḳ": "k", "ġ": "g"}
DIA_PARTICLES = {"b.", "fî", "fi", "ve", "min", "mine", "an", "alâ", "ale", "ilâ", "li", "bi", "fe", "ke", "limâ", "men", "mâ"}


VOWELS = set("aeıiouüâîûāīūAEIİOUÜÂÎÛĀĪŪ")
WORD_EDGE = set(" -:;,.()")


def _dia_post(text: str) -> str:
    """Turn isnad-tr text into DİA plain spelling."""
    out = []
    n = len(text)
    for k, ch in enumerate(text):
        prev = out[-1] if out else ""
        nxt = text[k + 1] if k + 1 < n else ""
        if ch in "ʿʾ":
            if prev == "" or prev in WORD_EDGE:
                continue                                   # word start
            end = nxt == "" or nxt in WORD_EDGE or nxt == "’"
            if prev in VOWELS and nxt in VOWELS:
                continue                                   # between vowels
            if end:
                if ch == "ʿ":
                    out.append("‘")
                elif prev not in VOWELS:
                    out.append("’")                       # final hamza after a consonant
                continue
            out.append("‘" if ch == "ʿ" else "’")
            continue
        if ch in ("ġ", "Ġ"):
            g = "ğ" if (nxt and nxt not in VOWELS and nxt not in WORD_EDGE and nxt != "’" and prev) else "g"
            out.append(g if ch == "ġ" else g.upper())
            continue
        out.append(ch)
    text = "".join(out)
    for a, b in DIA_PLAIN.items():
        text = text.replace(a, b).replace(a.upper(), b.upper())
    return text.replace("S̱", "S")


def _headword_case(text: str) -> str:
    """Capitalize every main word, as in DİA article titles."""
    toks = text.split(" ")
    res = []
    for t in toks:
        m = re.match(r"^(e[a-zşçğ]{1,2}-|li-|bi-|ke-)(.*)$", t)
        if m:
            t = m.group(1) + _cap(m.group(2), True)
        elif t.lower().split("’")[0] in DIA_PARTICLES:
            pass
        else:
            t = _cap(t, True)
        t = re.sub(r"(’[a-zşçğ]{1,2}-)(\w)", lambda mm: mm.group(1) + _tr_upper(mm.group(2)), t)
        res.append(t)
    return " ".join(res)


def transliterate(text: str, scheme: str = "isnad-tr", headword: bool = False) -> str:
    """Transliterate vocalized Arabic.

    scheme: 'isnad-tr', 'isnad-en' or 'dia'.
    headword: capitalize every main word (DİA article titles, personal names). Turkish schemes only.
    """
    if scheme not in SCHEMES:
        raise ValueError(f"unknown scheme: {scheme}")
    tr = scheme in ("isnad-tr", "dia")
    if not _is_vocalized(text):
        raise ValueError("input is not vocalized: add harakat (short vowels, shadda, sukun) first")
    words = tokenize(text)
    out = ""
    first_content = True
    for k, w in enumerate(words):
        bare = _bare(w)
        # --- personal names: ibn, abū, ʿabd + article, Allāh ---
        has_case = bool(w.segs) and w.segs[-1].case
        if bare in ("بن", "ابن") and w.prefix is None and not w.article and not has_case:
            if k == 0 or w.punct_after:
                out += ("" if not out else " ") + ("İbn" if tr else "Ibn")
            else:
                out += " b."
            first_content = False
            continue
        if bare == "الله" and k > 0 and out and not words[k - 1].punct_after:
            last = out.split(" ")[-1]
            if last[-1:] in "iı":
                out = out[:-1] + ("illâh" if tr else "illāh")
            else:
                out = out.rstrip("uüa") + ("ullah" if tr else "ullāh")
            out += w.punct_after
            continue
        if bare in ("ابو", "ابي", "ابا") and w.prefix is None:
            nxt = words[k + 1] if k + 1 < len(words) else None
            ebu = ("Ebû" if tr else "Abū") if not out else ("Ebû" if tr else "Abū")
            if nxt is not None and nxt.article and tr:
                ebu = "Ebü"
            out += ("" if not out else " ") + ebu + w.punct_after
            first_content = False
            continue
        if w.article and k > 0 and _bare(words[k - 1]) == "عبد" and tr and not words[k - 1].punct_after:
            body = _render_body(w, _keep_final(words, k), scheme)
            c0 = TR_CONS.get(w.segs[0].cons, "") if w.sun else "l"
            body = body.lstrip("ʿʾ").lower()
            out = re.sub(r"[uü]?$", "", out) + ("u" if c0 == "r" else "ü") + c0 + body + w.punct_after
            continue
        keep = _keep_final(words, k)
        nxt = words[k + 1] if k + 1 < len(words) else None
        joins_next_article = bool(nxt and nxt.article and nxt.prefix is None and not w.punct_after)
        body = _render_body(w, keep, scheme, pausal_shorten=joins_next_article and tr)
        if w.cap or first_content:
            body = _cap(body, tr)
        first_content = w.punct_after.endswith(":")
        prefix = ""
        if w.prefix:
            prefix = (TR_PREFIX if tr else EN_PREFIX)[w.prefix]
        # article
        if w.article:
            c0 = (TR_CONS if tr else EN_CONS).get(w.segs[0].cons, "") if w.segs else ""
            if tr:
                art = c0 if w.sun else "l"
                if prefix:
                    piece = f"{prefix}{APOS}{art}-{body}"
                elif out and _ends_vowel(out) and not out.endswith((" ", ":")):
                    piece = f"{APOS}{art}-{body}"
                else:
                    piece = f"e{art}-{body}"
            else:
                if prefix:
                    piece = f"{prefix}-l-{body}"
                elif out.endswith("ī") or out.endswith("ā") or out.endswith("ū"):
                    piece = f"l-{body}"
                else:
                    piece = f"al-{body}"
        else:
            if prefix == "ve" or prefix == "fe":
                piece = f"{prefix} {body}"
            elif prefix:
                piece = f"{prefix}-{body}"
            else:
                piece = body
        if out and not (tr and w.article and not prefix and _ends_vowel(out) and piece.startswith(APOS)):
            out += " "
        out += piece + w.punct_after
    if scheme == "dia":
        out = _dia_post(out)
    if headword and tr:
        out = _headword_case(out)
    return out
