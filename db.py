import sqlite3
import datetime

DB_NAME = "bot_database.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Create Channels table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS channels (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        channel_id TEXT UNIQUE NOT NULL,
        channel_name TEXT,
        topic TEXT,
        is_active BOOLEAN DEFAULT 1,
        schedules TEXT DEFAULT "09:00,18:00",
        offset_minutes INTEGER DEFAULT 0
    )
    ''')
    
    # Migration: Check if 'schedules' column exists, if not add it
    cursor = conn.execute("PRAGMA table_info(channels)")
    columns = [row[1] for row in cursor.fetchall()]
    if "schedules" not in columns:
        print("Migrating DB: Adding 'schedules' column...")
        conn.execute('ALTER TABLE channels ADD COLUMN schedules TEXT DEFAULT "09:00,18:00"')
    
    # Migration: Check if 'offset_minutes' column exists
    if "offset_minutes" not in columns:
        print("Migrating DB: Adding 'offset_minutes' column...")
        conn.execute('ALTER TABLE channels ADD COLUMN offset_minutes INTEGER DEFAULT 0')
        # Assign random offsets to existing channels
        import random
        conn.execute('UPDATE channels SET offset_minutes = ABS(RANDOM() % 10)')
        print("Assigned random offsets (0-9 minutes) to existing channels.")
    
    # Create Posts table (for logging)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        channel_id INTEGER,
        content TEXT,
        posted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(channel_id) REFERENCES channels(id)
    )
    ''')
    
    conn.commit()
    conn.close()

def add_channel(channel_id, channel_name, topic, schedules="09:00,18:00"):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        # Generate random offset (0-9 minutes) for smart staggering
        import random
        offset = random.randint(0, 9)
        
        cursor.execute(
            'INSERT INTO channels (channel_id, channel_name, topic, schedules, offset_minutes) VALUES (?, ?, ?, ?, ?)', 
            (channel_id, channel_name, topic, schedules, offset)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def update_schedule(channel_id, new_schedules):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute('UPDATE channels SET schedules = ? WHERE channel_id = ?', (new_schedules, channel_id))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()

def get_active_channels():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    # Return (id, channel_id, topic, schedules, offset_minutes)
    cursor.execute('SELECT id, channel_id, topic, schedules, offset_minutes FROM channels WHERE is_active = 1')
    channels = cursor.fetchall()
    conn.close()
    return channels

def log_post(channel_db_id, content):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('INSERT INTO posts (channel_id, content) VALUES (?, ?)', (channel_db_id, content))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized.")
