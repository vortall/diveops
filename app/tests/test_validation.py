import pytest

from src.config import normalize_database_url
from src.validation import validate_product


@pytest.mark.parametrize("price", [0, 40, 35.5])
def test_accepts_valid_price(price):
    assert validate_product({"name": "Pianka mokra 7 mm", "price": price}) == []


@pytest.mark.parametrize(
    "price", [-5, -0.001, "abc", None, True, float("nan"), float("inf"), 1_000_000]
)
def test_rejects_invalid_price(price):
    assert len(validate_product({"name": "Pianka", "price": price})) == 1


@pytest.mark.parametrize("name", [None, "", "   ", 7, "x" * 121])
def test_rejects_invalid_name(name):
    assert len(validate_product({"name": name, "price": 10})) == 1


def test_database_url_uses_psycopg2():
    url = normalize_database_url("postgresql://user:pass@db:5432/diveops")
    assert url == "postgresql+psycopg2://user:pass@db:5432/diveops"
