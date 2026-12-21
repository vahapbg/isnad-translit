# (vocalized Arabic input, expected ISNAD Turkish, expected ISNAD English or None)
# Expected outputs are copied from the ISNAD 2nd Edition guide (isnadsistemi.org) and the
# ISNAD footnote-style examples published by Sakarya University (sbe.sakarya.edu.tr).
# Arabic inputs were vocalized for this test set.
CASES = [
    ("تَلْخِيصُ الْأَدِلَّةِ لِ+قَوَاعِدِ التَّوْحِيدِ", "Telḫîṣü’l-edille li-ḳavâʿidi’t-tevḥîd",
     "Talkhīṣ al-adilla li-qawāʿid al-tawḥīd"),
    ("شَرْحُ *الْمَقَاصِدِ", "Şerḥu’l-Maḳāṣıd", "Sharḥ al-Maqāṣid"),
    ("الْقَنْد فِي ذِكْرِ عُلَمَاءِ *سَمَرْقَنْد", "el-Ḳand fî ẕikri ʿulemâʾi Semerḳand",
     "al-Qand fī dhikr ʿulamāʾ Samarqand"),
    ("الْقُرْآنُ *الْكَرِيم", "el-Ḳurʾânü’l-Kerîm", "al-Qurʾān al-Karīm"),
    ("الْجَامِعُ الصَّحِيح", "el-Câmiʿu’ṣ-ṣaḥîḥ", None),
    ("الْفَتَاوَى *الْبَزَّازِيَّة", "el-Fetâva’l-Bezzâziyye", None),
    ("الْمُوَطَّأ", "el-Muvaṭṭaʾ", None),
    ("مِفْتَاحُ السَّعَادَةِ وَ+مِصْبَاحُ السِّيَادَةِ فِي مَوْضُوعَاتِ الْعُلُومِ",
     "Miftâḥu’s-saʿâde ve miṣbâḥu’s-siyâde fî mevżûʿâti’l-ʿulûm", None),
    ("شَرْحُ *الْعَقَائِدِ *النَّسَفِيَّة", "Şerḥu’l-ʿAḳāʾidi’n-Nesefiyye", None),
    ("الْمُعْجَمُ الْمُفَهْرَس لِ+أَلْفَاظِ *الْقُرْآنِ *الْكَرِيم",
     "el-Muʿcemü’l-müfehres li-elfâẓi’l-Ḳurʾâni’l-Kerîm", None),
    ("كَشَّافُ اصْطِلَاحَاتِ الْفُنُونِ وَالْعُلُوم", "Keşşâfü ıṣṭılâḥâti’l-fünûn ve’l-ʿulûm", None),
    ("لِسَانُ *الْعَرَب", "Lisânü’l-ʿArab", None),
    ("التَّمْهِيد فِي بَيَانِ التَّوْحِيد", "et-Temhîd fî beyâni’t-tevḥîd", None),
    ("التَّسْدِيد فِي شَرْحِ *التَّمْهِيد لِ+قَوَاعِدِ التَّوْحِيد",
     "et-Tesdîd fî şerḥi’t-Temhîd li-ḳavâʿidi’t-tevḥîd", None),
    ("الْأَعْلَام: قَامُوسُ تَرَاجِم", "el-Aʿlâm: Ḳāmûsü terâcim", None),
    ("الْمُسْنَد", "el-Müsned", None),
]
