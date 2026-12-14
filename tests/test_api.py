import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base
from main import app, get_db

TEST_DATABASE_URL = "sqlite://"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


def sample_expense(title="Zakupy", amount=50.0, category="Jedzenie"):
    return {"title": title, "amount": amount, "category": category}


def test_create_and_get_expense():
    response = client.post("/expenses", json=sample_expense())
    assert response.status_code == 201
    assert response.json()["title"] == "Zakupy"

    response = client.get("/expenses")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_update_expense():
    created = client.post("/expenses", json=sample_expense()).json()
    response = client.put(
        f"/expenses/{created['id']}",
        json=sample_expense("Nowy tytuł", 100, "Rachunki"),
    )
    assert response.status_code == 200
    assert response.json()["amount"] == 100


def test_delete_expense():
    created = client.post("/expenses", json=sample_expense()).json()
    response = client.delete(f"/expenses/{created['id']}")
    assert response.status_code == 204
    assert client.get("/expenses").json() == []


def test_summary():
    client.post("/expenses", json=sample_expense(amount=100))
    client.post("/expenses", json=sample_expense(title="Bilet", amount=50, category="Transport"))

    response = client.get("/expenses/summary")
    assert response.status_code == 200
    assert response.json()["total_expenses"] == 2
    assert response.json()["total_amount"] == 150


def test_categories_summary():
    client.post("/expenses", json=sample_expense(amount=100))
    client.post("/expenses", json=sample_expense(title="Bilet", amount=50, category="Transport"))

    response = client.get("/expenses/summary/categories")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_invalid_amount():
    response = client.post("/expenses", json=sample_expense(amount=-10))
    assert response.status_code == 422


def test_missing_expense():
    response = client.get("/expenses/999")
    assert response.status_code == 404
