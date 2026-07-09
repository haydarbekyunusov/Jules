import aiosqlite

DB_NAME = "agent.db"

async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                provider TEXT DEFAULT 'openai',
                model TEXT DEFAULT 'gpt-3.5-turbo',
                api_key TEXT,
                subscribed_daily BOOLEAN DEFAULT 0
            )
        ''')
        await db.commit()

async def get_user(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute('SELECT provider, model, api_key, subscribed_daily FROM users WHERE user_id = ?', (user_id,)) as cursor:
            return await cursor.fetchone()

async def add_user(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('INSERT OR IGNORE INTO users (user_id) VALUES (?)', (user_id,))
        await db.commit()

async def update_user_setting(user_id, setting, value):
    valid_settings = ['provider', 'model', 'api_key', 'subscribed_daily']
    if setting in valid_settings:
        async with aiosqlite.connect(DB_NAME) as db:
            await db.execute(f'UPDATE users SET {setting} = ? WHERE user_id = ?', (value, user_id))
            await db.commit()

async def get_all_subscribed_users():
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute('SELECT user_id FROM users WHERE subscribed_daily = 1') as cursor:
            return await cursor.fetchall()
