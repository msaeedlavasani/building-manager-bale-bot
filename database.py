import sqlite3
from contextlib import contextmanager
from pathlib import Path
from config import DATABASE_PATH

SCHEMA = r'''
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS buildings (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, bale_user_id INTEGER NOT NULL UNIQUE, full_name TEXT, phone TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS units (id INTEGER PRIMARY KEY AUTOINCREMENT, building_id INTEGER NOT NULL, unit_number TEXT NOT NULL, floor TEXT, area REAL, resident_count INTEGER DEFAULT 1, active INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(building_id, unit_number), FOREIGN KEY(building_id) REFERENCES buildings(id));
CREATE TABLE IF NOT EXISTS unit_members (id INTEGER PRIMARY KEY AUTOINCREMENT, unit_id INTEGER NOT NULL, user_id INTEGER NOT NULL, role TEXT NOT NULL CHECK(role IN ('owner','resident','manager','other')), active INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(unit_id, user_id, role), FOREIGN KEY(unit_id) REFERENCES units(id), FOREIGN KEY(user_id) REFERENCES users(id));
CREATE TABLE IF NOT EXISTS charges (id INTEGER PRIMARY KEY AUTOINCREMENT, building_id INTEGER NOT NULL, title TEXT NOT NULL, period TEXT, allocation_method TEXT NOT NULL DEFAULT 'equal', total_amount INTEGER, description TEXT, created_by_bale_id INTEGER, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(building_id) REFERENCES buildings(id));
CREATE TABLE IF NOT EXISTS unit_charges (id INTEGER PRIMARY KEY AUTOINCREMENT, charge_id INTEGER NOT NULL, unit_id INTEGER NOT NULL, amount INTEGER NOT NULL CHECK(amount >= 0), created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(charge_id, unit_id), FOREIGN KEY(charge_id) REFERENCES charges(id), FOREIGN KEY(unit_id) REFERENCES units(id));
CREATE TABLE IF NOT EXISTS expenses (id INTEGER PRIMARY KEY AUTOINCREMENT, building_id INTEGER NOT NULL, category TEXT NOT NULL, title TEXT NOT NULL, amount INTEGER NOT NULL CHECK(amount >= 0), expense_date TEXT, description TEXT, created_by_bale_id INTEGER, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(building_id) REFERENCES buildings(id));
CREATE TABLE IF NOT EXISTS payments (id INTEGER PRIMARY KEY AUTOINCREMENT, unit_id INTEGER NOT NULL, user_id INTEGER, amount INTEGER NOT NULL CHECK(amount > 0), method TEXT NOT NULL DEFAULT 'manual', reference TEXT, status TEXT NOT NULL DEFAULT 'confirmed' CHECK(status IN ('pending','confirmed','failed','reversed')), paid_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, created_by_bale_id INTEGER, FOREIGN KEY(unit_id) REFERENCES units(id), FOREIGN KEY(user_id) REFERENCES users(id));
CREATE INDEX IF NOT EXISTS idx_unit_charges_unit ON unit_charges(unit_id);
CREATE INDEX IF NOT EXISTS idx_payments_unit ON payments(unit_id);
CREATE INDEX IF NOT EXISTS idx_expenses_building ON expenses(building_id);
'''

@contextmanager
def get_connection():
    db_path = Path(DATABASE_PATH)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with get_connection() as conn:
        conn.executescript(SCHEMA)
