from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🍔 Еда", callback_data="food")],
        [InlineKeyboardButton(text="🥤 Напитки", callback_data="drinks")]
    ])

def food_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🥪 Сэндвичи", callback_data="food_sandwiches")],
        [InlineKeyboardButton(text="🥗 Фреш боксы", callback_data="food_freshboxes")],
        [InlineKeyboardButton(text="🥐 Круассаны", callback_data="food_croissants")],
        [InlineKeyboardButton(text="🥙 Боулы", callback_data="food_bowls")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_main")]
    ])

def back_to_food():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ Назад к еде", callback_data="food")]
    ])

def back_to_main():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ Главное меню", callback_data="back_main")]
    ])

def admin_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Добавить товар", callback_data="admin_add")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_main")]
    ])

def admin_category_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🍔 Еда", callback_data="admin_cat_food")],
        [InlineKeyboardButton(text="🥤 Напитки", callback_data="admin_cat_drinks")],
        [InlineKeyboardButton(text="❌ Отмена", callback_data="admin_cancel")]
    ])

def admin_food_subcategory():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🥪 Сэндвичи", callback_data="admin_sub_sandwiches")],
        [InlineKeyboardButton(text="🥗 Фреш боксы", callback_data="admin_sub_freshboxes")],
        [InlineKeyboardButton(text="🥐 Круассаны", callback_data="admin_sub_croissants")],
        [InlineKeyboardButton(text="🥙 Боулы", callback_data="admin_sub_bowls")],
        [InlineKeyboardButton(text="❌ Отмена", callback_data="admin_cancel")]
    ])

def admin_cancel():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❌ Отмена", callback_data="admin_cancel")]
    ])

def products_list(products, back_callback):
    keyboard = []
    for product in products:
        keyboard.append([InlineKeyboardButton(
            text=f"{product['name']} - {product['price']} ₽",
            callback_data=f"product_{product['id']}"
        )])
    keyboard.append([InlineKeyboardButton(text="◀️ Назад", callback_data=back_callback)])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)
