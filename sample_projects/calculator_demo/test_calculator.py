"""Tests for the deliberately seeded calculator bugs."""

import pytest

from calculator import add, average, divide, multiply, percentage, subtract


def test_add():
    assert add(2, 3) == 5


def test_subtract():
    assert subtract(7, 2) == 5


def test_multiply():
    assert multiply(4, 3) == 12


def test_divide():
    assert divide(10, 2) == 5


def test_divide_by_zero():
    with pytest.raises(ValueError, match="cannot divide by zero"):
        divide(10, 0)


def test_average():
    assert average([10, 20, 30]) == 20


def test_empty_average():
    with pytest.raises(ValueError, match="at least one value"):
        average([])


def test_percentage():
    assert percentage(25, 100) == 25
