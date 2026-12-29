from flask import Blueprint, jsonify, request
from .validation import validate_product

bp = Blueprint("api", __name__)

products = [
    {"id": 1, "name": "Pianka mokra 7 mm", "price": 40},
    {"id": 2, "name": "Automat Apeks XTX50", "price": 45},
]

@bp.get("/api/products")
def list_products():
    return jsonify(products)

@bp.get("/api/products/<int:product_id>")
def get_product(product_id):
    for product in products:
        if product ["id"] == product_id:
            return jsonify(product)
    return jsonify(error="product not found"), 404

@bp.post("/api/products")
def create_product():
    data = request.get_json(silent=True)
    errors = validate_product(data)
    if errors:
        return jsonify(errors = errors), 400
    
    product = {
        "id": len(products) + 1,
        "name": data["name"],
        "price": data["price"],
    }
    products.append(product)
    return jsonify(product), 201