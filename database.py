import asyncpg
from config import *

pool = None

# 🔌 ПОДКЛЮЧЕНИЕ
async def connect():
    global pool

    pool = await asyncpg.create_pool(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME
    )

    async with pool.acquire() as conn:

        # 👤 ПОЛЬЗОВАТЕЛИ
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id BIGINT PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                created_at TIMESTAMP DEFAULT NOW()
            )
        """)

        # 🚫 БАНЫ
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS bans (
                user_id BIGINT PRIMARY KEY,
                created_at TIMESTAMP DEFAULT NOW()
            )
        """)

        await conn.execute("""
            CREATE TABLE IF NOT EXISTS chats (
                chat_id BIGINT PRIMARY KEY,
                title TEXT
            )
        """)

        await conn.execute("""
            CREATE TABLE IF NOT EXISTS luck (
                user_id BIGINT,
                points INT DEFAULT 0,
                date DATE DEFAULT CURRENT_DATE,
                last_play TIMESTAMP,
                PRIMARY KEY (user_id, date)
            )
            """)

    print("✅ Database connected")

# ➕ ДОБАВИТЬ ПОЛЬЗОВАТЕЛЯ
async def add_user(user_id, username, first_name):
    async with pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO users (user_id, username, first_name)
            VALUES ($1, $2, $3)
            ON CONFLICT (user_id) DO NOTHING
        """, user_id, username, first_name)

# 🚫 БАН
async def ban_user(user_id):
    async with pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO bans (user_id)
            VALUES ($1)
            ON CONFLICT (user_id) DO NOTHING
        """, user_id)

# ✅ РАЗБАН
async def unban_user(user_id):
    async with pool.acquire() as conn:
        await conn.execute(
            "DELETE FROM bans WHERE user_id=$1",
            user_id
        )

# 🔍 ПРОВЕРКА БАНА
async def is_banned(user_id):
    async with pool.acquire() as conn:
        result = await conn.fetchrow(
            "SELECT 1 FROM bans WHERE user_id=$1",
            user_id
        )
        return bool(result)

async def add_chat(chat_id, title):
    async with pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO chats (chat_id, title)
            VALUES ($1, $2)
            ON CONFLICT (chat_id) DO NOTHING
        """, chat_id, title)

from datetime import datetime

# ⏳ ПРОВЕРКА КУЛДАУНА
from datetime import datetime

COOLDOWN = 3600  # 1 час

async def get_remaining_time(user_id):
    async with pool.acquire() as conn:
        last = await conn.fetchval("""
            SELECT last_play FROM luck
            WHERE user_id=$1 AND date=CURRENT_DATE
        """, user_id)

    if not last:
        return 0

    now = datetime.utcnow()
    diff = (now - last).total_seconds()

    if diff >= COOLDOWN:
        return 0

    return int(COOLDOWN - diff)

# 🕒 ОБНОВИТЬ ВРЕМЯ ИГРЫ
async def update_last_play(user_id):
    async with pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO luck (user_id, date, last_play)
            VALUES ($1, CURRENT_DATE, NOW())
            ON CONFLICT (user_id, date)
            DO UPDATE SET last_play = NOW()
        """, user_id)

# ➕ ДОБАВИТЬ БАЛЛЫ (ЗА СЕГОДНЯ)
async def add_luck_points(user_id, points):
    async with pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO luck (user_id, date, points)
            VALUES ($1, CURRENT_DATE, $2)
            ON CONFLICT (user_id, date)
            DO UPDATE SET points = luck.points + $2
        """, user_id, points)

# 📊 ПОЛУЧИТЬ БАЛЛЫ
async def get_luck_points(user_id):
    async with pool.acquire() as conn:
        return await conn.fetchval("""
            SELECT points FROM luck
            WHERE user_id=$1 AND date=CURRENT_DATE
        """, user_id)

# 🏆 ТОП
async def get_luck_top():
    async with pool.acquire() as conn:
        return await conn.fetch("""
            SELECT user_id, points
            FROM luck
            WHERE date=CURRENT_DATE
            ORDER BY points DESC
            LIMIT 10
        """)