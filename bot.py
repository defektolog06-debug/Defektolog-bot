import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

# Token BotFather'dan olinadi va muhit o'zgaruvchisida saqlanadi (kod ichiga yozmang!)
TOKEN = os.getenv("BOT_TOKEN")

dp = Dispatcher()

# ---------- Ma'lumotlar: shu yerni o'zingiz to'ldirasiz ----------
MASHQLAR = {
    "a1": [
        "Rasmli kitobdagi 5 ta narsani birga nomlang. Bola takrorlasin.",
        "Oddiy qo'shiq kuylang va bola bilan birga qo'l harakatlarini qiling.",
    ],
    "a2": [
        "«Nima yo'q bo'lib qoldi?» o'yini: stolga 4 ta o'yinchoq qo'ying, bittasini yashiring.",
        "Bola bilan 3 so'zdan iborat gap tuzing: «Mushuk sut ichadi».",
    ],
    "a3": [
        "3 ta so'zdan bitta gap tuzdiring: «bola, to'p, bog'».",
        "So'zning birinchi tovushini topish o'yini: «Olma» — qaysi tovush bilan boshlanadi?",
    ],
}
YOSH_NOMI = {"a1": "1–3 yosh", "a2": "3–5 yosh", "a3": "5–7 yosh"}
OGOHLANTIRISH = (
    "Bu bot tashxis qo'ymaydi va mutaxassis o'rnini bosmaydi. "
    "Xavotir bo'lsa, defektolog yoki logopedga ko'rining."
)
# ------------------------------------------------------------------


def yosh_tugmalari() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=nom, callback_data=f"yosh:{kod}")]
            for kod, nom in YOSH_NOMI.items()
        ]
    )


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Salom! Men defektolog yordamchi botman.\nBolangiz necha yoshda?",
        reply_markup=yosh_tugmalari(),
    )


@dp.callback_query(F.data.startswith("yosh:"))
async def yosh_tanlandi(call: CallbackQuery):
    kod = call.data.split(":")[1]
    tugma = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Mashq ko'rsat", callback_data=f"mashq:{kod}:0")],
            [InlineKeyboardButton(text="Boshqa yosh", callback_data="boshqa")],
        ]
    )
    await call.message.answer(f"Tanlandi: {YOSH_NOMI[kod]}", reply_markup=tugma)
    await call.answer()


@dp.callback_query(F.data.startswith("mashq:"))
async def mashq(call: CallbackQuery):
    _, kod, i = call.data.split(":")
    royxat = MASHQLAR[kod]
    i = int(i) % len(royxat)
    keyingi = (i + 1) % len(royxat)
    tugma = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Keyingi mashq", callback_data=f"mashq:{kod}:{keyingi}")]]
    )
    await call.message.answer(f"Mashq:\n{royxat[i]}", reply_markup=tugma)
    await call.answer()


@dp.callback_query(F.data == "boshqa")
async def boshqa(call: CallbackQuery):
    await call.message.answer("Bolangiz necha yoshda?", reply_markup=yosh_tugmalari())
    await call.answer()


@dp.message(Command("help"))
async def yordam(message: Message):
    await message.answer("/start — boshlash\n/maslahat — mutaxassisga qachon borish kerak\n/help — yordam")


@dp.message(Command("maslahat"))
async def maslahat(message: Message):
    await message.answer(
        "Mutaxassisga ko'rinish tavsiya etiladi, agar:\n"
        "- 2 yoshda bola so'z aytmasa\n"
        "- 3 yoshda gap tuzmasa\n"
        "- nutqi atrofdagilarga tushunarsiz bo'lsa\n\n" + OGOHLANTIRISH
    )


async def main():
    if not TOKEN:
        raise SystemExit("BOT_TOKEN topilmadi. Avval tokenni o'rnating (README.txt ga qarang).")
    logging.basicConfig(level=logging.INFO)
    bot = Bot(TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
