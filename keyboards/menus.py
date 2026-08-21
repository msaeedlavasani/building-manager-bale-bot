try:
    from balethon.objects import InlineKeyboard, InlineButton
except ImportError:
    InlineKeyboard = InlineButton = None


def _keyboard(rows):
    if InlineKeyboard is None:
        return None
    return InlineKeyboard(*[[InlineButton(text, callback_data=data) for text, data in row] for row in rows])


def admin_menu():
    return _keyboard([[('🏢 واحدها', 'admin_units'), ('💰 تعریف شارژ', 'admin_charge')], [('🧾 ثبت هزینه', 'admin_expense'), ('💳 ثبت پرداخت', 'admin_payment')], [('📊 بدهکاران', 'admin_debtors'), ('⚙️ راهنما', 'admin_help')]])


def resident_menu():
    return _keyboard([[('💰 وضعیت حساب', 'resident_balance'), ('🧾 گردش حساب', 'resident_ledger')], [('🏠 واحدهای من', 'resident_units'), ('☎️ ارتباط با مدیر', 'resident_contact')]])
