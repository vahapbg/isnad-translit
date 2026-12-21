---
name: isnad-translit
description: Transliterates Arabic names, book titles and terms into Latin script in the ISNAD citation style (Turkish dotted transcription as in TDV DİA bibliographies, English EI3 style, or plain DİA spelling for author names). Use when a user writes an Islamic studies thesis, footnote or bibliography and needs Arabic titles such as تلخيص الأدلة written as Telḫîṣü’l-edille, or asks for ISNAD transkripsiyon.
---

# ISNAD Transliteration

Goal: correct ISNAD transliteration of Arabic titles, names and terms.

Talk to the user in their own language.

Install: `pip install isnad-translit` (or `pip install -e .` from this folder).

## Steps

1. **Get the text.** Ask which output the user needs:
   - `isnad-tr`: Turkish text (Telḫîṣü’l-edille li-ḳavâʿidi’t-tevḥîd)
   - `isnad-en`: English text (Talkhīṣ al-adilla li-qawāʿid al-tawḥīd)
   - `dia`: plain DİA spelling, for author names in ISNAD Turkish text and DİA-style headings (Abdullah b. Ahmed b. Hanbel). Use `--headword` for names and headings.
2. **Vocalize.** The tool needs harakat. If the Arabic has none, add them yourself:
   - Add all short vowels, shadda and sukun.
   - Add a case vowel (iʿrāb) only where the Turkish style shows it: on a construct noun (muḍāf) before its genitive, and on a word before an article that joins it (الْجَامِعُ الصَّحِيح → el-Câmiʿu’ṣ-ṣaḥîḥ). Do not add a case vowel to the last word or before a particle (فِي، مِن، عَلَى، إِلَى).
   - Mark proper nouns and titles inside a title with `*`: `شَرْحُ *الْمَقَاصِدِ`.
   - Split a prefix that is not written with the article with `+`: `لِ+قَوَاعِدِ`, `وَ+مِصْبَاحُ`. With the article (وال، لل، بال) no marker is needed.
   - Names: write `بْن` without a case vowel for "b."; write `ابْنِ` with its case vowel when it is part of a name such as İbnü'l-Arabî. Write `عَبْد اللَّه` for Abdullah and `عَبْدِ اللَّه` after Ebû (Ebû Abdillâh).
   - Show the user your vocalized text. If a reading is uncertain (two possible vowels), say so and ask.
3. **Run.**
   ```bash
   python -m isnad_translit --scheme isnad-tr "تَلْخِيصُ الْأَدِلَّةِ لِ+قَوَاعِدِ التَّوْحِيدِ"
   ```
   For many lines, put one title per line in a file and pipe it: `python -m isnad_translit < titles.txt`.
4. **Check the output.** The rules are right for most words, but Turkish usage fixes the vowel of some words (e/a, u/ü, i/ı). If you know the established DİA form of a word, and the tool's form differs:
   - Check the form in the TDV İslâm Ansiklopedisi (islamansiklopedisi.org.tr) if you can. Use a real page, not memory.
   - Give the DİA form to the user and say which word you changed and why.
   - Suggest adding the word to `src/isnad_translit/lexicon.py` with its source.
5. **Deliver.** Give each title in the requested scheme. Titles are italic in a thesis. Only the first word and proper nouns are capitalized.

## Rules used (Turkish, isnad-tr)

- Consonants follow the ISNAD table (ث s̱, ح ḥ, خ ḫ, ذ ẕ, ص ṣ, ض ż, ط ṭ, ظ ẓ, ع ʿ, غ ġ, ق ḳ, ء ʾ). Initial hamza is not written.
- Long vowels: â î û; after ق and غ: ā ī ū.
- Short vowels: fatha e, kasra i, damma ü; next to ص ط ظ ق غ خ ع ح they become a, ı, u.
- Case vowel: genitive i; nominative ü, but u after ح ع خ غ ق.
- Article: el-, assimilated before sun letters (et-, eş-, eṣ-…), joined after a vowel with ’ (Şerḥu’l-, fi’l-, ve’l-, li’t-).
- Ta marbuta: -e/-a in pause, -t- in construct (Risâletü’l-).
- Nisba -iyy: -î in pause, -iyye with ta marbuta.

## Limits

- The tool does not vocalize. Vocalization is your job and the user's.
- Turkish vowel quality is partly usage. On new DİA titles the rules alone were right in 70–85% of titles (see README). Always review the output.
- The English scheme is tested on the four English examples in the ISNAD guide only. Article joins (wa-l-, li-l-, fī l-) follow EI3 usage.
- Persian and Ottoman Turkish rules (izafet -i, Persian vowels) are not covered.
