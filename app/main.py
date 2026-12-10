from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal, Optional

import psycopg
from fastapi import Depends, FastAPI, HTTPException, Path
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.db import get_connection, get_db
from app.fees import calculate_fee

MAX_ID = 9_223_372_036_854_775_807  # largest value a BIGINT can hold
CENT = Decimal("0.01")

Status = Literal["PENDING", "PAID", "FAILED", "CANCELLED"]
PathId = Annotated[int, Path(ge=1, le=MAX_ID)]

app = FastAPI(title="Wiremit Transfers Service")

# Column list shared by every query, aliased to the API's camelCase names
COLUMNS = (
    'id, customer_id AS "customerId", recipient_id AS "recipientId", '
    'amount, fee, total, status, created_at AS "createdAt"'
)


class TransferIn(BaseModel):
    customerId: int = Field(ge=1, le=MAX_ID)
    recipientId: int = Field(ge=1, le=MAX_ID)
    amount: Decimal


class TransferOut(BaseModel):
    id: int
    customerId: int
    recipientId: int
    amount: Decimal
    fee: Decimal
    total: Decimal
    status: Status
    createdAt: datetime


# Error handling

@app.exception_handler(RequestValidationError)
async def validation_error_handler(request, exc):
    """The brief wants 400 (FastAPI's default is 422) with a clear message."""
    messages = []
    for err in exc.errors():
        field = ".".join(str(p) for p in err["loc"][1:])  # drop 'body'/'query'
        messages.append(f"{field}: {err['msg']}" if field else err["msg"])
    return JSONResponse(status_code=400, content={"detail": messages})


@app.exception_handler(psycopg.OperationalError)
async def database_down_handler(request, exc):
    return JSONResponse(status_code=503, content={"detail": "Database unavailable"})


# Endpoints 

@app.get("/health")
def health():
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")
    except Exception:
        return JSONResponse(
            status_code=503,
            content={"status": "error", "detail": "Database cannot be reached"},
        )
    return {"status": "ok"}


@app.post("/transfers", status_code=201, response_model=TransferOut)
def create_transfer(body: TransferIn, conn=Depends(get_db)):
    # 1. Amount: at most 2 decimals, and inside the allowed range
    if body.amount.as_tuple().exponent < -2:
        raise HTTPException(400, "amount must have at most 2 decimal places")
    amount = body.amount.quantize(CENT)
    try:
        fee = calculate_fee(amount)  # raises ValueError if outside 10 to 1000
    except ValueError as exc:
        raise HTTPException(400, str(exc))

    # 2. The customer must exist
    customer = conn.execute(
        "SELECT id FROM customers WHERE id = %s", (body.customerId,)
    ).fetchone()
    if customer is None:
        raise HTTPException(400, f"Customer {body.customerId} does not exist")

    # 3. The recipient must exist AND belong to that customer
    recipient = conn.execute(
        "SELECT id FROM recipients WHERE id = %s AND customer_id = %s",
        (body.recipientId, body.customerId),
    ).fetchone()
    if recipient is None:
        raise HTTPException(
            400,
            f"Recipient {body.recipientId} does not exist "
            f"or does not belong to customer {body.customerId}",
        )

    # 4. Save as PENDING and return it
    row = conn.execute(
        f"""INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status)
            VALUES (%s, %s, %s, %s, %s, 'PENDING')
            RETURNING {COLUMNS}""",
        (body.customerId, body.recipientId, amount, fee, amount + fee),
    ).fetchone()
    conn.commit()
    return row


@app.get("/transfers/{transfer_id}", response_model=TransferOut)
def get_transfer(transfer_id: PathId, conn=Depends(get_db)):
    row = conn.execute(
        f"SELECT {COLUMNS} FROM transfers WHERE id = %s", (transfer_id,)
    ).fetchone()
    if row is None:
        raise HTTPException(404, f"Transfer {transfer_id} not found")
    return row


@app.patch("/transfers/{transfer_id}/cancel", response_model=TransferOut)
def cancel_transfer(transfer_id: PathId, conn=Depends(get_db)):
    # One atomic statement: only a PENDING row can be changed
    row = conn.execute(
        f"""UPDATE transfers SET status = 'CANCELLED'
            WHERE id = %s AND status = 'PENDING'
            RETURNING {COLUMNS}""",
        (transfer_id,),
    ).fetchone()
    if row is not None:
        conn.commit()
        return row

    # Nothing updated: either it doesn't exist (404) or it isn't PENDING (409)
    existing = conn.execute(
        "SELECT status FROM transfers WHERE id = %s", (transfer_id,)
    ).fetchone()
    if existing is None:
        raise HTTPException(404, f"Transfer {transfer_id} not found")
    raise HTTPException(
        409,
        f"Transfer is {existing['status']}; only PENDING transfers can be cancelled",
    )


@app.get("/customers/{customer_id}/transfers", response_model=list[TransferOut])
def list_customer_transfers(
    customer_id: PathId,
    status: Optional[Status] = None,
    conn=Depends(get_db),
):
    customer = conn.execute(
        "SELECT id FROM customers WHERE id = %s", (customer_id,)
    ).fetchone()
    if customer is None:
        raise HTTPException(404, f"Customer {customer_id} not found")

    sql = f"SELECT {COLUMNS} FROM transfers WHERE customer_id = %s"
    params = [customer_id]
    if status is not None:
        sql += " AND status = %s"
        params.append(status)
    sql += " ORDER BY created_at DESC, id DESC"  # newest first

    return conn.execute(sql, params).fetchall()