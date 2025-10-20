from aiogram.types import (ReplyKeyboardMarkup, KeyboardButton,
                           InlineKeyboardMarkup, InlineKeyboardButton)


def kb_menu(is_admin=False):
    keyboard = []

    if is_admin:
        keyboard.append([
            KeyboardButton(text='📁 Управление категориями'),
            KeyboardButton(text='🛍️ Управление товарами')
        ])
        keyboard.append([
            KeyboardButton(text='👥 Пользователи')
        ])

    keyboard.append([
        KeyboardButton(text='📂 Категории'),
        KeyboardButton(text='🛒 Товары')
    ])

    return ReplyKeyboardMarkup(
        resize_keyboard=True,
        keyboard=keyboard
    )


def kb_back():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='🔙 Назад', callback_data='back_to:menu')]
    ])


def kb_admin_categories():
    list_btn = [
        [InlineKeyboardButton(text='➕ Добавить категорию', callback_data='admin_add_category')],
        [InlineKeyboardButton(text='📋 Список категорий', callback_data='admin_list_categories')],
        [InlineKeyboardButton(text='🛍️ Товары по категориям', callback_data='admin_view_products_by_categories')],
        [InlineKeyboardButton(text='🔙 Назад', callback_data='back_to:menu')]
    ]
    return InlineKeyboardMarkup(inline_keyboard=list_btn)


def kb_admin_products():
    list_btn = [
        [InlineKeyboardButton(text='➕ Добавить товар', callback_data='admin_add_product')],
        [InlineKeyboardButton(text='📋 Все товары', callback_data='admin_list_products')],
        [InlineKeyboardButton(text='📂 Товары по категориям', callback_data='admin_view_products_by_categories')],
        [InlineKeyboardButton(text='🔙 Назад', callback_data='back_to:menu')]
    ]
    return InlineKeyboardMarkup(inline_keyboard=list_btn)


def kb_cancel():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='❌ Отмена', callback_data='admin_cancel')]
    ])


def kb_categories_with_products():
    list_btn = [
        [InlineKeyboardButton(text='📂 Показать категории', callback_data='user_view_categories')],
        [InlineKeyboardButton(text='🛍️ Товары по категориям', callback_data='user_view_products_by_categories')],
        [InlineKeyboardButton(text='🔙 Назад', callback_data='back_to:menu')]
    ]
    return InlineKeyboardMarkup(inline_keyboard=list_btn)


def kb_products_with_back():
    list_btn = [
        [InlineKeyboardButton(text='🔙 Назад', callback_data='back_to:menu')]
    ]
    return InlineKeyboardMarkup(inline_keyboard=list_btn)


def kb_user_management():
    list_btn = [
        [InlineKeyboardButton(text='📋 Список пользователей', callback_data='admin_list_users')],
        [InlineKeyboardButton(text='🔙 Назад', callback_data='back_to:menu')]
    ]
    return InlineKeyboardMarkup(inline_keyboard=list_btn)


def kb_users_list(users):
    """Клавиатура со списком пользователей для удаления"""
    list_btn = []
    for user in users:
        username = user[1] or f"ID_{user[0]}"
        list_btn.append([
            InlineKeyboardButton(
                text=f"🗑️ {username}",
                callback_data=f'delete_user:{user[0]}'
            )
        ])
    list_btn.append([InlineKeyboardButton(text='🔙 Назад', callback_data='back_to:user_management')])
    return InlineKeyboardMarkup(inline_keyboard=list_btn)


def kb_categories_lists_admin(categories):
    """Клавиатура со списком категорий для управления"""
    list_btn = []
    for category in categories:
        list_btn.append([
            InlineKeyboardButton(text=f"✏️ {category[1]}", callback_data=f'edit_category:{category[0]}'),
            InlineKeyboardButton(text=f"🗑️", callback_data=f'delete_category:{category[0]}')
        ])
    list_btn.append([InlineKeyboardButton(text='🔙 Назад', callback_data='back_to:category_management')])
    return InlineKeyboardMarkup(inline_keyboard=list_btn)


def kb_products_lists_admin(products):
    """Клавиатура со списком товаров для управления"""
    list_btn = []
    for product in products:
        list_btn.append([
            InlineKeyboardButton(text=f"✏️ {product[1]}", callback_data=f'edit_product:{product[0]}'),
            InlineKeyboardButton(text=f"🗑️", callback_data=f'delete_product:{product[0]}')
        ])
    list_btn.append([InlineKeyboardButton(text='🔙 Назад', callback_data='back_to:product_management')])
    return InlineKeyboardMarkup(inline_keyboard=list_btn)


def kb_edit_category(category_id: int):
    """Клавиатура для редактирования категории"""
    list_btn = [
        [InlineKeyboardButton(text='✏️ Изменить название', callback_data=f'edit_category_name:{category_id}')],
        [InlineKeyboardButton(text='📝 Изменить описание', callback_data=f'edit_category_desc:{category_id}')],
        [InlineKeyboardButton(text='🔙 Назад', callback_data='back_to:categories_list')]
    ]
    return InlineKeyboardMarkup(inline_keyboard=list_btn)


def kb_edit_product(product_id: int):
    """Клавиатура для редактирования товара"""
    list_btn = [
        [InlineKeyboardButton(text='✏️ Изменить название', callback_data=f'edit_product_name:{product_id}')],
        [InlineKeyboardButton(text='💰 Изменить цену', callback_data=f'edit_product_price:{product_id}')],
        [InlineKeyboardButton(text='📁 Изменить категорию', callback_data=f'edit_product_category:{product_id}')],
        [InlineKeyboardButton(text='📝 Изменить описание', callback_data=f'edit_product_desc:{product_id}')],
        [InlineKeyboardButton(text='🔙 Назад', callback_data='back_to:products_list')]
    ]
    return InlineKeyboardMarkup(inline_keyboard=list_btn)
