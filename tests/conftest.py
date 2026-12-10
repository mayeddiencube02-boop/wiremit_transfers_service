import uuid

import pytest
from fastapi.testclient import TestClient

from app.db import get_connection
from app.main import app


@pytest.fixture(scope="session")
def client():
    return TestClient(app)


@pytest.fixture
def world():
    """Create two customers, each with one recipient. Clean up afterwards."""
    tag = uuid.uuid4().hex[:8]
    ids = {}
    with get_connection() as conn:
        for name in ("a", "b"):
            cust = conn.execute(
                "INSERT INTO customers (full_name, email) VALUES (%s, %s) RETURNING id",
                (f"Test {name} {tag}", f"{name}-{tag}@test.example"),
            ).fetchone()["id"]
            rec = conn.execute(
                "INSERT INTO recipients (customer_id, full_name) VALUES (%s, %s) RETURNING id",
                (cust, f"Recipient {name} {tag}"),
            ).fetchone()["id"]
            ids[f"customer_{name}"] = cust
            ids[f"recipient_{name}"] = rec

    yield ids

    customers = [ids["customer_a"], ids["customer_b"]]
    with get_connection() as conn:
        conn.execute("DELETE FROM transfers WHERE customer_id = ANY(%s)", (customers,))
        conn.execute("DELETE FROM recipients WHERE customer_id = ANY(%s)", (customers,))
        conn.execute("DELETE FROM customers WHERE id = ANY(%s)", (customers,))