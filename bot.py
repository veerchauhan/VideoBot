from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
import os

# ✅ Directly added Telegram Bot Token
BOT_TOKEN = "8584110889:AAEu-aDoDs6clp2MGYfpWU3epyZT6y1Zp5Q"

# User files and thumbnails
user_files = {}
user_thumbs = {}

# Create folder for thumbnails
if not os.path.exists("thumbnails"):
    os.makedirs("thumbnails")

# /start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome!\nUse /setthumb to set thumbnail, then send videos to rename."
    )

# /setthumb command
async def set_thumb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📸 Send a photo to set as thumbnail for your videos")

# Save thumbnail photo
async def save_thumb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if not update.message.photo:
        await update.message.reply_text("❌ Please send a photo.")
        return
    photo = update.message.photo[-1]
    file = await context.bot.get_file(photo.file_id)
    path = f"thumbnails/{user_id}.jpg"
    await file.download_to_drive(path)
    user_thumbs[user_id] = path
    await update.message.reply_text("✅ Thumbnail saved successfully!")

# Handle video document
async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    video = update.message.document
    user_files[update.message.from_user.id] = video.file_id
    keyboard = [[InlineKeyboardButton("Rename", callback_data="rename")]]
    await update.message.reply_text(
        f"📁 Video received: {video.file_name}",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# Button click
async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    await update.callback_query.message.reply_text(
        "✏ Send new video name (include extension, e.g., video.mp4)"
    )

# Rename and send video
async def rename_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if user_id not in user_files:
        return
    new_name = update.message.text
    file_id = user_files[user_id]
    thumb_path = user_thumbs.get(user_id)
    thumb_file = open(thumb_path, "rb") if thumb_path else None

    await update.message.reply_document(
        document=file_id,
        filename=new_name,
        thumbnail=thumb_file,
        caption="✅ Video renamed with thumbnail"
    )

# Bot setup
app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("setthumb", set_thumb))
app.add_handler(MessageHandler(filters.PHOTO, save_thumb))
app.add_handler(MessageHandler(filters.Document.ALL, handle_video))
app.add_handler(CallbackQueryHandler(button_click))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, rename_video))

app.run_polling()