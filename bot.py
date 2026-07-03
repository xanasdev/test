import asyncio
import logging
import os
from pathlib import Path
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from dotenv import load_dotenv

import database as db
import keyboards as kb

# Загружаем .env из папки с ботом
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")
COMPANY_PHONE = os.getenv("COMPANY_PHONE")

logging.basicConfig(level=logging.INFO)

from aiogram.client.session.aiohttp import AiohttpSession
session = AiohttpSession(proxy="socks5://proxy.telegram.org:443")
bot = Bot(token=BOT_TOKEN, session=session)
dp = Dispatcher()
router = Router()

class AddProduct(StatesGroup):
    category = State()
    subcategory = State()
    name = State()
    description = State()
    price = State()
    image = State()

@router.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "🍽 Добро пожаловать в Eminov Company!\n\n"
        "Выберите раздел меню:",
        reply_markup=kb.main_menu()
    )

@router.message(Command("admin"))
async def cmd_admin(message: Message):
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("❌ Использование: /admin пароль")
        return
    
    password = args[1]
    if password != ADMIN_PASSWORD:
        await message.answer("❌ Неверный пароль")
        return
    
    await db.add_admin(message.from_user.id)
    await message.answer("✅ Вы стали администратором!", reply_markup=kb.admin_menu())

@router.callback_query(F.data == "back_main")
async def back_main(callback: CallbackQuery):
    await callback.message.edit_text(
        "🍽 Добро пожаловать в Eminov Company!\n\n"
        "Выберите раздел меню:",
        reply_markup=kb.main_menu()
    )

@router.callback_query(F.data == "food")
async def food_menu(callback: CallbackQuery):
    await callback.message.edit_text(
        "🍔 Еда\n\nВыберите категорию:",
        reply_markup=kb.food_menu()
    )

@router.callback_query(F.data.startswith("food_"))
async def food_subcategory(callback: CallbackQuery):
    subcategory_map = {
        "food_sandwiches": ("sandwiches", "🥪 Сэндвичи"),
        "food_freshboxes": ("freshboxes", "🥗 Фреш боксы"),
        "food_croissants": ("croissants", "🥐 Круассаны"),
        "food_bowls": ("bowls", "🥙 Боулы")
    }
    
    subcategory, title = subcategory_map.get(callback.data, (None, None))
    if not subcategory:
        return
    
    products = await db.get_products_by_category("food", subcategory)
    
    if not products:
        await callback.message.edit_text(
            f"{title}\n\n❌ Товары пока не добавлены",
            reply_markup=kb.back_to_food()
        )
        return
    
    await callback.message.edit_text(
        f"{title}\n\nВыберите товар:",
        reply_markup=kb.products_list(products, "food")
    )

@router.callback_query(F.data == "drinks")
async def drinks_menu(callback: CallbackQuery):
    products = await db.get_products_by_category("drinks")
    
    if not products:
        await callback.message.edit_text(
            "🥤 Напитки\n\n❌ Товары пока не добавлены",
            reply_markup=kb.back_to_main()
        )
        return
    
    await callback.message.edit_text(
        "🥤 Напитки\n\nВыберите товар:",
        reply_markup=kb.products_list(products, "back_main")
    )

@router.callback_query(F.data.startswith("product_"))
async def show_product(callback: CallbackQuery):
    product_id = int(callback.data.split("_")[1])
    product = await db.get_product_by_id(product_id)
    
    if not product:
        await callback.answer("❌ Товар не найден", show_alert=True)
        return
    
    text = f"📍 {product['name']}\n\n"
    text += f"{product['description']}\n\n"
    text += f"💰 Цена: {product['price']} ₽"
    
    # Определяем кнопку назад
    if product['category'] == 'food':
        back_callback = f"food_{product['subcategory']}"
    else:
        back_callback = "drinks"
    
    product_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛒 Заказать еду", callback_data=f"order_{product_id}")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data=back_callback)]
    ])
    
    if product['image_url']:
        await callback.message.delete()
        await bot.send_photo(
            chat_id=callback.message.chat.id,
            photo=product['image_url'],
            caption=text,
            reply_markup=product_kb
        )
    else:
        await callback.message.edit_text(text, reply_markup=product_kb)

@router.callback_query(F.data.startswith("order_"))
async def order_product(callback: CallbackQuery):
    await callback.answer(
        f"📞 Для заказа звоните:\n{COMPANY_PHONE}",
        show_alert=True
    )

# Админ-панель
@router.callback_query(F.data == "admin_add")
async def admin_add_start(callback: CallbackQuery, state: FSMContext):
    if not await db.is_admin(callback.from_user.id):
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    await callback.message.edit_text(
        "➕ Добавление товара\n\nВыберите категорию:",
        reply_markup=kb.admin_category_menu()
    )
    await state.set_state(AddProduct.category)

@router.callback_query(F.data.startswith("admin_cat_"))
async def admin_select_category(callback: CallbackQuery, state: FSMContext):
    category = callback.data.replace("admin_cat_", "")
    await state.update_data(category=category)
    
    if category == "food":
        await callback.message.edit_text(
            "Выберите подкатегорию:",
            reply_markup=kb.admin_food_subcategory()
        )
        await state.set_state(AddProduct.subcategory)
    else:
        await state.update_data(subcategory=None)
        await callback.message.edit_text(
            "Введите название товара:",
            reply_markup=kb.admin_cancel()
        )
        await state.set_state(AddProduct.name)

@router.callback_query(F.data.startswith("admin_sub_"))
async def admin_select_subcategory(callback: CallbackQuery, state: FSMContext):
    subcategory = callback.data.replace("admin_sub_", "")
    await state.update_data(subcategory=subcategory)
    
    await callback.message.edit_text("Введите название товара:")
    await state.set_state(AddProduct.name)

@router.message(AddProduct.name)
async def admin_add_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Введите описание товара:")
    await state.set_state(AddProduct.description)

@router.message(AddProduct.description)
async def admin_add_description(message: Message, state: FSMContext):
    await state.update_data(description=message.text)
    await message.answer("Введите цену товара (только число):")
    await state.set_state(AddProduct.price)

@router.message(AddProduct.price)
async def admin_add_price(message: Message, state: FSMContext):
    try:
        price = float(message.text)
        await state.update_data(price=price)
        await message.answer("Отправьте фото товара или напишите 'нет' чтобы пропустить:")
        await state.set_state(AddProduct.image)
    except ValueError:
        await message.answer("❌ Неверный формат цены. Введите число:")

@router.message(AddProduct.image)
async def admin_add_image(message: Message, state: FSMContext):
    data = await state.get_data()
    
    image_url = None
    if message.photo:
        image_url = message.photo[-1].file_id
    
    await db.add_product(
        category=data['category'],
        subcategory=data.get('subcategory'),
        name=data['name'],
        description=data['description'],
        price=data['price'],
        image_url=image_url
    )
    
    await message.answer(
        "✅ Товар успешно добавлен!",
        reply_markup=kb.admin_menu()
    )
    await state.clear()

@router.callback_query(F.data == "admin_cancel")
async def admin_cancel_handler(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        "❌ Действие отменено",
        reply_markup=kb.admin_menu()
    )

async def main():
    await db.init_db()
    dp.include_router(router)
    while True:
        try:
            await dp.start_polling(bot)
        except Exception as e:
            logging.error(f"Polling error: {e}")
            await asyncio.sleep(5)

if __name__ == "__main__":
    asyncio.run(main())
