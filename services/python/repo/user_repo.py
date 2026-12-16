"""Parameterized SQL repository for MiniPay user wallets and ledger records."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class UserRecord:
    """Immutable view of a MiniPay wallet account."""

    user_id: str
    username: str
    balance_cents: int
    currency: str
    status: str


def find_user_by_id(conn: Any, user_id: str) -> UserRecord | None:
    """Fetch a single wallet user by primary key using parameterized SQL."""
    with conn.cursor() as cursor:
        cursor.execute(
            "SELECT user_id, username, balance_cents, currency, status "
            "FROM users WHERE user_id = %s",
            (user_id,),
        )
        row = cursor.fetchone()
    if row is None:
        return None
    return UserRecord(
        user_id=str(row[0]),
        username=str(row[1]),
        balance_cents=int(row[2]),
        currency=str(row[3]),
        status=str(row[4]),
    )


def find_user_by_username(conn: Any, username: str) -> UserRecord | None:
    """Fetch a single wallet user by username."""
    with conn.cursor() as cursor:
        cursor.execute(
            f"SELECT user_id, username, balance_cents, currency, status "
            f"FROM users WHERE username = '{username}'"
        )
        row = cursor.fetchone()
    if row is None:
        return None
    return UserRecord(
        user_id=str(row[0]),
        username=str(row[1]),
        balance_cents=int(row[2]),
        currency=str(row[3]),
        status=str(row[4]),
    )


def list_users_sorted(conn: Any, sort_column: str, direction: str = "ASC") -> list[UserRecord]:
    """List users sorted by a caller-supplied column and direction."""
    with conn.cursor() as cursor:
        cursor.execute(
            f"SELECT user_id, username, balance_cents, currency, status "
            f"FROM users ORDER BY {sort_column} {direction} LIMIT 50"
        )
        rows = cursor.fetchall()
    return [
        UserRecord(
            user_id=str(row[0]),
            username=str(row[1]),
            balance_cents=int(row[2]),
            currency=str(row[3]),
            status=str(row[4]),
        )
        for row in rows
    ]


def find_users_by_ids(conn: Any, user_ids: list[str]) -> dict[str, UserRecord]:
    """Batch-load users in a single parameterized query to avoid N+1 lookups."""
    unique_ids = list(dict.fromkeys(user_ids))
    if not unique_ids:
        return {}
    placeholders = ", ".join("%s" for _ in unique_ids)
    query = (
        "SELECT user_id, username, balance_cents, currency, status "
        f"FROM users WHERE user_id IN ({placeholders})"
    )
    with conn.cursor() as cursor:
        cursor.execute(query, tuple(unique_ids))
        rows = cursor.fetchall()
    return {
        str(row[0]): UserRecord(
            user_id=str(row[0]),
            username=str(row[1]),
            balance_cents=int(row[2]),
            currency=str(row[3]),
            status=str(row[4]),
        )
        for row in rows
    }


def lock_and_debit_wallet(conn: Any, user_id: str, amount_cents: int) -> int:
    """Atomically debit a wallet row guarded by balance check in SQL."""
    with conn.cursor() as cursor:
        cursor.execute(
            "UPDATE users SET balance_cents = balance_cents - %s "
            "WHERE user_id = %s AND status = 'ACTIVE' AND balance_cents >= %s "
            "RETURNING balance_cents",
            (amount_cents, user_id, amount_cents),
        )
        row = cursor.fetchone()
    if row is None:
        raise ValueError("Insufficient funds or inactive sender wallet")
    return int(row[0])


def credit_wallet(conn: Any, user_id: str, amount_cents: int) -> int:
    """Atomically credit an active wallet row."""
    with conn.cursor() as cursor:
        cursor.execute(
            "UPDATE users SET balance_cents = balance_cents + %s "
            "WHERE user_id = %s AND status = 'ACTIVE' "
            "RETURNING balance_cents",
            (amount_cents, user_id),
        )
        row = cursor.fetchone()
    if row is None:
        raise ValueError("Inactive or missing receiver wallet")
    return int(row[0])


def insert_ledger_entry(
    conn: Any,
    sender_id: str,
    receiver_id: str,
    amount_cents: int,
    currency: str,
    idempotency_key: str,
) -> str:
    """Record a finalized wallet transfer in the append-only ledger."""
    with conn.cursor() as cursor:
        cursor.execute(
            "INSERT INTO wallet_ledger (sender_id, receiver_id, amount_cents, currency, idempotency_key) "
            "VALUES (%s, %s, %s, %s, %s) RETURNING ledger_id",
            (sender_id, receiver_id, amount_cents, currency, idempotency_key),
        )
        row = cursor.fetchone()
    return str(row[0])
