import aiosqlite
from config import config


class Database:
    def __init__(self):
        self.db_path = config.DATABASE_URL

    async def create_tables(self):
        async with aiosqlite.connect(self.db_path) as connection:
            await connection.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY,
                    username TEXT,
                    is_admin BOOLEAN DEFAULT FALSE
                )
            ''')

            await connection.execute('''
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT
                )
            ''')

            await connection.execute('''
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    price REAL NOT NULL,
                    category_id INTEGER,
                    description TEXT,
                    image TEXT,
                    FOREIGN KEY (category_id) REFERENCES categories (id)
                )
            ''')

            await connection.commit()

    async def add_user(self, user_id: int, username: str, is_admin: bool = False):
        async with aiosqlite.connect(self.db_path) as connection:
            await connection.execute(
                'INSERT OR REPLACE INTO users (id, username, is_admin) VALUES (?, ?, ?)',
                (user_id, username, is_admin)
            )
            await connection.commit()

    async def get_categories(self):
        async with aiosqlite.connect(self.db_path) as connection:
            async with connection.execute('SELECT * FROM categories') as cursor:
                return await cursor.fetchall()

    async def get_products(self, category_id: int = None):
        async with aiosqlite.connect(self.db_path) as connection:
            if category_id:
                async with connection.execute('SELECT * FROM products WHERE category_id = ?', (category_id,)) as cursor:
                    return await cursor.fetchall()
            else:
                async with connection.execute('SELECT * FROM products') as cursor:
                    return await cursor.fetchall()

    async def get_all_users(self):
        async with aiosqlite.connect(self.db_path) as connection:
            async with connection.execute('SELECT * FROM users') as cursor:
                return await cursor.fetchall()

    async def add_category(self, name: str, description: str = None):
        async with aiosqlite.connect(self.db_path) as connection:
            cursor = await connection.execute(
                'INSERT INTO categories (name, description) VALUES (?, ?)',
                (name, description)
            )
            await connection.commit()
            return cursor.lastrowid

    async def add_product(self, name: str, price: float, category_id: int, description: str = None):
        async with aiosqlite.connect(self.db_path) as connection:
            cursor = await connection.execute(
                'INSERT INTO products (name, price, category_id, description) VALUES (?, ?, ?, ?)',
                (name, price, category_id, description)
            )
            await connection.commit()
            return cursor.lastrowid

    async def get_category(self, category_id: int):
        async with aiosqlite.connect(self.db_path) as connection:
            async with connection.execute('SELECT * FROM categories WHERE id = ?', (category_id,)) as cursor:
                return await cursor.fetchone()

    async def delete_user(self, user_id: int):
        """Удаляем пользователя по ID"""
        async with aiosqlite.connect(self.db_path) as connection:
            await connection.execute('DELETE FROM users WHERE id = ?', (user_id,))
            await connection.commit()
            return True

    async def delete_category(self, category_id: int):
        """Удаляем категорию по ID"""
        async with aiosqlite.connect(self.db_path) as connection:
            await connection.execute('DELETE FROM categories WHERE id = ?', (category_id,))
            await connection.commit()
            return True

    async def delete_product(self, product_id: int):
        """Удаляем товар по ID"""
        async with aiosqlite.connect(self.db_path) as connection:
            await connection.execute('DELETE FROM products WHERE id = ?', (product_id,))
            await connection.commit()
            return True

    async def category_exists(self, name: str):
        """Проверяем, существует ли категория с таким названием"""
        async with aiosqlite.connect(self.db_path) as connection:
            async with connection.execute(
                    'SELECT id FROM categories WHERE LOWER(name) = LOWER(?)',
                    (name,)
            ) as cursor:
                result = await cursor.fetchone()
                return result is not None

    async def update_category(self, category_id: int, name: str, description: str = None):
        """Обновляем категорию"""
        async with aiosqlite.connect(self.db_path) as connection:
            await connection.execute(
                'UPDATE categories SET name = ?, description = ? WHERE id = ?',
                (name, description, category_id)
            )
            await connection.commit()
            return True

    async def update_product(self, product_id: int, name: str, price: float, category_id: int, description: str = None):
        """Обновляем товар"""
        async with aiosqlite.connect(self.db_path) as connection:
            await connection.execute(
                'UPDATE products SET name = ?, price = ?, category_id = ?, description = ? WHERE id = ?',
                (name, price, category_id, description, product_id)
            )
            await connection.commit()
            return True

    async def category_exists_except(self, name: str, exclude_id: int):
        """Проверяем существование категории, исключая определенный ID"""
        async with aiosqlite.connect(self.db_path) as connection:
            async with connection.execute(
                'SELECT id FROM categories WHERE LOWER(name) = LOWER(?) AND id != ?',
                (name, exclude_id)
            ) as cursor:
                result = await cursor.fetchone()
                return result is not None


db = Database()
