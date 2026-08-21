from balethon.objects import InlineKeyboard, InlineKeyboardButton


def _keyboard(rows):
    return InlineKeyboard(*[
        [InlineKeyboardButton(text=text, callback_data=data) for text, data in row]
        for row in rows
    ])


def admin_menu():
    return _keyboard([
        [('🏢 واحدها', 'admin_units'), ('💰 تعریف شارژ', 'admin_charge')],
        [('🧾 ثبت هزینه', 'admin_expense'), ('💳 ثبت پرداخت', 'admin_payment')],
        [('📊 بدهکاران', 'admin_debtors'), ('⚙️ راهنما', 'admin_help')],
    ])


def resident_menu():
    return _keyboard([
        [('💰 وضعیت حساب', 'resident_balance'), ('🧾 گردش حساب', 'resident_ledger')],
        [('🏠 واحدهای من', 'resident_units'), ('☎️ ارتباط با مدیر', 'resident_contact')],
    ])
