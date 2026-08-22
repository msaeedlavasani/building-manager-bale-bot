from database import get_connection


def get_unit_balance(unit_id: int) -> int:
    with get_connection() as conn:
        charge_row = conn.execute('SELECT COALESCE(SUM(amount), 0) AS total FROM unit_charges WHERE unit_id = ?', (unit_id,)).fetchone()
        payment_row = conn.execute("SELECT COALESCE(SUM(amount), 0) AS total FROM payments WHERE unit_id = ? AND status = 'confirmed'", (unit_id,)).fetchone()
    return int(charge_row['total']) - int(payment_row['total'])


def get_unit_ledger(unit_id: int, limit: int = 20):
    with get_connection() as conn:
        rows = conn.execute('''SELECT created_at AS happened_at, 'charge' AS kind, c.title AS title, uc.amount AS debit, 0 AS credit FROM unit_charges uc JOIN charges c ON c.id = uc.charge_id WHERE uc.unit_id = ? UNION ALL SELECT paid_at AS happened_at, 'payment' AS kind, 'پرداخت' AS title, 0 AS debit, amount AS credit FROM payments WHERE unit_id = ? AND status = 'confirmed' ORDER BY happened_at DESC LIMIT ?''', (unit_id, unit_id, limit)).fetchall()
    return [dict(r) for r in rows]


def get_debtors(building_id: int):
    with get_connection() as conn:
        units = conn.execute('SELECT id, unit_number FROM units WHERE building_id = ? AND active = 1 ORDER BY unit_number', (building_id,)).fetchall()
    result = []
    for unit in units:
        balance = get_unit_balance(unit['id'])
        if balance > 0:
            result.append({'unit_id': unit['id'], 'unit_number': unit['unit_number'], 'balance': balance})
    return result
