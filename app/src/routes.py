from flask import Blueprint, jsonify, request
from .validation import validate_product
from .models import Product, db
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError


bp = Blueprint("api", __name__)


@bp.get("/api/products")
def list_products():
    products = db.session.scalars(db.select(Product).order_by(Product.id))
    return jsonify([product.to_dict() for product in products])

@bp.get("/api/products/<int:product_id>")
def get_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify(error="product not found"), 404
    return jsonify(product.to_dict())

@bp.post("/api/products")
def create_product():
    data = request.get_json(silent=True)
    errors = validate_product(data)
    if errors:
        return jsonify(errors = errors), 400
    
    product = Product(name=data["name"], price=data["price"], size=data.get("size"))
    db.session.add(product)
    db.session.commit()
    return jsonify(product.to_dict()), 201

@bp.get("/health")
def health():
    try:
        db.session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify(status="error", db="error"), 503
    return jsonify(status="ok", db="ok")