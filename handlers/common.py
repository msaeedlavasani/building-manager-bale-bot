from config import ADMIN_ID, BUILDING_NAME
from keyboards.menus import admin_menu, resident_menu


async def show_home(message):
    user_id = int(message.author.id)
    if user_id == ADMIN_ID:
        await message.reply(f'مدیریت {BUILDING_NAME}\n\nیک گزینه را انتخاب کنید:', reply_markup=admin_menu())
    else:
        await message.reply(f'سلام 👋\nبه سامانه مدیریت {BUILDING_NAME} خوش آمدید.', reply_markup=resident_menu())
