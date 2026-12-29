"""Validation of incoming data. Pure functions, no database access."""

from decimal import Decimal

MAX_INTEGER = 2**31 - 1  # upper bound of INTEGER in PostgreSQL
MAX_PRICE = Decimal("999999.99")  # upper bound of NUMERIC(8,2)
MAX_NAME_LENGTH = 120
MAX_SIZE_LENGTH = 20


def _is_integer(value) -> bool:
    # In Python bool is a subclass of int, but `true` is not a valid number here.
    return isinstance(value, int) and not isinstance(value, bool)


def _validate_price(price) -> list[str]:
    if not (_is_integer(price) or isinstance(price, float)):
        return ["price is required and must be a number"]
    value = Decimal(str(price))
    if not value.is_finite():
        return ["price must be a finite number"]
    if value < 0:
        return ["price must not be negative"]
    if value > MAX_PRICE:
        return [f"price must not exceed {MAX_PRICE}"]
    return []


def validate_product(data) -> list[str]:
    """Return a list of errors. An empty list means the data is valid."""
    if not isinstance(data, dict):
        return ["request body must be a JSON object"]

    errors = []

    name = data.get("name")
    if not isinstance(name, str) or not name.strip():
        errors.append("name is required and must be a non-empty string")
    elif len(name.strip()) > MAX_NAME_LENGTH:
        errors.append(f"name must not exceed {MAX_NAME_LENGTH} characters")
    elif "\x00" in name:
        errors.append("name contains a forbidden character")

    errors.extend(_validate_price(data.get("price")))

    category_id = data.get("category_id")
    if category_id is not None and not (
        _is_integer(category_id) and 0 < category_id <= MAX_INTEGER
    ):
        errors.append("category_id must be a positive integer")

    size = data.get("size")
    if size is not None and (
        not isinstance(size, str) or len(size) > MAX_SIZE_LENGTH or "\x00" in size
    ):
        errors.append(f"size must be a string of at most {MAX_SIZE_LENGTH} characters")

    if not isinstance(data.get("available", True), bool):
        errors.append("available must be true or false")

    return errors
