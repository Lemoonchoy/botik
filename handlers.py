from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database import db
from keyboards import kb_menu, kb_admin_categories, kb_admin_products, kb_cancel, kb_categories_with_products, \
    kb_products_with_back, kb_users_list, kb_user_management, kb_products_lists_admin, kb_categories_lists_admin, \
    kb_edit_product, kb_edit_category
from config import config


class AdminStates(StatesGroup):
    waiting_for_category_name = State()
    waiting_for_category_description = State()
    waiting_for_product_name = State()
    waiting_for_product_price = State()
    waiting_for_product_category = State()
    waiting_for_product_description = State()
    waiting_for_edit_category_name = State()
    waiting_for_edit_category_description = State()
    waiting_for_edit_product_name = State()
    waiting_for_edit_product_price = State()
    waiting_for_edit_product_category = State()
    waiting_for_edit_product_description = State()


main_router = Router()


# ===== ДЛЯ ВСЕХ ПОЛЬЗОВАТЕЛЕЙ =====

@main_router.message(F.text == '📂 Категории')
async def react_btn_categories(message: Message):
    """ Показываем меню категорий """
    await message.answer('📂 Работа с категориями:', reply_markup=kb_categories_with_products())


@main_router.message(F.text == '🛒 Товары')
async def react_btn_products(message: Message):
    """ Показываем все товары """
    products = await db.get_products()

    if not products:
        await message.answer('🛍️ Товары пока отсутствуют')
        return

    products_text = "🛒 Все товары:\n\n"
    for product in products:
        products_text += f"📦 {product[1]}\n"
        products_text += f"💰 Цена: {product[2]}$\n"
        if product[4]:
            products_text += f"📝 {product[4]}\n"
        products_text += "─" * 20 + "\n"

    await message.answer(products_text, reply_markup=kb_products_with_back())


# ===== ДЛЯ АДМИНОВ =====

@main_router.message(F.text == '👥 Пользователи')
async def react_btn_admin_users(message: Message):
    """ Показываем меню управления пользователями """
    if message.from_user.id not in config.ADMIN_IDS:
        await message.answer("❌ У вас нет прав администратора")
        return

    await message.answer('⚙️ Управление пользователями:', reply_markup=kb_user_management())


@main_router.message(F.text == '📁 Управление категориями')
async def react_btn_admin_categories(message: Message):
    """ Показываем меню управления категориями """
    if message.from_user.id not in config.ADMIN_IDS:
        await message.answer("❌ У вас нет прав администратора")
        return

    await message.answer('⚙️ Управление категориями:', reply_markup=kb_admin_categories())


@main_router.callback_query(F.data == 'admin_list_categories')
async def react_admin_list_categories(callback: CallbackQuery):
    """ Кнопка 'Список категорий' для админа (с удалением) """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    categories = await db.get_categories()

    if not categories:
        await callback.message.answer('📭 Категории отсутствуют')
        return

    categories_text = "📂 Список категорий (для удаления):\n\n"
    for category in categories:
        categories_text += f"📁 {category[1]}\n"
        categories_text += f"🆔 ID: {category[0]}\n"
        if category[2]:
            categories_text += f"📝 {category[2]}\n"
        categories_text += "─" * 20 + "\n"

    await callback.message.answer(categories_text, reply_markup=kb_categories_lists_admin(categories))


@main_router.callback_query(F.data == 'admin_list_products')
async def react_admin_list_products(callback: CallbackQuery):
    """ Кнопка 'Список товаров' для админа (с удалением) """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    products = await db.get_products()

    if not products:
        await callback.message.answer('🛍️ Товары отсутствуют')
        return

    products_text = "🛍️ Список товаров (для удаления):\n\n"
    for product in products:
        products_text += f"📦 {product[1]}\n"
        products_text += f"🆔 ID: {product[0]}\n"
        products_text += f"💰 Цена: {product[2]}$\n"
        products_text += f"📁 Категория ID: {product[3]}\n"
        if product[4]:
            products_text += f"📝 {product[4]}\n"
        products_text += "─" * 20 + "\n"

    await callback.message.answer(products_text, reply_markup=kb_products_lists_admin(products))


@main_router.callback_query(F.data == 'admin_cancel')
async def react_admin_cancel(callback: CallbackQuery, state: FSMContext):
    """ Кнопка 'Отмена' в админке """
    await state.clear()
    is_admin = callback.from_user.id in config.ADMIN_IDS
    await callback.message.answer('❌ Действие отменено', reply_markup=kb_menu(is_admin))


# =====КНОПКА "НАЗАД" =====

@main_router.callback_query(F.data == 'back_to:menu')
async def react_btn_back(callback: CallbackQuery):
    """ Обрабатываем кнопку 'Назад' """
    is_admin = callback.from_user.id in config.ADMIN_IDS
    await callback.message.answer('Главное меню:', reply_markup=kb_menu(is_admin))


@main_router.callback_query(F.data == 'admin_add_category')
async def react_admin_add_category(callback: CallbackQuery, state: FSMContext):
    """ Кнопка 'Добавить категорию' """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    await state.set_state(AdminStates.waiting_for_category_name)
    await callback.message.answer(
        '📝 Введите название новой категории:\n'
        '⚠️ Название должно быть уникальным!',
        reply_markup=kb_cancel()
    )


@main_router.message(AdminStates.waiting_for_category_name)
async def process_category_name(message: Message, state: FSMContext):
    """ Обрабатываем введенное название категории """
    category_name = message.text.strip()

    if await db.category_exists(category_name):
        await message.answer(
            f'❌ Категория "{category_name}" уже существует!\n'
            f'Пожалуйста, введите другое название:',
            reply_markup=kb_cancel()
        )
        return

    await state.update_data(category_name=category_name)
    await state.set_state(AdminStates.waiting_for_category_description)
    await message.answer(
        '📝 Теперь введите описание категории (или отправьте "-" чтобы пропустить):',
        reply_markup=kb_cancel()
    )


@main_router.message(AdminStates.waiting_for_category_description)
async def process_category_description(message: Message, state: FSMContext):
    """ Обрабатываем введенное описание и сохраняем категорию """
    category_data = await state.get_data()
    category_name = category_data['category_name']

    description = message.text if message.text != '-' else None

    category_id = await db.add_category(category_name, description)

    await message.answer(
        f'✅ Категория "{category_name}" успешно создана! (ID: {category_id})',
        reply_markup=kb_menu(True)
    )
    await state.clear()


# ===== ДЛЯ ДОБАВЛЕНИЯ ТОВАРОВ =====

@main_router.callback_query(F.data == 'admin_add_product')
async def react_admin_add_product(callback: CallbackQuery, state: FSMContext):
    """ Кнопка 'Добавить товар' """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    await state.set_state(AdminStates.waiting_for_product_name)
    await callback.message.answer(
        '📦 Введите название товара:',
        reply_markup=kb_cancel()
    )


@main_router.message(AdminStates.waiting_for_product_name)
async def process_product_name(message: Message, state: FSMContext):
    """ Обрабатываем введенное название товара """
    await state.update_data(product_name=message.text)
    await state.set_state(AdminStates.waiting_for_product_price)
    await message.answer(
        '💰 Введите цену товара (только число, например: 1999.99):',
        reply_markup=kb_cancel()
    )


@main_router.message(AdminStates.waiting_for_product_price)
async def process_product_price(message: Message, state: FSMContext):
    """ Обрабатываем введенную цену товара """
    try:
        price = float(message.text)
        await state.update_data(product_price=price)

        categories = await db.get_categories()
        if not categories:
            await message.answer(
                '❌ Сначала создайте хотя бы одну категорию!',
                reply_markup=kb_menu(True)
            )
            await state.clear()
            return

        categories_text = "📂 Доступные категории:\n"
        for category in categories:
            categories_text += f"• {category[1]} (ID: {category[0]})\n"

        await state.set_state(AdminStates.waiting_for_product_category)
        await message.answer(
            f'{categories_text}\n📝 Введите ID категории для товара:',
            reply_markup=kb_cancel()
        )

    except ValueError:
        await message.answer('❌ Введите корректную цену (число):')


@main_router.message(AdminStates.waiting_for_product_category)
async def process_product_category(message: Message, state: FSMContext):
    """ Обрабатываем введенную категорию товара """
    try:
        category_id = int(message.text)

        category = await db.get_category(category_id)
        if not category:
            await message.answer('❌ Категория с таким ID не найдена! Попробуйте снова:')
            return

        await state.update_data(product_category_id=category_id)
        await state.set_state(AdminStates.waiting_for_product_description)
        await message.answer(
            '📝 Введите описание товара (или отправьте "-" чтобы пропустить):',
            reply_markup=kb_cancel()
        )

    except ValueError:
        await message.answer('❌ Введите корректный ID категории (число):')


@main_router.message(AdminStates.waiting_for_product_description)
async def process_product_description(message: Message, state: FSMContext):
    """ Обрабатываем введенное описание и сохраняем товар """
    product_data = await state.get_data()

    description = message.text if message.text != '-' else None

    product_id = await db.add_product(
        name=product_data['product_name'],
        price=product_data['product_price'],
        category_id=product_data['product_category_id'],
        description=description
    )

    await message.answer(
        f'✅ Товар "{product_data["product_name"]}" успешно создан! (ID: {product_id})',
        reply_markup=kb_menu(True)
    )
    await state.clear()


@main_router.callback_query(F.data == 'admin_view_products_by_categories')
async def react_admin_view_products_by_categories(callback: CallbackQuery):
    """ Показываем товары по категориям для админа """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    products = await db.get_products()
    categories = await db.get_categories()

    if not products:
        await callback.message.answer('🛍️ Товары отсутствуют')
        return

    category_dict = {}
    for category in categories:
        category_dict[category[0]] = category[1]

    categories_dict = {}
    for product in products:
        category_id = product[3]
        category_name = category_dict.get(category_id, 'Без категории')

        if category_name not in categories_dict:
            categories_dict[category_name] = []
        categories_dict[category_name].append(product)

    products_text = "🛍️ Товары по категориям:\n\n"

    for category_name, category_products in categories_dict.items():
        products_text += f"📂 {category_name}:\n"
        for product in category_products:
            products_text += f"  📦 {product[1]}\n"
            products_text += f"  💰 {product[2]}$ | 🆔 {product[0]}\n"
            if product[4]:
                products_text += f"  📝 {product[4]}\n"
            products_text += "  ─" * 10 + "\n"
        products_text += "\n"

    await callback.message.answer(products_text)


# ===== ДЛЯ ПОЛЬЗОВАТЕЛЕЙ (INLINE) =====

@main_router.callback_query(F.data == 'user_view_products_by_categories')
async def react_user_view_products_by_categories(callback: CallbackQuery):
    """ Показываем товары по категориям для пользователя """
    products = await db.get_products()
    categories = await db.get_categories()

    if not products:
        await callback.message.answer('🛍️ Товары отсутствуют')
        return

    category_dict = {}
    for category in categories:
        category_dict[category[0]] = category[1]

    categories_dict = {}
    for product in products:
        category_id = product[3]
        category_name = category_dict.get(category_id, 'Без категории')

        if category_name not in categories_dict:
            categories_dict[category_name] = []
        categories_dict[category_name].append(product)

    products_text = "🛍️ Товары по категориям:\n\n"

    for category_name, category_products in categories_dict.items():
        products_text += f"📂 {category_name}:\n"
        for product in category_products:
            products_text += f"  📦 {product[1]}\n"
            products_text += f"  💰 {product[2]}$\n"
            if product[4]:  # description
                products_text += f"  📝 {product[4]}\n"
            products_text += "  ─" * 10 + "\n"
        products_text += "\n"

    await callback.message.answer(products_text, reply_markup=kb_products_with_back())


@main_router.callback_query(F.data == 'user_view_categories')
async def react_user_view_categories(callback: CallbackQuery):
    """ Показываем категории для пользователя """
    categories = await db.get_categories()

    if not categories:
        await callback.message.answer('📭 Категории пока отсутствуют')
        return

    categories_text = "📂 Список категорий:\n\n"
    for category in categories:
        categories_text += f"📁 {category[1]}\n"
        if category[2]:
            categories_text += f"📝 {category[2]}\n"
        categories_text += "─" * 20 + "\n"

    await callback.message.answer(categories_text, reply_markup=kb_products_with_back())


@main_router.callback_query(F.data == 'admin_list_users')
async def react_admin_list_users(callback: CallbackQuery):
    """ Показываем список пользователей с возможностью удаления """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    users = await db.get_all_users()

    if not users:
        await callback.message.answer('👥 Пользователи не найдены')
        return

    users_text = "👥 Список пользователей (для удаления):\n\n"
    for user in users:
        users_text += f"🆔 ID: {user[0]}\n"
        users_text += f"👤 Username: @{user[1] or 'не указан'}\n"
        users_text += f"🔰 Роль: {'👑 Админ' if user[2] else '👤 Пользователь'}\n"
        users_text += "─" * 20 + "\n"

    await callback.message.answer(users_text, reply_markup=kb_users_list(users))


@main_router.callback_query(F.data == 'back_to:user_management')
async def react_back_to_user_management(callback: CallbackQuery):
    """ Возврат к управлению пользователями """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    await callback.message.answer('⚙️ Управление пользователями:', reply_markup=kb_user_management())


@main_router.callback_query(F.data.startswith('delete_user:'))
async def react_delete_user(callback: CallbackQuery):
    """ Удаляем пользователя """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    user_id = int(callback.data.split(':')[1])

    if user_id == callback.from_user.id:
        await callback.answer("❌ Нельзя удалить самого себя!")
        return

    users = await db.get_all_users()
    target_user = next((u for u in users if u[0] == user_id), None)
    if target_user and target_user[2]:  # если пользователь админ
        await callback.answer("❌ Нельзя удалить администратора!")
        return

    await db.delete_user(user_id)
    await callback.answer("✅ Пользователь удален!")

    await react_admin_list_users(callback)


# ===== УДАЛЕНИЕ КАТЕГОРИЙ И ТОВАРОВ =====

@main_router.callback_query(F.data.startswith('delete_category:'))
async def react_delete_category(callback: CallbackQuery):
    """ Удаляем категорию """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    category_id = int(callback.data.split(':')[1])

    await db.delete_category(category_id)
    await callback.answer("✅ Категория удалена!")

    categories = await db.get_categories()

    if not categories:
        await callback.message.answer('📭 Категории отсутствуют')
        return

    categories_text = "📂 Список категорий (для удаления):\n\n"
    for category in categories:
        categories_text += f"📁 {category[1]}\n"
        categories_text += f"🆔 ID: {category[0]}\n"
        if category[2]:
            categories_text += f"📝 {category[2]}\n"
        categories_text += "─" * 20 + "\n"

    await callback.message.answer(categories_text, reply_markup=kb_categories_lists_admin(categories))


@main_router.callback_query(F.data.startswith('delete_product:'))
async def react_delete_product(callback: CallbackQuery):
    """ Удаляем товар """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    product_id = int(callback.data.split(':')[1])

    await db.delete_product(product_id)
    await callback.answer("✅ Товар удален!")

    products = await db.get_products()

    if not products:
        await callback.message.answer('🛍️ Товары отсутствуют')
        return

    products_text = "🛍️ Список товаров (для удаления):\n\n"
    for product in products:
        products_text += f"📦 {product[1]}\n"
        products_text += f"🆔 ID: {product[0]}\n"
        products_text += f"💰 Цена: {product[2]}$\n"
        products_text += f"📁 Категория ID: {product[3]}\n"
        if product[4]:
            products_text += f"📝 {product[4]}\n"
        products_text += "─" * 20 + "\n"

    await callback.message.answer(products_text, reply_markup=kb_products_lists_admin(products))


@main_router.callback_query(F.data == 'back_to:category_management')
async def react_back_to_category_management(callback: CallbackQuery):
    """ Возврат к управлению категориями """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    await callback.message.answer('⚙️ Управление категориями:', reply_markup=kb_admin_categories())


@main_router.callback_query(F.data == 'back_to:product_management')
async def react_back_to_product_management(callback: CallbackQuery):
    """ Возврат к управлению товарами """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    await callback.message.answer('⚙️ Управление товарами:', reply_markup=kb_admin_products())


@main_router.message(F.text == '🛍️ Управление товарами')
async def react_btn_admin_products(message: Message):
    """ Показываем меню управления товарами """
    if message.from_user.id not in config.ADMIN_IDS:
        await message.answer("❌ У вас нет прав администратора")
        return

    await message.answer('⚙️ Управление товарами:', reply_markup=kb_admin_products())


# ===== РЕДАКТИРОВАНИЕ КАТЕГОРИЙ =====

@main_router.callback_query(F.data.startswith('edit_category:'))
async def react_edit_category(callback: CallbackQuery):
    """ Меню редактирования категории """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    category_id = int(callback.data.split(':')[1])
    category = await db.get_category(category_id)

    if not category:
        await callback.answer("❌ Категория не найдена")
        return

    category_text = f"📂 Редактирование категории:\n\n"
    category_text += f"📁 Название: {category[1]}\n"
    category_text += f"📝 Описание: {category[2] or 'Отсутствует'}\n"
    category_text += f"🆔 ID: {category[0]}\n"

    await callback.message.answer(category_text, reply_markup=kb_edit_category(category_id))


@main_router.callback_query(F.data.startswith('edit_category_name:'))
async def react_edit_category_name(callback: CallbackQuery, state: FSMContext):
    """ Редактирование названия категории """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    category_id = int(callback.data.split(':')[1])

    await state.update_data(edit_category_id=category_id)
    await state.set_state(AdminStates.waiting_for_edit_category_name)
    await callback.message.answer(
        '✏️ Введите новое название категории:',
        reply_markup=kb_cancel()
    )


@main_router.message(AdminStates.waiting_for_edit_category_name)
async def process_edit_category_name(message: Message, state: FSMContext):
    """ Обрабатываем новое название категории """
    data = await state.get_data()
    category_id = data['edit_category_id']
    new_name = message.text.strip()

    if await db.category_exists_except(new_name, category_id):
        await message.answer(
            f'❌ Категория "{new_name}" уже существует!\n'
            f'Пожалуйста, введите другое название:',
            reply_markup=kb_cancel()
        )
        return

    category = await db.get_category(category_id)
    current_description = category[2] if category else None

    await db.update_category(category_id, new_name, current_description)

    await message.answer(
        f'✅ Название категории изменено на "{new_name}"!',
        reply_markup=kb_menu(True)
    )
    await state.clear()


@main_router.callback_query(F.data.startswith('edit_category_desc:'))
async def react_edit_category_desc(callback: CallbackQuery, state: FSMContext):
    """ Редактирование описания категории """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    category_id = int(callback.data.split(':')[1])

    await state.update_data(edit_category_id=category_id)
    await state.set_state(AdminStates.waiting_for_edit_category_description)
    await callback.message.answer(
        '📝 Введите новое описание категории (или отправьте "-" чтобы удалить описание):',
        reply_markup=kb_cancel()
    )


@main_router.message(AdminStates.waiting_for_edit_category_description)
async def process_edit_category_description(message: Message, state: FSMContext):
    """ Обрабатываем новое описание категории """
    data = await state.get_data()
    category_id = data['edit_category_id']

    new_description = message.text if message.text != '-' else None

    category = await db.get_category(category_id)
    current_name = category[1] if category else ""

    await db.update_category(category_id, current_name, new_description)

    await message.answer(
        f'✅ Описание категории обновлено!',
        reply_markup=kb_menu(True)
    )
    await state.clear()


# ===== РЕДАКТИРОВАНИЕ ТОВАРОВ =====

@main_router.callback_query(F.data.startswith('edit_product:'))
async def react_edit_product(callback: CallbackQuery):
    """ Меню редактирования товара """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    product_id = int(callback.data.split(':')[1])
    products = await db.get_products()
    product = next((p for p in products if p[0] == product_id), None)

    if not product:
        await callback.answer("❌ Товар не найден")
        return

    product_text = f"🛍️ Редактирование товара:\n\n"
    product_text += f"📦 Название: {product[1]}\n"
    product_text += f"💰 Цена: {product[2]}$\n"
    product_text += f"📁 Категория ID: {product[3]}\n"
    product_text += f"📝 Описание: {product[4] or 'Отсутствует'}\n"
    product_text += f"🆔 ID: {product[0]}\n"

    await callback.message.answer(product_text, reply_markup=kb_edit_product(product_id))


@main_router.callback_query(F.data.startswith('edit_product_name:'))
async def react_edit_product_name(callback: CallbackQuery, state: FSMContext):
    """ Редактирование названия товара """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    product_id = int(callback.data.split(':')[1])

    await state.update_data(edit_product_id=product_id)
    await state.set_state(AdminStates.waiting_for_edit_product_name)
    await callback.message.answer(
        '✏️ Введите новое название товара:',
        reply_markup=kb_cancel()
    )


@main_router.message(AdminStates.waiting_for_edit_product_name)
async def process_edit_product_name(message: Message, state: FSMContext):
    """ Обрабатываем новое название товара """
    data = await state.get_data()
    product_id = data['edit_product_id']
    new_name = message.text.strip()

    products = await db.get_products()
    product = next((p for p in products if p[0] == product_id), None)

    if not product:
        await message.answer("❌ Товар не найден")
        await state.clear()
        return

    await db.update_product(
        product_id,
        new_name,
        product[2],
        product[3],
        product[4]
    )

    await message.answer(
        f'✅ Название товара изменено на "{new_name}"!',
        reply_markup=kb_menu(True)
    )
    await state.clear()


@main_router.callback_query(F.data.startswith('edit_product_price:'))
async def react_edit_product_price(callback: CallbackQuery, state: FSMContext):
    """ Редактирование цены товара """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    product_id = int(callback.data.split(':')[1])

    await state.update_data(edit_product_id=product_id)
    await state.set_state(AdminStates.waiting_for_edit_product_price)
    await callback.message.answer(
        '💰 Введите новую цену товара:',
        reply_markup=kb_cancel()
    )


@main_router.message(AdminStates.waiting_for_edit_product_price)
async def process_edit_product_price(message: Message, state: FSMContext):
    """ Обрабатываем новую цену товара """
    try:
        data = await state.get_data()
        product_id = data['edit_product_id']
        new_price = float(message.text)

        products = await db.get_products()
        product = next((p for p in products if p[0] == product_id), None)

        if not product:
            await message.answer("❌ Товар не найден")
            await state.clear()
            return

        await db.update_product(
            product_id,
            product[1],
            new_price,
            product[3],
            product[4]
        )

        await message.answer(
            f'✅ Цена товара изменена на {new_price}$!',
            reply_markup=kb_menu(True)
        )
        await state.clear()

    except ValueError:
        await message.answer('❌ Введите корректную цену (число):')


@main_router.callback_query(F.data.startswith('edit_product_category:'))
async def react_edit_product_category(callback: CallbackQuery, state: FSMContext):
    """ Редактирование категории товара """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    product_id = int(callback.data.split(':')[1])

    categories = await db.get_categories()
    if not categories:
        await callback.message.answer('❌ Сначала создайте хотя бы одну категорию!')
        return

    categories_text = "📂 Доступные категории:\n"
    for category in categories:
        categories_text += f"• {category[1]} (ID: {category[0]})\n"

    await state.update_data(edit_product_id=product_id)
    await state.set_state(AdminStates.waiting_for_edit_product_category)
    await callback.message.answer(
        f'{categories_text}\n📝 Введите ID новой категории для товара:',
        reply_markup=kb_cancel()
    )


@main_router.message(AdminStates.waiting_for_edit_product_category)
async def process_edit_product_category(message: Message, state: FSMContext):
    """ Обрабатываем новую категорию товара """
    try:
        data = await state.get_data()
        product_id = data['edit_product_id']
        new_category_id = int(message.text)

        category = await db.get_category(new_category_id)
        if not category:
            await message.answer('❌ Категория с таким ID не найдена! Попробуйте снова:')
            return

        products = await db.get_products()
        product = next((p for p in products if p[0] == product_id), None)

        if not product:
            await message.answer("❌ Товар не найден")
            await state.clear()
            return

        # Обновляем товар
        await db.update_product(
            product_id,
            product[1],
            product[2],
            new_category_id,
            product[4]
        )

        await message.answer(
            f'✅ Категория товара изменена на "{category[1]}"!',
            reply_markup=kb_menu(True)
        )
        await state.clear()

    except ValueError:
        await message.answer('❌ Введите корректный ID категории (число):')


@main_router.callback_query(F.data.startswith('edit_product_desc:'))
async def react_edit_product_desc(callback: CallbackQuery, state: FSMContext):
    """ Редактирование описания товара """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    product_id = int(callback.data.split(':')[1])

    await state.update_data(edit_product_id=product_id)
    await state.set_state(AdminStates.waiting_for_edit_product_description)
    await callback.message.answer(
        '📝 Введите новое описание товара (или отправьте "-" чтобы удалить описание):',
        reply_markup=kb_cancel()
    )


@main_router.message(AdminStates.waiting_for_edit_product_description)
async def process_edit_product_description(message: Message, state: FSMContext):
    """ Обрабатываем новое описание товара """
    data = await state.get_data()
    product_id = data['edit_product_id']

    new_description = message.text if message.text != '-' else None

    products = await db.get_products()
    product = next((p for p in products if p[0] == product_id), None)

    if not product:
        await message.answer("❌ Товар не найден")
        await state.clear()
        return

    await db.update_product(
        product_id,
        product[1],
        product[2],
        product[3],
        new_description
    )

    await message.answer(
        f'✅ Описание товара обновлено!',
        reply_markup=kb_menu(True)
    )
    await state.clear()


@main_router.callback_query(F.data == 'back_to:categories_list')
async def react_back_to_categories_list(callback: CallbackQuery):
    """ Возврат к списку категорий """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    await react_admin_list_categories(callback)


@main_router.callback_query(F.data == 'back_to:products_list')
async def react_back_to_products_list(callback: CallbackQuery):
    """ Возврат к списку товаров """
    if callback.from_user.id not in config.ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return

    await react_admin_list_products(callback)
