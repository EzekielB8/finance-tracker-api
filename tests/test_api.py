from datetime import datetime

import pytest

from app import create_app, db
from app.models import Transaction

LUNCH = {"amount": 12.5, "category": "Food", "type": "expense"}


@pytest.fixture
def client():
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})
    with app.app_context():
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def add_dated(amount, type_, date):
    db.session.add(Transaction(amount=amount, category="Test", type=type_, date=date))
    db.session.commit()


def test_create_list_and_fetch(client):
    created = client.post("/transactions", json=LUNCH)
    assert created.status_code == 201
    transaction = created.json["transaction"]
    assert transaction["amount"] == 12.5
    assert client.get("/transactions").json["count"] == 1
    assert client.get(f"/transactions/{transaction['id']}").json == transaction


def test_type_and_category_are_cleaned(client):
    r = client.post("/transactions", json={"amount": "5", "category": " Food ", "type": "EXPENSE"})
    assert r.status_code == 201
    assert (r.json["transaction"]["category"], r.json["transaction"]["type"]) == ("Food", "expense")


@pytest.mark.parametrize("change, message", [
    ({"amount": "fifty"}, "Amount must be a valid number"),
    ({"amount": None}, "Amount must be a valid number"),
    ({"amount": "nan"}, "Amount must be a valid number"),
    ({"amount": -50}, "Amount must be greater than 0"),
    ({"amount": 0}, "Amount must be greater than 0"),
    ({"category": "   "}, "Category cannot be empty"),
    ({"category": None}, "Category cannot be empty"),
    ({"category": "x" * 51}, "Category must be 50 characters or less"),
    ({"type": "invalid"}, "Type must be either 'income' or 'expense'"),
    ({"type": 7}, "Type must be either 'income' or 'expense'"),
])
def test_bad_values_are_rejected(client, change, message):
    r = client.post("/transactions", json={**LUNCH, **change})
    assert r.status_code == 400
    assert message in r.json["details"]
    assert client.get("/transactions").json["count"] == 0


def test_missing_fields_and_bad_bodies(client):
    r = client.post("/transactions", json={"amount": 50})
    assert r.status_code == 400
    assert len(r.json["details"]) == 2
    assert client.post("/transactions", data="not json").status_code == 400
    assert client.post("/transactions", json=[1, 2]).status_code == 400


def test_category_can_be_exactly_50_characters(client):
    assert client.post("/transactions", json={**LUNCH, "category": "x" * 50}).status_code == 201


def test_update(client):
    id_ = client.post("/transactions", json=LUNCH).json["transaction"]["id"]
    r = client.put(f"/transactions/{id_}", json={**LUNCH, "amount": 20})
    assert r.status_code == 200
    assert client.get(f"/transactions/{id_}").json["amount"] == 20
    assert client.put(f"/transactions/{id_}", json={**LUNCH, "amount": -1}).status_code == 400
    assert client.get(f"/transactions/{id_}").json["amount"] == 20


def test_delete(client):
    id_ = client.post("/transactions", json=LUNCH).json["transaction"]["id"]
    assert client.delete(f"/transactions/{id_}").status_code == 200
    assert client.get(f"/transactions/{id_}").status_code == 404


def test_unknown_transaction_is_404(client):
    assert client.get("/transactions/999").status_code == 404
    assert client.put("/transactions/999", json=LUNCH).status_code == 404
    assert client.delete("/transactions/999").status_code == 404


def test_monthly_summary(client):
    add_dated(1000, "income", datetime(2026, 1, 5))
    add_dated(50, "expense", datetime(2026, 1, 9))
    add_dated(70, "expense", datetime(2026, 2, 1))
    summary = client.get("/summary/1").json
    assert (summary["total_income"], summary["total_expenses"], summary["net"]) == (1000, 50, 950)


def test_summary_can_be_limited_to_one_year(client):
    add_dated(50, "expense", datetime(2025, 1, 9))
    add_dated(80, "expense", datetime(2026, 1, 9))
    assert client.get("/summary/1?year=2026").json["total_expenses"] == 80
    assert client.get("/summary/1").json["total_expenses"] == 130


@pytest.mark.parametrize("path", ["/summary/0", "/summary/13", "/summary/1?year=abc"])
def test_invalid_summary_dates(client, path):
    assert client.get(path).status_code == 400


def test_dashboard_loads(client):
    assert client.get("/").status_code == 200
