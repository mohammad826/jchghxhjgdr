import asyncio
import os
from telegram import Bot
from services import gemini
import db
from dotenv import load_dotenv
import time
from datetime import datetime
import pytz

load_dotenv()

async def send_post(channel_id, content):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        print("Error: No bot token")
        return False
    
    bot = Bot(token=token)
    try:
        await bot.send_message(chat_id=channel_id, text=content)
        return True
    except Exception as e:
        print(f"Failed to send to {channel_id}: {e}")
        return False

async def job_check_and_post():
    """
    Runs every minute. Checks if any channel has a schedule matching current HH:MM.
    """
    # Get current time in HH:MM
    # Default to system time for simplicity, ideally configurable timezone
    now = datetime.now()
    current_time = now.strftime("%H:%M")
    
    print(f"⏰ Tick: {current_time} - Checking schedules...")
    
    channels = db.get_active_channels()  # [(id, channel_id, topic, schedules), ...]
    
    if not channels:
        return

    for ch in channels:
        # ch = (id, channel_id, topic, schedules, offset_minutes)
        db_id, channel_id, topic, schedules, offset_minutes = ch
        
        if not schedules:
            schedules = "09:00,18:00"
            
        schedule_list = [s.strip() for s in schedules.split(",")]
        
        # Check if any scheduled time + offset matches current time
        should_post = False
        for sched_time_str in schedule_list:
            try:
                # Parse "HH:MM"
                sched_time = datetime.strptime(sched_time_str, "%H:%M")
                # Add offset
                from datetime import timedelta
                adjusted_time = (sched_time + timedelta(minutes=offset_minutes)).strftime("%H:%M")
                
                if current_time == adjusted_time:
                    should_post = True
                    break
            except Exception as e:
                print(f"Error parsing schedule {sched_time_str}: {e}")
                continue

        if should_post:
            print(f"🚀 Smart Schedule match for {channel_id} (Target: {sched_time_str}, Offset: +{offset_minutes}m)! Generating post...")
            
            # Generate content
            content = gemini.generate_post(topic)
            
            if "Error" in content:
                print(f"Skipping {channel_id} due to generation error: {content}")
                continue

            # Send post
            success = await send_post(channel_id, content)
            
            if success:
                db.log_post(db_id, content)
                print(f"✅ Successfully posted to {channel_id}")
            
            # Tiny delay to prevent burst if multiple channels share same minute
            await asyncio.sleep(2)
