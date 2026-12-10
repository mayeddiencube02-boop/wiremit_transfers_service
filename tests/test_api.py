from decimal import Decimal


def make_transfer(client, world, amount=100):
    return client.post(
        "/transfers",
        json={
            "customerId": world["customer_a"],
            "recipientId": world["recipient_a"],
            "amount": amount,
        },
    )


# GET /health 

def test_health_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_returns_503_when_database_down(client, monkeypatch):
    def boom():
        raise RuntimeError("db down")

    monkeypatch.setattr("app.main.get_connection", boom)
    assert client.get("/health").status_code == 503


# POST /transfers 

def test_create_transfer_success(client, world):
    response = make_transfer(client, world, 100)
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "PENDING"
    assert Decimal(body["fee"]) == Decimal("3.00")
    assert Decimal(body["total"]) == Decimal("103.00")


def test_create_transfer_minimum_fee(client, world):
    body = make_transfer(client, world, 50).json()
    assert Decimal(body["fee"]) == Decimal("2.00")
    assert Decimal(body["total"]) == Decimal("52.00")


def test_create_transfer_amount_too_low(client, world):
    response = make_transfer(client, world, 5)
    assert response.status_code == 400
    assert "between" in response.json()["detail"]


def test_create_transfer_amount_too_high(client, world):
    assert make_transfer(client, world, 1000.01).status_code == 400


def test_create_transfer_too_many_decimals(client, world):
    assert make_transfer(client, world, "10.999").status_code == 400


def test_create_transfer_recipient_of_another_customer(client, world):
    response = client.post(
        "/transfers",
        json={
            "customerId": world["customer_a"],
            "recipientId": world["recipient_b"],  # belongs to customer B
            "amount": 100,
        },
    )
    assert response.status_code == 400
    assert "does not belong" in response.json()["detail"]


def test_create_transfer_unknown_customer(client):
    response = client.post(
        "/transfers",
        json={"customerId": 999999999, "recipientId": 1, "amount": 100},
    )
    assert response.status_code == 400


def test_create_transfer_missing_field(client):
    assert client.post("/transfers", json={"amount": 100}).status_code == 400


# GET /transfers/{id}

def test_get_transfer(client, world):
    created = make_transfer(client, world).json()
    response = client.get(f"/transfers/{created['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_get_transfer_not_found(client):
    assert client.get("/transfers/999999999").status_code == 404


# PATCH /transfers/{id}/cancel

def test_cancel_pending_transfer(client, world):
    created = make_transfer(client, world).json()
    response = client.patch(f"/transfers/{created['id']}/cancel")
    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"


def test_cancel_twice_returns_409(client, world):
    created = make_transfer(client, world).json()
    client.patch(f"/transfers/{created['id']}/cancel")
    assert client.patch(f"/transfers/{created['id']}/cancel").status_code == 409


def test_cancel_not_found(client):
    assert client.patch("/transfers/999999999/cancel").status_code == 404


# GET /customers/{id}/transfers 

def test_list_transfers_newest_first(client, world):
    first = make_transfer(client, world, 100).json()
    second = make_transfer(client, world, 200).json()
    response = client.get(f"/customers/{world['customer_a']}/transfers")
    assert response.status_code == 200
    assert [t["id"] for t in response.json()] == [second["id"], first["id"]]


def test_list_transfers_status_filter(client, world):
    keep = make_transfer(client, world, 100).json()
    cancelled = make_transfer(client, world, 200).json()
    client.patch(f"/transfers/{cancelled['id']}/cancel")

    response = client.get(f"/customers/{world['customer_a']}/transfers?status=PENDING")
    assert [t["id"] for t in response.json()] == [keep["id"]]


def test_list_transfers_invalid_status(client, world):
    response = client.get(f"/customers/{world['customer_a']}/transfers?status=BOGUS")
    assert response.status_code == 400


def test_list_transfers_unknown_customer(client):
    assert client.get("/customers/999999999/transfers").status_code == 404