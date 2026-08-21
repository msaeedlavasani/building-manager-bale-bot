from database import get_connection


def ensure_building(name: str) -> int:
    with get_connection() as conn:
        row = conn.execute('SELECT id FROM buildings ORDER BY id LIMIT 1').fetchone()
        if row:
            return int(row['id'])
        cur = conn.execute('INSERT INTO buildings(name) VALUES (?)', (name,))
        return int(cur.lastrowid)


def add_unit(building_id: int, unit_number: str, floor=None, area=None, resident_count=1) -> int:
    unit_number = unit_number.strip()
    if not unit_number:
        raise ValueError('شماره واحد نمی‌تواند خالی باشد.')
    with get_connection() as conn:
        cur = conn.execute('INSERT INTO units(building_id, unit_number, floor, area, resident_count) VALUES (?, ?, ?, ?, ?)', (building_id, unit_number, floor, area, resident_count))
        return int(cur.lastrowid)


def list_units(building_id: int):
    with get_connection() as conn:
        rows = conn.execute('SELECT id, unit_number, floor, area, resident_count FROM units WHERE building_id = ? AND active = 1 ORDER BY CAST(unit_number AS INTEGER), unit_number', (building_id,)).fetchall()
    return [dict(r) for r in rows]


def get_unit_by_number(building_id: int, unit_number: str):
    with get_connection() as conn:
        row = conn.execute('SELECT * FROM units WHERE building_id = ? AND unit_number = ? AND active = 1', (building_id, unit_number.strip())).fetchone()
    return dict(row) if row else None
