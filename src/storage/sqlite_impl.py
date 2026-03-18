import sqlite3
from datetime import datetime, timedelta
from .interface import NewsStorage
import os

class SQLiteStorage(NewsStorage):
    def __init__(self, db_path="data/news_agent.db"):
        self.db_path = db_path
        self._init_db()
        
    def _get_connection(self):
        return sqlite3.connect(self.db_path)
        
    def _init_db(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # 7-day Rolling Buffer
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS news_buffer (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT,
                    url TEXT UNIQUE,
                    snippet TEXT,
                    source TEXT,
                    published_at DATETIME,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            # History of sent links
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sent_links (
                    url TEXT PRIMARY KEY,
                    sent_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            # Semantic event keys
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS event_keys (
                    key_phrase TEXT PRIMARY KEY,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            # Permanent archive of processed briefings
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS processed_briefings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT,
                    briefing_type TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()

    def save_to_buffer(self, news_items):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            for item in news_items:
                try:
                    cursor.execute('''
                        INSERT OR IGNORE INTO news_buffer (title, url, snippet, source, published_at)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (item['title'], item['url'], item['snippet'], item['source'], item['published_at']))
                except Exception as e:
                    print(f"Error saving to buffer: {e}")
            conn.commit()

    def get_buffer_items(self, days=7):
        since = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d %H:%M:%S')
        with self._get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM news_buffer WHERE created_at >= ?', (since,))
            return [dict(row) for row in cursor.fetchall()]

    def save_briefing(self, content, briefing_type="daily"):
        with self._get_connection() as conn:
            conn.execute('INSERT INTO processed_briefings (content, briefing_type) VALUES (?, ?)', 
                         (content, briefing_type))
            conn.commit()

    def save_sent_link(self, url):
        with self._get_connection() as conn:
            conn.execute('INSERT OR IGNORE INTO sent_links (url) VALUES (?)', (url,))
            conn.commit()

    def is_link_sent(self, url, days=7):
        since = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d %H:%M:%S')
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT 1 FROM sent_links WHERE url = ? AND sent_at >= ?', (url, since))
            return cursor.fetchone() is not None

    def save_event_key(self, key_phrase):
        with self._get_connection() as conn:
            conn.execute('INSERT OR IGNORE INTO event_keys (key_phrase) VALUES (?)', (key_phrase,))
            conn.commit()

    def get_recent_event_keys(self, days=3):
        since = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d %H:%M:%S')
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT key_phrase FROM event_keys WHERE created_at >= ?', (since,))
            return [row[0] for row in cursor.fetchall()]

    def purge_old_data(self):
        # We'll use 7 days as default for buffer and sent_links
        buffer_limit = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d %H:%M:%S')
        event_limit = (datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d %H:%M:%S')
        with self._get_connection() as conn:
            conn.execute('DELETE FROM news_buffer WHERE created_at < ?', (buffer_limit,))
            conn.execute('DELETE FROM sent_links WHERE sent_at < ?', (buffer_limit,))
            conn.execute('DELETE FROM event_keys WHERE created_at < ?', (event_limit,))
            conn.commit()
