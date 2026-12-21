import sys
from isnad_translit import transliterate as t
from cases import CASES
from cases_dia import CASES_DIA
def run(name, rows):
    ok = 0
    for ar, exp in rows:
        got = t(ar, "isnad-tr"); ok += got == exp
        if got != exp: print(f"  XX {got}   | want: {exp}")
    print(f"{name}: {ok}/{len(rows)}")
run("ISNAD guide (tuning set)", [(a, b) for a, b, c in CASES])
run("DİA İbnü'l-Murtazâ (held-out)", CASES_DIA)
from cases_blind import CASES_BLIND
run("DİA Zeydiyye (blind)", CASES_BLIND)
from cases_blind2 import CASES_BLIND2
run("DİA Şevkânî + Hâdî-İlelhak (blind 2)", CASES_BLIND2)
from cases_blind3 import CASES_BLIND3
run("DİA Kur'an ilimleri, hadis, fıkıh, kelâm (blind 3)", CASES_BLIND3)
