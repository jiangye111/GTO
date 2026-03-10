import pytest

from gto_assistant import normalize_hand, recommend


def test_normalize_hand_pairs_and_ordering():
    assert normalize_hand("99") == "99"
    assert normalize_hand("ka") == "AKO"
    assert normalize_hand("5As") == "A5S"


def test_known_spot_and_hand_recommendation():
    result = recommend("BTN open", "A5s")
    assert result.raise_pct >= 90
    assert result.fold_pct <= 10


def test_unknown_hand_defaults_fold():
    result = recommend("CO open", "72o")
    assert result.fold_pct == 100


def test_invalid_hand_raises():
    with pytest.raises(ValueError):
        normalize_hand("A1s")
