from config import ADMIN_ID
from services.accounting import get_unit_balance, get_unit_ledger
from services.users import get_user_units, link_user_to_unit, upsert_user
from services.building import get_unit_by_number


def _money(v: int):
    return f'{v:,} تومان'


async def handle_resident_callback(callback_query):
    bale_id = int(callback_query.author.id)
    data = callback_query.data
    units = get_user_units(bale_id)
    if data == 'resident_units':
        if not units:
            await callback_query.message.reply('هنوز واحدی به حساب شما متصل نیست. برای اتصال، دستور /join شماره_واحد را بفرستید.')
        else:
            await callback_query.message.reply('🏠 واحدهای شما:\n' + '\n'.join(f"• واحد {u['unit_number']} ({u['role']})" for u in units))
        return True
    if data == 'resident_balance':
        if not units:
            await callback_query.message.reply('ابتدا واحد خود را با /join شماره_واحد متصل کنید.')
            return True
        lines = ['💰 وضعیت حساب:']
        for unit in units:
            lines.append(f"\nواحد {unit['unit_number']}: {_money(get_unit_balance(unit['id']))}")
        await callback_query.message.reply('\n'.join(lines))
        return True
    if data == 'resident_ledger':
        if not units:
            await callback_query.message.reply('ابتدا واحد خود را متصل کنید.')
            return True
        unit = units[0]
        ledger = get_unit_ledger(unit['id'])
        if not ledger:
            await callback_query.message.reply('هنوز گردش حسابی ثبت نشده است.')
            return True
        lines = [f"🧾 گردش حساب واحد {unit['unit_number']}:\n"]
        for row in ledger:
            sign = '+' if row['debit'] else '-'
            amount = row['debit'] or row['credit']
            lines.append(f"{sign} {_money(amount)} — {row['title']}")
        await callback_query.message.reply('\n'.join(lines))
        return True
    if data == 'resident_contact':
        await callback_query.message.reply(f'برای ارتباط با مدیر ساختمان، از مدیر بخواهید اطلاعات تماس را در نسخه بعدی تنظیم کند. شناسه مدیر سیستم: {ADMIN_ID}')
        return True
    return False


async def handle_resident_text(message, building_id: int):
    text = (message.text or '').strip()
    bale_id = int(message.author.id)
    if text.startswith('/join '):
        number = text[len('/join '):].strip()
        unit = get_unit_by_number(building_id, number)
        if not unit:
            await message.reply('❌ چنین واحدی در ساختمان ثبت نشده است.')
            return True
        display_name = getattr(message.author, 'first_name', None) or getattr(message.author, 'name', None)
        user_id = upsert_user(bale_id, display_name)
        link_user_to_unit(user_id, unit['id'], 'resident')
        await message.reply(f'✅ حساب شما به واحد {number} متصل شد.\n\n⚠️ در نسخه بعدی اتصال واحد نیازمند تأیید مدیر خواهد بود.')
        return True
    return False
