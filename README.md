# isnad-translit

Arabic to Latin transliteration in the [ISNAD citation style](https://www.isnadsistemi.org), the citation style of Turkish Islamic studies (ilahiyat).

```text
تَلْخِيصُ الْأَدِلَّةِ لِ+قَوَاعِدِ التَّوْحِيدِ
isnad-tr → Telḫîṣü’l-edille li-ḳavâʿidi’t-tevḥîd
isnad-en → Talkhīṣ al-adilla li-qawāʿid al-tawḥīd
```

- **isnad-tr**: Turkish text. Dotted transcription as in TDV İslâm Ansiklopedisi (DİA) bibliographies: article assimilation, izafet vowels (Şerḥu’l-, Lisânü’l-), â/ā, ı/i, u/ü rules.
- **isnad-en**: English text, following Brill's Encyclopaedia of Islam (EI3).
- **dia**: TDV İslâm Ansiklopedisi plain spelling, without dots (el-Burhân fî Ulûmi’l-Kur’ân, Abdullah b. Ahmed b. Hanbel). ISNAD uses this spelling for author names in Turkish text.

## Try it online

**https://vahapbg.github.io/isnad-translit/** runs the package in your browser (Pyodide). No install, nothing is sent to a server.

## Install

```bash
pip install isnad-translit
```

## Use

```bash
isnad-translit "شَرْحُ *الْمَقَاصِدِ"                    # Şerḥu’l-Maḳāṣıd
isnad-translit --scheme isnad-en "شَرْحُ *الْمَقَاصِدِ"  # Sharḥ al-Maqāṣid
isnad-translit --scheme dia --headword "عَبْد اللَّه بْن أَحْمَد بْن حَنْبَل"   # Abdullah b. Ahmed b. Hanbel
isnad-translit < titles.txt                              # one title per line
```

```python
from isnad_translit import transliterate
transliterate("الْبَحْرُ الزَّخَّار")            # 'el-Baḥrü’z-zeḫḫâr'
```

## Input

The input must be **vocalized** (with harakat). Arabic without vowels cannot be transliterated by rules alone.

- Write a case vowel only where the Turkish style shows it: on a construct noun before its genitive (`لِسَانُ الْعَرَب` → Lisânü’l-ʿArab), and before an article that joins the word. Leave the last word and words before a particle (فِي، مِن، عَلَى) without a case vowel.
- `*word` capitalizes a word (proper noun, a title inside a title).
- `وَ+word`, `لِ+word` splits a prefix. With the article (وال، لل، بال) no marker is needed.
- `: ; , . ( )` end a phrase and are copied.
- Names: `بْن` without a case vowel gives "b." (Mâlik b. Enes); `ابْنِ` with a case vowel stays a word (İbni’l-Arabî). `عَبْد` + article joins (Abdülmelik, Abdurrahman); `عَبْد اللَّه` gives Abdullah, `عَبْدِ اللَّه` gives Abdillâh. `--headword` capitalizes every main word.

The included Claude skill (`SKILL.md`) adds the vowels for unvocalized text and reviews the result.

## Accuracy

Turkish vowel quality (e/a, u/ü, i/ı) is partly set by usage, not by rules. Words that follow usage are in `src/isnad_translit/lexicon.py`, each with its source.

Each set was first run with the rules as they were at that time ("blind"). Then the rules or the lexicon were fixed and all sets were run again.

| Test set | Source | Blind result | Now |
|---|---|---|---|
| ISNAD guide examples | isnadsistemi.org, Sakarya Univ. ISNAD guide | (rules written from these) | 16/16 |
| DİA "İbnü'l-Murtazâ" titles | islamansiklopedisi.org.tr | 30/37 | 37/37 |
| DİA "Zeydiyye" titles | islamansiklopedisi.org.tr | 21/27 | 26/27 * |
| DİA "Şevkânî", "Hâdî-İlelhak" titles; Arabic checked in al-Maktaba al-Shamila | islamansiklopedisi.org.tr, shamela.ws | 31/44 | 44/44 |
| DİA articles on works in Qurʾānic sciences, hadith, fiqh and kalām | islamansiklopedisi.org.tr | 28/33 | 33/33 |

\* DİA writes one word two ways (Aḫbâru / Aḫbârü); the tool follows the general rule.

DİA plain spelling (`dia`, with `--headword`), expected forms from DİA article titles in a Zotero library:

| Test set | Blind result | Now |
|---|---|---|
| DİA titles (tuning) | (rules written from these) | 35/35 |
| DİA titles (blind) | 32/33 | 33/33 |
| DİA personal names (tuning) | (rules written from these) | 14/14 |
| DİA personal names (blind) | 16/17 | 17/17 |

Expect about 1 error in 5–7 titles on new material, mostly e/a or u/ü. Review the output before you use it in a thesis.

## Contributing

New lexicon words and test cases are welcome. Each entry needs a source (a DİA article or the ISNAD guide).

```bash
pip install -e . pytest
pytest tests
```

## Planned

- Persian and Ottoman Turkish rules.

## License

MIT. Transliteration rules follow the ISNAD Citation Style (2nd Edition) and TDV İslâm Ansiklopedisi usage; this project is not affiliated with either.
