import httpx
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

TOKEN = "9126098049:AAFLz2HCyzGgwe_K7Pp_Bkd78FhLZD8_pnQ"

# Ba'zi shaharlarning o'zbekcha nomlari -> qidiruv uchun inglizcha nomi
SHAHARLAR = {
    "toshkent": "Tashkent",
    "samarqand": "Samarkand",
    "buxoro": "Bukhara",
    "andijon": "Andijan",
    "farg'ona": "Fergana",
    "xiva": "Khiva",
    "qarshi": "Karshi",
    "jizzax": "Jizzakh",
}


async def obhavo_ol(shahar: str) -> str:
    qidiruv = SHAHARLAR.get(shahar.lower(), shahar)

    async with httpx.AsyncClient(timeout=10) as client:
        # 1) Shahar koordinatalarini topamiz
        javob = await client.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": qidiruv, "count": 1},
        )
        javob.raise_for_status()
        natija = javob.json().get("results")
        if not natija:
            return "Bunday shahar topilmadi. Nomini inglizcha yozib ko'ring."
        joy = natija[0]

        # 2) Shu joyning hozirgi obu-havosini olamiz
        javob = await client.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": joy["latitude"],
                "longitude": joy["longitude"],
                "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
            },
        )
        javob.raise_for_status()
        havo = javob.json()["current"]

    return (
        f"📍 {joy['name']}, {joy.get('country', '')}\n"
        f"🌡 Harorat: {havo['temperature_2m']}°C\n"
        f"💧 Namlik: {havo['relative_humidity_2m']}%\n"
        f"💨 Shamol: {havo['wind_speed_10m']} km/soat"
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Salom! Shahar nomini yozing, obu-havosini aytaman. Masalan: Toshkent"
    )


async def xabar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        matn = await obhavo_ol(update.message.text.strip())
    except httpx.HTTPError:
        matn = "Obu-havo xizmatiga ulanib bo'lmadi. Keyinroq urinib ko'ring."
    await update.message.reply_text(matn)


def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, xabar))
    print("Bot ishga tushdi...")
    app.run_polling()


if __name__ == "__main__":
    main()
