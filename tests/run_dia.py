from isnad_translit import transliterate as t
from cases_dia_scheme import DIA_TUNING, DIA_BLIND
def run(name, rows):
    ok = 0
    for ar, exp in rows:
        got = t(ar, "dia", headword=True); ok += got == exp
        if got != exp: print(f"  XX {got}   | want: {exp}")
    print(f"{name}: {ok}/{len(rows)}")
import sys
run("DİA tuning", DIA_TUNING)
if "--blind" in sys.argv: run("DİA blind", DIA_BLIND)
from cases_dia_scheme import NAMES_TUNING, NAMES_BLIND
run("Names tuning", NAMES_TUNING)
if "--blind" in sys.argv: run("Names blind", NAMES_BLIND)
