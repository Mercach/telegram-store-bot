import os
import telebot
import requests

BOT_TOKEN = os.getenv("BOT_TOKEN")
NOWPAYMENTS_KEY = os.getenv("NOWPAYMENTS_KEY")

bot = telebot.TeleBot(BOT_TOKEN)

PRODUCTS = {
    "test_pdf": {
        "name": "Тестовый PDF",
        "price_usd": 1,
        "file_path": "files/test_file.pdf"
    }
}

@bot.message_handler(commands=['start', 'help'])
def start(message):
    product = PRODUCTS['test_pdf']
    markup = telebot.types.InlineKeyboardMarkup()
    button = telebot.types.InlineKeyboardButton(f"Купить {product['name']} за ${product['price_usd']}", callback_data='buy_test_pdf')
    markup.add(button)
    bot.send_message(message.chat.id, f"Привет! Вот наш тестовый товар:\n{product['name']} - ${product['price_usd']}", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == 'buy_test_pdf')
def buy(call):
    product = PRODUCTS['test_pdf']
    bot.answer_callback_query(call.id, "Создаём платёж...")
    bot.send_message(call.message.chat.id, f"Платёж принят. Файл: {product['file_path']}")

@bot.message_handler(func=lambda m: True)
def echo(message):
    bot.reply_to(message, "Ты написал: " + message.text)

if __name__ == "__main__":
    print("Бот запущен...")
    bot.polling(none_stop=True)
