from database import get_connection


def register_manual_payment(unit_id: int, amount: int, created_by: int, reference: str | None = None) -> int:
    if amount <= 0:
        raise ValueError('مبلغ پرداخت باید بیشتر از صفر باشد.')
    with get_connection() as conn:
        cur = conn.execute("INSERT INTO payments(unit_id, amount, method, reference, status, created_by_bale_id) VALUES (?, ?, 'manual', ?, 'confirmed', ?)", (unit_id, amount, reference, created_by))
        return int(cur.lastrowid)
