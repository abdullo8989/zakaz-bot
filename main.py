from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    ContextTypes, filters, ConversationHandler
)

import os

TOKEN = os.getenv("TOKEN")  # server uchun (yoki oddiy TOKEN yozsa ham bo‘ladi)
ADMIN_ID = 5790626252  # o‘zingni ID

# states
(
    OGIRLIK, BOYI, UZUNLIK, RANG, SONI,
    FAMILIYA, JINSI, FASON, TELEFON, MANZIL
) = range(10)

# START
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📦 Barsovka zakazini boshlaymiz.\nOg‘irlikni kiriting (kg):")
    return OGIRLIK

# 1
async def ogirlik(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['ogirlik'] = update.message.text
    await update.message.reply_text("Bo‘yini kiriting:")
    return BOYI

# 2
async def boyi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['boyi'] = update.message.text
    await update.message.reply_text("Uzunligini kiriting:")
    return UZUNLIK

# 3
async def uzunlik(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['uzunlik'] = update.message.text
    await update.message.reply_text("Rangini kiriting:")
    return RANG

# 4
async def rang(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['rang'] = update.message.text
    await update.message.reply_text("Soni (nechta?):")
    return SONI

# 5
async def soni(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['soni'] = update.message.text
    await update.message.reply_text("Familiyangizni kiriting:")
    return FAMILIYA

# 6
async def familiya(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['familiya'] = update.message.text

    keyboard = [["Erkak", "Ayol"]]
    await update.message.reply_text(
        "Jinsingizni tanlang:",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    return JINSI

# 7
async def jinsi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['jinsi'] = update.message.text
    await update.message.reply_text("Fason nomini kiriting:")
    return FASON

# 8
async def fason(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['fason'] = update.message.text

    button = [[KeyboardButton("📞 Telefon yuborish", request_contact=True)]]
    await update.message.reply_text(
        "Telefon raqamingizni yuboring:",
        reply_markup=ReplyKeyboardMarkup(button, resize_keyboard=True)
    )
    return TELEFON

# 9
async def telefon(update: Update, context: ContextTypes.DEFAULT_TYPE):
    contact = update.message.contact
    context.user_data['telefon'] = contact.phone_number if contact else update.message.text

    await update.message.reply_text("Manzilingizni kiriting:")
    return MANZIL

# 10 FINAL
async def manzil(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['manzil'] = update.message.text
    data = context.user_data

    text = f"""
📦 YANGI BARSOVKA ZAKAZI

👤 Familiya: {data['familiya']}
🚻 Jinsi: {data['jinsi']}

⚖️ Og‘irlik: {data['ogirlik']} kg
📏 Bo‘yi: {data['boyi']}
📐 Uzunligi: {data['uzunlik']}

🎨 Rang: {data['rang']}
🔢 Soni: {data['soni']}
👕 Fason: {data['fason']}

📞 Telefon: {data['telefon']}
📍 Manzil: {data['manzil']}
"""

    # ADMINGA YUBORISH
    await context.bot.send_message(chat_id=ADMIN_ID, text=text)

    # USERGA JAVOB
    await update.message.reply_text(
        "✅ Zakazingiz qabul qilindi!\n\n"
        "📞 Qo‘shimcha ma’lumot uchun:\n"
        "👉 Telefon: +998 XX XXX XX XX\n"
        "👉 Telegram: @username"
    )

    return ConversationHandler.END


# CANCEL
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ Bekor qilindi")
    return ConversationHandler.END


# APP
app = ApplicationBuilder().token("7568107025:AAGHuWBJZrK-TH7YB30Iycidd5jobdD0JKc").build()

conv = ConversationHandler(
    entry_points=[CommandHandler("start", start)],
    states={
        OGIRLIK: [MessageHandler(filters.TEXT, ogirlik)],
        BOYI: [MessageHandler(filters.TEXT, boyi)],
        UZUNLIK: [MessageHandler(filters.TEXT, uzunlik)],
        RANG: [MessageHandler(filters.TEXT, rang)],
        SONI: [MessageHandler(filters.TEXT, soni)],
        FAMILIYA: [MessageHandler(filters.TEXT, familiya)],
        JINSI: [MessageHandler(filters.TEXT, jinsi)],
        FASON: [MessageHandler(filters.TEXT, fason)],
        TELEFON: [MessageHandler(filters.CONTACT | filters.TEXT, telefon)],
        MANZIL: [MessageHandler(filters.TEXT, manzil)],
    },
    fallbacks=[CommandHandler("cancel", cancel)],
)

app.add_handler(conv)

app.run_polling()