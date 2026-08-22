from database import get_connection


def upsert_user(bale_user_id: int, full_name: str | None = None) -> int:
    with get_connection() as conn:
        row = conn.execute('SELECT id FROM users WHERE bale_user_id = ?', (bale_user_id,)).fetchone()
        if row:
            if full_name:
                conn.execute('UPDATE users SET full_name = COALESCE(NULLIF(?, ""), full_name) WHERE id = ?', (full_name, row['id']))
            return int(row['id'])
        cur = conn.execute('INSERT INTO users(bale_user_id, full_name) VALUES (?, ?)', (bale_user_id, full_name))
        return int(cur.lastrowid)


def link_user_to_unit(user_id: int, unit_id: int, role: str = 'resident'):
    with get_connection() as conn:
        conn.execute('INSERT OR IGNORE INTO unit_members(unit_id, user_id, role, active) VALUES (?, ?, ?, 1)', (unit_id, user_id, role))


def get_user_units(bale_user_id: int):
    with get_connection() as conn:
        rows = conn.execute('''SELECT u.id, u.unit_number, um.role FROM users usr JOIN unit_members um ON um.user_id = usr.id AND um.active = 1 JOIN units u ON u.id = um.unit_id AND u.active = 1 WHERE usr.bale_user_id = ? ORDER BY u.unit_number''', (bale_user_id,)).fetchall()
    return [dict(r) for r in rows]
