from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters
import os
from dotenv import load_dotenv
import db

load_dotenv()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [KeyboardButton("➕ افزودن کانال"), KeyboardButton("📋 لیست کانال‌ها")],
        [KeyboardButton("🕒 تنظیم زمان‌بندی"), KeyboardButton("❓ راهنما")]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    await update.message.reply_text(
        "👋 سلام! به مدیریت هوشمند کانال خوش آمدید.\n\n"
        "از دکمه‌های زیر برای کار با ربات استفاده کنید:",
        reply_markup=reply_markup
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 **راهنمای استفاده:**\n\n"
        "1️⃣ ابتدا ربات را در کانال خود **ادمین** کنید.\n"
        "2️⃣ با دکمه 'افزودن کانال' یا دستور /add، کانال را معرفی کنید.\n"
        "3️⃣ سپس موضوع (Topic) را بنویسید.\n"
        "4️⃣ ربات روزی ۲ بار بصورت خودکار پست می‌گذارد.\n\n"
        "💡 برای تغییر زمان ارسال از دکمه 'تنظیم زمان‌بندی' استفاده کنید."
    )

async def add_channel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Syntax: /add @channel_id Topic Name [optional: HH:MM,HH:MM]
    # To keep it simple, we treat everything after ID as Topic, unless specified otherwise.
    # But user asked: "if user doesn't say time use default".
    # Implementation: Let's assume the user uses the separate /schedule command for clarity, 
    # OR we can try to parse the last argument as time if it matches HH:MM pattern.
    
    if len(context.args) < 2:
        await update.message.reply_text(
            "Usage: /add <channel_id> <topic>\n"
            "Example: /add @news Tech News\n"
            "Set custom time with: /schedule @news 08:00,20:00"
        )
        return

    channel_id = context.args[0]
    topic = " ".join(context.args[1:])

    # Basic validation
    if not channel_id.startswith("@") and not channel_id.startswith("-100"):
        await update.message.reply_text("⚠️ Invalid channel ID. It should start with '@' or '-100'.")
        return

    success = db.add_channel(channel_id, "Unknown", topic)
    if success:
        await update.message.reply_text(f"✅ Channel {channel_id} added.\nTopic: '{topic}'\nSchedule: Default (09:00, 18:00)")
    else:
        await update.message.reply_text(f"❌ Failed to add {channel_id}. It might already exist.")

async def set_schedule(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Syntax: /schedule <channel_id> <time1,time2>
    if len(context.args) < 2:
        await update.message.reply_text("Usage: /schedule <channel_id> <HH:MM,HH:MM>\nExample: /schedule @mychannel 10:30,22:00")
        return
    
    channel_id = context.args[0]
    schedules = context.args[1]
    
    # Validate format roughly
    if not ":" in schedules:
         await update.message.reply_text("⚠️ Invalid format. Use HH:MM,HH:MM (e.g. 09:00,18:00)")
         return

    success = db.update_schedule(channel_id, schedules)
    if success:
        await update.message.reply_text(f"✅ Schedule updated for {channel_id} to: {schedules}")
    else:
        await update.message.reply_text(f"❌ Channel {channel_id} not found.")

async def list_channels(update: Update, context: ContextTypes.DEFAULT_TYPE):
    channels = db.get_active_channels()
    if not channels:
        await update.message.reply_text("No active channels found.")
        return

    msg = "📋 **Managed Channels:**\n\n"
    for ch in channels:
        # ch = (id, channel_id, topic, schedules, offset_minutes)
        sched_str = ch[3] if len(ch) > 3 else "09:00,18:00"
        offset = ch[4] if len(ch) > 4 else 0
        
        # Calculate actual times
        from datetime import datetime, timedelta
        actual_times = []
        for s in sched_str.split(","):
            try:
                t = datetime.strptime(s.strip(), "%H:%M")
                actual = (t + timedelta(minutes=offset)).strftime("%H:%M")
                actual_times.append(actual)
            except:
                actual_times.append(s.strip() + "?")

        msg += f"🆔 {ch[1]}\n📝 Topic: {ch[2]}\n🕒 Times: {', '.join(actual_times)} (Offset: +{offset}m)\n\n"
    
    await update.message.reply_text(msg)

async def post_now(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # For testing: /post_now <channel_id>
    if not context.args:
        await update.message.reply_text("Usage: /post_now <channel_id>")
        return
    
    target_id = context.args[0]
    await update.message.reply_text(f"⏳ Generating post for {target_id}...")
    
    # Ideally, we should import the generation logic here or trigger the scheduler job manually
    # For simplicity, let's just say we scheduled it (or implemented a direct call if needed)
    pass 
    # This will be connected to the main scheduler logic or a shared service function.

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if text == "➕ افزودن کانال":
        await update.message.reply_text("لطفاً دستور را به این صورت وارد کنید:\n`/add @ID موضوع کانال`", parse_mode="Markdown")
    elif text == "📋 لیست کانال‌ها":
        await list_channels(update, context)
    elif text == "🕒 تنظیم زمان‌بندی":
        await update.message.reply_text("لطفاً دستور را به این صورت وارد کنید:\n`/schedule @ID 09:00,18:00`", parse_mode="Markdown")
    elif text == "❓ راهنما":
        await help_command(update, context)

def run_bot():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        print("Error: TELEGRAM_BOT_TOKEN not found.")
        return

    application = ApplicationBuilder().token(token).build()
    
    application.add_handler(CommandHandler('start', start))
    application.add_handler(CommandHandler('help', help_command))
    application.add_handler(CommandHandler('add', add_channel))
    application.add_handler(CommandHandler('schedule', set_schedule))
    application.add_handler(CommandHandler('list', list_channels))
    # Handle button clicks
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Bot is running...")
    application.run_polling()

if __name__ == "__main__":
    print("⚠️ Please run the main script instead to start both the Bot and the Scheduler:")
    print("👉 python main.py")
