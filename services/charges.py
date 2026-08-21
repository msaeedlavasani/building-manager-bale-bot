from database import get_connection
from services.building import list_units


def create_equal_charge(building_id: int, title: str, amount_per_unit: int, period: str | None, created_by: int) -> int:
    if amount_per_unit <= 0:
        raise ValueError('مبلغ شارژ باید بیشتر از صفر باشد.')
    units = list_units(building_id)
    if not units:
        raise ValueError('ابتدا حداقل یک واحد ثبت کنید.')
    with get_connection() as conn:
        cur = conn.execute("INSERT INTO charges(building_id, title, period, allocation_method, total_amount, created_by_bale_id) VALUES (?, ?, ?, 'equal', ?, ?)", (building_id, title.strip(), period, amount_per_unit * len(units), created_by))
        charge_id = int(cur.lastrowid)
        conn.executemany('INSERT INTO unit_charges(charge_id, unit_id, amount) VALUES (?, ?, ?)', [(charge_id, u['id'], amount_per_unit) for u in units])
        return charge_id
