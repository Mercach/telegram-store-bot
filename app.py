import os
import hmac
import hashlib
from flask import Flask, request
from telegram import Bot, Update
from telegram.ext import Application, CommandHandler, ContextTypes
import threading

# ==========================
# 🔑 Переменные окружения
# ==========================
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
YOOMONEY_WALLET = os.getenv("YOOMONEY_WALLET")
YOOMONEY_SECRET = os.getenv("YOOMONEY_SECRET")  # задаёшь сам в настройках приложения ЮMoney

bot = Bot(BOT_TOKEN)
app = Flask(__name__)

# ==========================
# 📌 Команда /buy
# ==========================
async def buy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    amount = 100  # цена в рублях (меняй на свою)

    # Генерация ссылки на оплату
    pay_url = (
        f"https://yoomoney.ru/quickpay/confirm.xml?"
        f"receiver={YOOMONEY_WALLET}&quickpay-form=shop&targets=Оплата+доступа"
        f"&paymentType=SB&sum={amount}&label={user_id}"
    )

    await update.message.reply_text(
        f"💳 Для оплаты перейди по ссылке:\n{pay_url}\n\n"
        "После подтверждения ЮMoney я сразу пришлю доступ ✅"
    )

# ==========================
# 📩 Обработка уведомлений от ЮMoney
# ==========================
@app.route("/notify", methods=["POST"])
def notify():
    data = request.form.to_dict()

    # Проверка подписи SHA1
    string = "&".join([f"{k}={data[k]}" for k in sorted(data.keys()) if k != "sha1_hash"])
    signature = hmac.new(YOOMONEY_SECRET.encode(), string.encode(), hashlib.sha1).hexdigest()

    if signature == data.get("sha1_hash"):
        user_id = data.get("label")
        if user_id:
            bot.send_message(chat_id=user_id, text="✅ Оплата подтверждена! Вот твой доступ 🎉")
        return "OK"
    else:
        return "Invalid signature", 400

# ==========================
# 🚀 Запуск
# ==========================
def main():
    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("buy", buy))

    # Запускаем Telegram-бота в отдельном потоке
    threading.Thread(target=application.run_polling, daemon=True).start()

    # Запускаем Flask (Railway будет слушать этот сервер)
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)))

if __name__ == "__main__":
    main()
