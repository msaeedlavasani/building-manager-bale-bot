from database import get_connection


def register_expense(building_id: int, category: str, title: str, amount: int, created_by: int, expense_date=None, description=None) -> int:
    if amount <= 0:
        raise ValueError('مبلغ هزینه باید بیشتر از صفر باشد.')
    with get_connection() as conn:
        cur = conn.execute('INSERT INTO expenses(building_id, category, title, amount, expense_date, description, created_by_bale_id) VALUES (?, ?, ?, ?, ?, ?, ?)', (building_id, category.strip(), title.strip(), amount, expense_date, description, created_by))
        return int(cur.lastrowid)
