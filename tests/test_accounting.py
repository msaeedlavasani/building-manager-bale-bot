import os
import tempfile
import unittest

_tmp = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
_tmp.close()
os.environ['DATABASE_PATH'] = _tmp.name

from database import init_db
from services.accounting import get_unit_balance
from services.building import ensure_building, add_unit
from services.charges import create_equal_charge
from services.payments import register_manual_payment


class AccountingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db(); cls.building_id = ensure_building('Test'); cls.unit_id = add_unit(cls.building_id, '1')

    @classmethod
    def tearDownClass(cls):
        try: os.unlink(_tmp.name)
        except OSError: pass

    def test_charge_and_payment_balance(self):
        create_equal_charge(self.building_id, 'شارژ تست', 500_000, '1405-05', 1)
        self.assertEqual(get_unit_balance(self.unit_id), 500_000)
        register_manual_payment(self.unit_id, 200_000, 1, 'test')
        self.assertEqual(get_unit_balance(self.unit_id), 300_000)


if __name__ == '__main__':
    unittest.main()
