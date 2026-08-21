import os
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv(*args, **kwargs):
        return False

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')

BOT_TOKEN = os.getenv('BALE_BOT_TOKEN', '').strip()
ADMIN_ID = int(os.getenv('ADMIN_ID', '0') or 0)
BUILDING_NAME = os.getenv('BUILDING_NAME', 'ساختمان من').strip()
DATABASE_PATH = os.getenv('DATABASE_PATH', str(BASE_DIR / 'data' / 'building.db'))


def validate_config() -> None:
    missing = []
    if not BOT_TOKEN:
        missing.append('BALE_BOT_TOKEN')
    if not ADMIN_ID:
        missing.append('ADMIN_ID')
    if missing:
        raise RuntimeError(
            'تنظیمات ناقص است. این متغیرها را در فایل .env وارد کنید: '
            + ', '.join(missing)
        )
