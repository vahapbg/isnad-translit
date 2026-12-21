import pytest

from cases import CASES
from cases_blind import CASES_BLIND
from cases_dia import CASES_DIA
from isnad_translit import transliterate


@pytest.mark.parametrize("ar,tr,en", CASES)
def test_isnad_guide_tr(ar, tr, en):
    assert transliterate(ar, "isnad-tr") == tr


@pytest.mark.parametrize("ar,tr,en", [c for c in CASES if c[2]])
def test_isnad_guide_en(ar, tr, en):
    assert transliterate(ar, "isnad-en") == en


@pytest.mark.parametrize("ar,tr", CASES_DIA + CASES_BLIND)
def test_dia_titles_tr(ar, tr):
    assert transliterate(ar, "isnad-tr") == tr


def test_unvocalized_input_is_refused():
    with pytest.raises(ValueError):
        transliterate("تلخيص الأدلة لقواعد التوحيد")
