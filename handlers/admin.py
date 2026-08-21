from config import ADMIN_ID
from services.accounting import get_debtors
from services.building import add_unit, get_unit_by_number, list_units
from services.charges import create_equal_charge
from services.expenses import register_expense
from services.payments import register_manual_payment


def _money(value: int) -> str:
    return f'{value:,} تومان'


async def handle_admin_callback(callback_query, building_id: int):
    if int(callback_query.author.id) != ADMIN_ID:
        return False
    data = callback_query.data
    if data == 'admin_units':
        units = list_units(building_id)
        text = '🏢 واحدهای ثبت‌شده:\n\n' + ('\n'.join(f"• واحد {u['unit_number']}" for u in units) if units else 'هنوز واحدی ثبت نشده است.')
        text += '\n\nبرای افزودن واحد:\n/addunit شماره_واحد\nمثال: /addunit 4'
        await callback_query.message.reply(text); return True
    if data == 'admin_charge':
        await callback_query.message.reply('برای ثبت شارژ مساوی:\n/addcharge مبلغ | عنوان | دوره\nمثال:\n/addcharge 500000 | شارژ مرداد | 1405-05'); return True
    if data == 'admin_expense':
        await callback_query.message.reply('برای ثبت هزینه:\n/expense مبلغ | دسته‌بندی | عنوان\nمثال:\n/expense 3600000 | تعمیرات | تعمیر پمپ آب'); return True
    if data == 'admin_payment':
        await callback_query.message.reply('برای ثبت پرداخت دستی:\n/payment شماره_واحد | مبلغ | مرجع اختیاری\nمثال:\n/payment 4 | 500000 | کارت‌به‌کارت'); return True
    if data == 'admin_debtors':
        debtors = get_debtors(building_id)
        if not debtors: await callback_query.message.reply('✅ هیچ واحد بدهکاری وجود ندارد.')
        else: await callback_query.message.reply('📊 بدهکاران:\n\n' + '\n'.join(f"• واحد {d['unit_number']}: {_money(d['balance'])}" for d in debtors))
        return True
    if data == 'admin_help':
        await callback_query.message.reply('دستورات مدیر:\n/addunit\n/addcharge\n/expense\n/payment\n/debtors\n/units'); return True
    return False


async def handle_admin_text(message, building_id: int):
    if int(message.author.id) != ADMIN_ID: return False
    text = (message.text or '').strip()
    try:
        if text.startswith('/addunit '):
            number = text[len('/addunit '):].strip(); add_unit(building_id, number); await message.reply(f'✅ واحد {number} ثبت شد.'); return True
        if text == '/units':
            units = list_units(building_id); await message.reply('\n'.join(f"واحد {u['unit_number']}" for u in units) or 'واحدی ثبت نشده است.'); return True
        if text.startswith('/addcharge '):
            parts = [p.strip() for p in text[len('/addcharge '):].split('|')]
            if len(parts) < 2: raise ValueError('قالب صحیح: /addcharge مبلغ | عنوان | دوره')
            amount = int(parts[0].replace(',', '')); title = parts[1]; period = parts[2] if len(parts) > 2 and parts[2] else None
            create_equal_charge(building_id, title, amount, period, ADMIN_ID); await message.reply(f'✅ {_money(amount)} برای همه واحدها با عنوان «{title}» ثبت شد.'); return True
        if text.startswith('/expense '):
            parts = [p.strip() for p in text[len('/expense '):].split('|')]
            if len(parts) < 3: raise ValueError('قالب صحیح: /expense مبلغ | دسته‌بندی | عنوان')
            amount = int(parts[0].replace(',', '')); register_expense(building_id, parts[1], parts[2], amount, ADMIN_ID); await message.reply(f'✅ هزینه «{parts[2]}» به مبلغ {_money(amount)} ثبت شد.'); return True
        if text.startswith('/payment '):
            parts = [p.strip() for p in text[len('/payment '):].split('|')]
            if len(parts) < 2: raise ValueError('قالب صحیح: /payment شماره_واحد | مبلغ | مرجع')
            unit = get_unit_by_number(building_id, parts[0])
            if not unit: raise ValueError('این واحد پیدا نشد.')
            amount = int(parts[1].replace(',', '')); reference = parts[2] if len(parts) > 2 else None
            register_manual_payment(unit['id'], amount, ADMIN_ID, reference); await message.reply(f"✅ پرداخت واحد {unit['unit_number']} به مبلغ {_money(amount)} ثبت شد."); return True
        if text == '/debtors':
            debtors = get_debtors(building_id); report = '\n'.join(f"واحد {d['unit_number']}: {_money(d['balance'])}" for d in debtors); await message.reply(report or '✅ بدهکاری وجود ندارد.'); return True
    except (ValueError, IndexError) as exc:
        await message.reply(f'❌ {exc}'); return True
    return False
