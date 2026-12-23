import pytest
from src.quarters import quarter_range

def test_one_year_gives_four_quarters():
    result = quarter_range("2018q1", "2018q4")
    assert result == ["2018q1", "2018q2", "2018q3", "2018q4"]


def test_start_after_end_raises():
    with pytest.raises(ValueError):
        quarter_range("2020q1", "2018q1")


def test_range_crosses_year_boundary():
    result = quarter_range("2018q3", "2019q2")
    assert result == ["2018q3", "2018q4", "2019q1", "2019q2"]


def test_full_project_range_has_28_quarters():
    result = quarter_range("2018q1", "2024q4")
    assert len(result) == 28


def test_same_start_and_end_returns_one_quarter():
    result = quarter_range("2020q2", "2020q2")
    assert result == ["2020q2"]


def test_uppercase_q_is_accepted():
    result = quarter_range("2018Q1", "2018Q2")
    assert result == ["2018q1", "2018q2"]


@pytest.mark.parametrize("bad_label", ["2018q5", "18q1", "2018-1"])
def test_invalid_quarter_label_raises(bad_label):
    with pytest.raises(ValueError):
        quarter_range(bad_label, "2024q4")