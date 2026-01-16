import asyncio
import os
from dotenv import load_dotenv
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from telegram.ext import ApplicationBuilder, CommandHandler, Application, MessageHandler, filters
import bot
import db
from telegram import BotCommand
from scheduler_job import job_check_and_post

async def start_scheduler(application: Application):
    """
    Starts the scheduler and sets bot commands menu.
    """
    # Set Bot Commands Menu
    commands = [
        BotCommand("start", "شروع بوت و منو"),
        BotCommand("add", "افزوندن کانال: /add @id موضوع"),
        BotCommand("schedule", "تنظیم زمان: /schedule @id 09:00,18:00"),
        BotCommand("list", "لیست کانال‌ها"),
        BotCommand("help", "راهنما")
    ]
    await application.bot.set_my_commands(commands)
    
    print("⏳ Starting Scheduler...")
    scheduler = AsyncIOScheduler()
    
    # Schedule job to run every minute to check for posts
    scheduler.add_job(job_check_and_post, 'cron', minute='*')
    
    scheduler.start()
    print("✅ Scheduler started (Running every minute).")

def main():
    # 1. Initialize Database
    db.init_db()
    
    # 2. Run Bot (which handles the loop)
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token or "your_telegram_bot_token" in token:
        print("Error: TELEGRAM_BOT_TOKEN not found or invalid in .env")
        return

    # Use post_init to start other async tasks
    application = ApplicationBuilder().token(token).post_init(start_scheduler).build()
    
    # Add handlers from bot.py
    application.add_handler(CommandHandler('start', bot.start))
    application.add_handler(CommandHandler('help', bot.help_command))
    application.add_handler(CommandHandler('add', bot.add_channel))
    application.add_handler(CommandHandler('schedule', bot.set_schedule))
    application.add_handler(CommandHandler('list', bot.list_channels))
    
    # Handle button clicks and messages
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, bot.handle_message))

    print("🤖 Bot is polling...")
    application.run_polling()

if __name__ == "__main__":
    try:
        main()
    except ImportError as e:
        print("\n❌ CRITICAL ERROR: Missing Dependencies")
        print(f"Error details: {e}")
        print("👉 Please run: pip install -r requirements.txt")
        input("\nPress Enter to exit...")
    except Exception as e:
        print(f"\n❌ An unexpected error occurred: {e}")
        import traceback
        traceback.print_exc()
        input("\nPress Enter to exit...")
    except (KeyboardInterrupt, SystemExit):
        pass
