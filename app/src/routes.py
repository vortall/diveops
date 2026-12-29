from decimal import Decimal

from flask import Blueprint, current_app, jsonify, request
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError

from .models import Category, Product, db
from .validation import MAX_INTEGER, validate_product

bp = Blueprint("api", __name__)


@bp.get("/health")
def health():
    try:
        db.session.execute(text("SELECT 1"))
    except SQLAlchemyError as error:
        db.session.rollback()
        # Only the error type: the full message may contain connection details.
        current_app.logger.error("Database check failed: %s", type(error).__name__)
        return jsonify(status="error", db="error"), 503
    return jsonify(status="ok", db="ok")


@bp.get("/api/products")
def list_products():
    query = select(Product).order_by(Product.id)
    category = request.args.get("category")
    if category is not None:
        try:
            category_id = int(category)
        except ValueError:
            return jsonify(errors=["category must be an integer"]), 400
        if not 0 < category_id <= MAX_INTEGER:
            return jsonify([])
        query = query.where(Product.category_id == category_id)
    return jsonify([product.to_dict() for product in db.session.scalars(query)])


@bp.get("/api/products/<int:product_id>")
def get_product(product_id: int):
    product = None
    if product_id <= MAX_INTEGER:
        product = db.session.get(Product, product_id)
    if product is None:
        return jsonify(error="product not found"), 404
    return jsonify(product.to_dict())


@bp.post("/api/products")
def create_product():
    data = request.get_json(silent=True)
    errors = validate_product(data)
    if errors:
        return jsonify(errors=errors), 400

    category_id = data.get("category_id")
    if category_id is not None and db.session.get(Category, category_id) is None:
        return jsonify(errors=["category_id does not exist"]), 400

    product = Product(
        name=data["name"].strip(),
        price=Decimal(str(data["price"])).quantize(Decimal("0.01")),
        category_id=category_id,
        size=data.get("size"),
        available=data.get("available", True),
    )
    db.session.add(product)
    db.session.commit()
    current_app.logger.info("Product created: id=%s", product.id)
    return jsonify(product.to_dict()), 201


@bp.get("/api/categories")
def list_categories():
    query = select(Category).order_by(Category.id)
    return jsonify([category.to_dict() for category in db.session.scalars(query)])
