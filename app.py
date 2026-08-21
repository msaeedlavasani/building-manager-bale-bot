import logging
from balethon import Client
from config import BOT_TOKEN, BUILDING_NAME, validate_config
from database import init_db
from handlers.admin import handle_admin_callback, handle_admin_text
from handlers.common import show_home
from handlers.resident import handle_resident_callback, handle_resident_text
from services.building import ensure_building

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s')
logger = logging.getLogger(__name__)
validate_config()
init_db()
BUILDING_ID = ensure_building(BUILDING_NAME)
bot = Client(BOT_TOKEN)

@bot.on_message()
async def on_message(message):
    text = (message.text or '').strip()
    if text == '/start':
        await show_home(message); return
    if await handle_admin_text(message, BUILDING_ID): return
    if await handle_resident_text(message, BUILDING_ID): return
    if text.startswith('/'):
        await message.reply('دستور شناخته نشد. /start را بفرستید تا منوی اصلی را ببینید.')

@bot.on_callback_query()
async def on_callback(callback_query):
    try:
        if await handle_admin_callback(callback_query, BUILDING_ID): return
        if await handle_resident_callback(callback_query): return
    except Exception:
        logger.exception('Callback processing failed')
        await callback_query.message.reply('❌ خطایی رخ داد. دوباره تلاش کنید.')

if __name__ == '__main__':
    logger.info('Starting Bale building-management bot...')
    bot.run()
