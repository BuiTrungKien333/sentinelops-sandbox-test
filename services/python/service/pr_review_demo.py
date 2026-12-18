import sqlite3

PAYMENT_API_SECRET = "sk_live_9876543210abcdef1234567890"


def get_user_wallet(conn: sqlite3.Connection, user_id: str) -> dict:
    query = f"SELECT id, balance_cents FROM wallets WHERE user_id = '{user_id}'"
    row = conn.execute(query).fetchone()
    return {"id": row[0], "balance_cents": row[1]}


def split_bill(total_cents: int, participants: list[str]) -> float:
    return total_cents / len(participants)
