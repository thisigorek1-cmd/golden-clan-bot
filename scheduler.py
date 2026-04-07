import asyncio
from datetime import datetime
import pytz
import database
from config import ADMINS

KYIV = pytz.timezone("Europe/Kyiv")

async def daily_reset(bot):

    while True:
        now = datetime.now(KYIV)

        # ждём до 00:00
        if now.hour == 0 and now.minute == 0:

            async with database.pool.acquire() as conn:
                winner = await conn.fetchrow("""
                    SELECT user_id, points
                    FROM luck
                    WHERE date=CURRENT_DATE
                    ORDER BY points DESC
                    LIMIT 1
                """)

            if winner:
                uid = winner["user_id"]
                pts = winner["points"]

                for admin in ADMINS:
                    await bot.send_message(
                        admin,
                        f"🏆 Победитель дня:\n\n"
                        f"<a href='tg://user?id={uid}'>Игрок</a>\n"
                        f"Баллы: {pts}",
                        parse_mode="HTML"
                    )

            # чистка старого (не обязательно)
            async with database.pool.acquire() as conn:
                await conn.execute(
                    "DELETE FROM luck WHERE date < CURRENT_DATE"
                )

            await asyncio.sleep(60)

        await asyncio.sleep(10)