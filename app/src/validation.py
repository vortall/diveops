def validate_product(data):
    if not isinstance(data, dict):
        return ["request body must be a JSON object"]

    errors = []

    name = data.get("name")
    if not isinstance(name, str) or not name.strip():
        errors.append("name is required")
    elif len(name) > 120:
        errors.append("name must be not longer than 120 characters")


    price = data.get("price")
    if isinstance(price, bool) or not isinstance(price, (int, float)):
        errors.append("price must be a number")
    elif price < 0:
        errors.append("price must not be negative")

    return errors