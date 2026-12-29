import pytest

from src import create_app


def test_health_returns_200(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok", "db": "ok"}


def test_health_returns_503_when_database_is_down():
    app = create_app({"SQLALCHEMY_DATABASE_URI": "sqlite:////missing-dir/diveops.db"})
    response = app.test_client().get("/health")
    assert response.status_code == 503
    assert response.get_json()["db"] == "error"


@pytest.mark.parametrize("product_id", [9999, 2**31])
def test_unknown_product_returns_404(client, product_id):
    assert client.get(f"/api/products/{product_id}").status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {"price": -5},
        {"price": 10},
        {"name": "Pianka", "price": -5},
        {"name": "Pianka", "price": "abc"},
        {"name": "Pianka", "price": 10, "category_id": 999},
        [],
    ],
)
def test_create_product_rejects_invalid_data(client, payload):
    response = client.post("/api/products", json=payload)
    assert response.status_code == 400
    assert response.get_json()["errors"]
    assert client.get("/api/products").get_json() == []


def test_create_product_rejects_malformed_json(client):
    response = client.post(
        "/api/products", data="{not json", content_type="application/json"
    )
    assert response.status_code == 400


def test_created_product_is_on_the_list(client):
    response = client.post("/api/products", json={"name": "Pianka 7 mm", "price": 40})
    assert response.status_code == 201
    created = response.get_json()
    assert created["price"] == 40.0
    assert created["category_id"] is None
    assert created["available"] is True
    assert created["created_at"].endswith("Z")

    assert client.get("/api/products").get_json() == [created]
    assert client.get(f"/api/products/{created['id']}").get_json() == created


def test_filter_by_category(client):
    client.post("/api/products", json={"name": "Pianka", "price": 40, "category_id": 1})
    client.post("/api/products", json={"name": "Kamizelka", "price": 0})

    products = client.get("/api/products?category=1").get_json()
    assert [product["name"] for product in products] == ["Pianka"]
    assert client.get("/api/products?category=abc").status_code == 400


def test_list_categories(client):
    categories = client.get("/api/categories").get_json()
    assert [category["name"] for category in categories] == ["Pianki"]
