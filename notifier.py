from telegram import Bot
from telegram.error import TelegramError
from config import BOT_TOKEN, CHANNEL_ID

bot = Bot(token=BOT_TOKEN)

def send_vacancy(vacancy, score):
    title = vacancy.get("title", "Без названия")
    company = vacancy.get("company", "Неизвестная компания")
    url = vacancy.get("url", "#")
    source = vacancy.get("source", "unknown")
    skills_text = vacancy.get("skills", [])
    if skills_text:
        skills_str = ", ".join(skills_text[:5])
    else:
        skills_str = "Не указаны"
    message = (
        f"🔹 *Роль:* {title}\n"
        f"🏢 *Компания:* {company}\n"
        f"🛠 *Стек:* {skills_str}\n"
        f"⭐ *Совпадение:* {score}/10\n"
        f"🔗 [Откликнуться]({url})\n"
        f"📌 *Источник:* {source}"
    )
    try:
        bot.send_message(chat_id=CHANNEL_ID, text=message, parse_mode="Markdown", disable_web_page_preview=True)
    except TelegramError as e:
        print(f"Ошибка отправки: {e}")