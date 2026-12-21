import pytest

from cases import CASES
from cases_blind import CASES_BLIND
from cases_blind2 import CASES_BLIND2
from cases_blind3 import CASES_BLIND3
from cases_dia import CASES_DIA
from isnad_translit import transliterate


@pytest.mark.parametrize("ar,tr,en", CASES)
def test_isnad_guide_tr(ar, tr, en):
    assert transliterate(ar, "isnad-tr") == tr


@pytest.mark.parametrize("ar,tr,en", [c for c in CASES if c[2]])
def test_isnad_guide_en(ar, tr, en):
    assert transliterate(ar, "isnad-en") == en


# DİA writes the same word two ways: "Aḫbâru Faḫ" (Zeydiyye) and "el-Aḫbârü’ṭ-ṭıvâl" (Hâdî-İlelhak).
# The tool follows the general rule (ü); the other spelling is kept as a known difference.
KNOWN_DIFFERENCES = {"Aḫbâru Faḫ"}


@pytest.mark.parametrize("ar,tr", CASES_DIA + CASES_BLIND + CASES_BLIND2 + CASES_BLIND3)
def test_dia_titles_tr(ar, tr):
    if tr in KNOWN_DIFFERENCES:
        pytest.xfail("source spells this word two ways")
    assert transliterate(ar, "isnad-tr") == tr


def test_unvocalized_input_is_refused():
    with pytest.raises(ValueError):
        transliterate("تلخيص الأدلة لقواعد التوحيد")


from cases_dia_scheme import DIA_BLIND, DIA_TUNING, NAMES_BLIND, NAMES_TUNING


@pytest.mark.parametrize("ar,dia", DIA_TUNING + DIA_BLIND + NAMES_TUNING + NAMES_BLIND)
def test_dia_scheme(ar, dia):
    assert transliterate(ar, "dia", headword=True) == dia
