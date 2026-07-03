import aiosqlite
from pathlib import Path
from typing import List, Optional, Dict

DB_NAME = str(Path(__file__).resolve().parent / "eminov_bot.db")

async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                subcategory TEXT,
                name TEXT NOT NULL,
                description TEXT,
                price REAL NOT NULL,
                image_url TEXT
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                user_id INTEGER PRIMARY KEY
            )
        """)
        await db.commit()

async def add_product(category: str, subcategory: Optional[str], name: str, 
                     description: str, price: float, image_url: Optional[str] = None):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT INTO products (category, subcategory, name, description, price, image_url) VALUES (?, ?, ?, ?, ?, ?)",
            (category, subcategory, name, description, price, image_url)
        )
        await db.commit()

async def get_products_by_category(category: str, subcategory: Optional[str] = None) -> List[Dict]:
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        if subcategory:
            cursor = await db.execute(
                "SELECT * FROM products WHERE category = ? AND subcategory = ?",
                (category, subcategory)
            )
        else:
            cursor = await db.execute(
                "SELECT * FROM products WHERE category = ?",
                (category,)
            )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]

async def get_subcategories(category: str) -> List[str]:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT DISTINCT subcategory FROM products WHERE category = ? AND subcategory IS NOT NULL",
            (category,)
        )
        rows = await cursor.fetchall()
        return [row[0] for row in rows if row[0]]

async def delete_product(product_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("DELETE FROM products WHERE id = ?", (product_id,))
        await db.commit()

async def get_product_by_id(product_id: int) -> Optional[Dict]:
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM products WHERE id = ?",
            (product_id,)
        )
        row = await cursor.fetchone()
        return dict(row) if row else None

async def add_admin(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("INSERT OR IGNORE INTO admins (user_id) VALUES (?)", (user_id,))
        await db.commit()

async def is_admin(user_id: int) -> bool:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("SELECT user_id FROM admins WHERE user_id = ?", (user_id,))
        row = await cursor.fetchone()
        return row is not None
