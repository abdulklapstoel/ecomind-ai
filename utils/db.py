import sqlite3
import json
from datetime import datetime
import os

DB_PATH = "ecomind.db"

def init_db():
    """Initialize the database and create tables if they don't exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Chat messages table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
    ''')

    # User preferences table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_preferences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            preferences TEXT NOT NULL,  -- JSON string
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (user_id),
            UNIQUE(user_id)
        )
    ''')

    # Impact analyses table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS impact_analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            transport TEXT NOT NULL,
            voeding TEXT NOT NULL,
            energie TEXT NOT NULL,
            afval TEXT NOT NULL,
            score REAL NOT NULL,
            uitleg TEXT NOT NULL,
            categories TEXT,  -- JSON string with category scores
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
    ''')

    # Chat sessions table (for ChatGPT-style history)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            session_id TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            language TEXT DEFAULT 'nl',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
    ''')

    # Ensure language column exists in existing instances
    try:
        cursor.execute('ALTER TABLE chat_sessions ADD COLUMN language TEXT DEFAULT "nl"')
    except sqlite3.OperationalError:
        pass

    # Add session_id column to chat_messages if it doesn't exist
    try:
        cursor.execute('ALTER TABLE chat_messages ADD COLUMN session_id TEXT DEFAULT "default"')
    except sqlite3.OperationalError:
        pass  # Column already exists

    # Action plans table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS action_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            leeftijd TEXT NOT NULL,
            transport TEXT NOT NULL,
            voeding TEXT NOT NULL,
            energie TEXT NOT NULL,
            woning TEXT NOT NULL,
            locatie TEXT NOT NULL,
            focus TEXT NOT NULL,  -- JSON string with focus areas
            motivatie TEXT NOT NULL,
            plan TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
    ''')

    conn.commit()
    conn.close()

def _get_or_create_user(user_id):
    """Get or create a user and return their ID."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            cursor.execute('INSERT OR IGNORE INTO users (user_id) VALUES (?)', (user_id,))
            conn.commit()

            cursor.execute('SELECT id FROM users WHERE user_id = ?', (user_id,))
            result = cursor.fetchone()
            return result[0] if result else None
        except Exception as e:
            conn.rollback()
            print(f"Error creating or getting user: {e}")
            return None

def save_user_preferences_db(user_id, preferences):
    """Save user preferences to database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        _get_or_create_user(user_id)

        cursor.execute('''
            INSERT OR REPLACE INTO user_preferences (user_id, preferences, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
        ''', (user_id, json.dumps(preferences)))

        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def get_user_preferences_db(user_id):
    """Get user preferences from database."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            cursor.execute('SELECT preferences FROM user_preferences WHERE user_id = ?', (user_id,))
            result = cursor.fetchone()

            if result:
                try:
                    return json.loads(result[0])
                except json.JSONDecodeError:
                    # Return empty dict if corrupted JSON
                    return {}
            return {}
        except Exception as e:
            print(f"Error getting user preferences: {e}")
            return {}

def add_chat_message_db(user_id, role, content):
    """Add a chat message to the database."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            _get_or_create_user(user_id)
            cursor.execute('''
                INSERT INTO chat_messages (user_id, role, content)
                VALUES (?, ?, ?)
            ''', (user_id, role, content))
            conn.commit()
        except Exception as e:
            conn.rollback()
            print(f"Error adding chat message: {e}")
            raise

def get_chat_history_db(user_id=None):
    """Get chat history from database."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            if user_id:
                cursor.execute('''
                    SELECT role, content, timestamp
                    FROM chat_messages
                    WHERE user_id = ?
                    ORDER BY timestamp ASC
                ''', (user_id,))
            else:
                # For guest users without ID, return empty to prevent data leakage
                return []

            messages = []
            for row in cursor.fetchall():
                messages.append({
                    "role": row[0],
                    "content": row[1],
                    "timestamp": row[2]
                })
            return messages
        except Exception as e:
            print(f"Error getting chat history: {e}")
            return []

def delete_chat_message_db(user_id, message_index):
    """Delete a specific chat message by index."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            # Get all messages for the user ordered by timestamp
            cursor.execute('''
                SELECT id FROM chat_messages
                WHERE user_id = ?
                ORDER BY timestamp ASC
            ''', (user_id,))

            message_ids = [row[0] for row in cursor.fetchall()]

            if 0 <= message_index < len(message_ids):
                cursor.execute('DELETE FROM chat_messages WHERE id = ?', (message_ids[message_index],))
                conn.commit()
        except Exception as e:
            conn.rollback()
            print(f"Error deleting chat message: {e}")
            raise

def save_impact_analysis_db(user_id, analysis_data):
    """Save impact analysis to database."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            _get_or_create_user(user_id)
            cursor.execute('''
                INSERT INTO impact_analyses (user_id, transport, voeding, energie, afval, score, uitleg, categories)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                user_id,
                analysis_data['transport'],
                analysis_data['voeding'],
                analysis_data['energie'],
                analysis_data['afval'],
                analysis_data['score'],
                analysis_data['uitleg'],
                json.dumps(analysis_data.get('categories', {}))
            ))
            conn.commit()
        except Exception as e:
            conn.rollback()
            print(f"Error saving impact analysis: {e}")
            raise

def get_impact_history_db(user_id):
    """Get impact analysis history from database."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            cursor.execute('''
                SELECT id, transport, voeding, energie, afval, score, uitleg, categories, timestamp
                FROM impact_analyses
                WHERE user_id = ?
                ORDER BY timestamp DESC
            ''', (user_id,))

            analyses = []
            for row in cursor.fetchall():
                try:
                    categories = json.loads(row[7]) if row[7] else {}
                except json.JSONDecodeError:
                    categories = {}

                analysis = {
                    "id": row[0],
                    "transport": row[1],
                    "voeding": row[2],
                    "energie": row[3],
                    "afval": row[4],
                    "score": row[5],
                    "uitleg": row[6],
                    "cat": categories,
                    "datum": datetime.fromisoformat(row[8]).strftime("%d/%m/%Y"),
                    "tijd": datetime.fromisoformat(row[8]).strftime("%H:%M")
                }
                analyses.append(analysis)

            return analyses
        except Exception as e:
            print(f"Error getting impact history: {e}")
            return []

def delete_impact_analysis_db(user_id, analysis_id):
    """Delete a specific impact analysis."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            cursor.execute('DELETE FROM impact_analyses WHERE user_id = ? AND id = ?', (user_id, analysis_id))
            conn.commit()
        except Exception as e:
            conn.rollback()
            print(f"Error deleting impact analysis: {e}")
            raise


def delete_action_plan_db(user_id, plan_id):
    """Delete a specific action plan."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            cursor.execute('DELETE FROM action_plans WHERE user_id = ? AND id = ?', (user_id, plan_id))
            conn.commit()
        except Exception as e:
            conn.rollback()
            print(f"Error deleting action plan: {e}")
            raise


def save_action_plan_db(user_id, plan_data):
    """Save action plan to database."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            _get_or_create_user(user_id)
            cursor.execute('''
                INSERT INTO action_plans (user_id, leeftijd, transport, voeding, energie, woning, locatie, focus, motivatie, plan)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                user_id,
                plan_data['leeftijd'],
                plan_data['transport'],
                plan_data['voeding'],
                plan_data['energie'],
                plan_data['woning'],
                plan_data['locatie'],
                json.dumps(plan_data['focus']),
                plan_data['motivatie'],
                plan_data['plan']
            ))
            conn.commit()
        except Exception as e:
            conn.rollback()
            print(f"Error saving action plan: {e}")
            raise

def get_action_plans_db(user_id):
    """Get action plans from database."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            cursor.execute('''
                SELECT id, leeftijd, transport, voeding, energie, woning, locatie, focus, motivatie, plan, timestamp
                FROM action_plans
                WHERE user_id = ?
                ORDER BY timestamp DESC
            ''', (user_id,))

            plans = []
            for row in cursor.fetchall():
                try:
                    focus_areas = json.loads(row[7]) if row[7] else []
                except json.JSONDecodeError:
                    focus_areas = []

                plan = {
                    "id": row[0],
                    "leeftijd": row[1],
                    "transport": row[2],
                    "voeding": row[3],
                    "energie": row[4],
                    "woning": row[5],
                    "locatie": row[6],
                    "focus": focus_areas,
                    "motivatie": row[8],
                    "plan": row[9],
                    "datum": datetime.fromisoformat(row[10]).strftime("%d/%m/%Y"),
                    "tijd": datetime.fromisoformat(row[10]).strftime("%H:%M")
                }
                plans.append(plan)

            return plans
        except Exception as e:
            print(f"Error getting action plans: {e}")
            return []

# Chat Session Functions
def create_chat_session_db(user_id, session_id, title, language='nl'):
    """Create a new chat session."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO chat_sessions (user_id, session_id, title, language)
                VALUES (?, ?, ?, ?)
            ''', (user_id, session_id, title, language))
            conn.commit()
        except Exception as e:
            conn.rollback()
            print(f"Error creating chat session: {e}")
            raise

def get_chat_sessions_db(user_id):
    """Get all chat sessions for a user."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            cursor.execute('''
                SELECT session_id, title, language, created_at, updated_at
                FROM chat_sessions
                WHERE user_id = ?
                ORDER BY updated_at DESC
            ''', (user_id,))
            return cursor.fetchall()
        except Exception as e:
            print(f"Error getting chat sessions: {e}")
            return []

def get_chat_session_messages_db(user_id, session_id):
    """Get messages for a specific session."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            cursor.execute('''
                SELECT role, content, timestamp
                FROM chat_messages
                WHERE user_id = ? AND session_id = ?
                ORDER BY timestamp ASC
            ''', (user_id, session_id))
            return cursor.fetchall()
        except Exception as e:
            print(f"Error getting chat session messages: {e}")
            return []

def get_chat_session_meta_db(user_id, session_id):
    """Get metadata for a specific chat session."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            cursor.execute('''
                SELECT title, language
                FROM chat_sessions
                WHERE user_id = ? AND session_id = ?
            ''', (user_id, session_id))
            row = cursor.fetchone()
            if row:
                return {"title": row[0], "language": row[1] if row[1] else "nl"}
            return {"title": "Nieuwe Chat", "language": "nl"}
        except Exception as e:
            print(f"Error getting chat session metadata: {e}")
            return {"title": "Nieuwe Chat", "language": "nl"}


def update_chat_session_meta_db(user_id, session_id, title=None, language=None):
    """Update chat session metadata."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            if title:
                cursor.execute('''
                    UPDATE chat_sessions
                    SET title = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE user_id = ? AND session_id = ?
                ''', (title, user_id, session_id))
            if language:
                cursor.execute('''
                    UPDATE chat_sessions
                    SET language = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE user_id = ? AND session_id = ?
                ''', (language, user_id, session_id))
            conn.commit()
        except Exception as e:
            conn.rollback()
            print(f"Error updating chat session metadata: {e}")
            raise


def save_chat_session_db(user_id, session_id, messages, title=None):
    """Save messages to a session."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            # Update session title if provided
            if title:
                cursor.execute('''
                    UPDATE chat_sessions
                    SET title = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE user_id = ? AND session_id = ?
                ''', (title, user_id, session_id))

            # Delete existing messages for this session
            cursor.execute('DELETE FROM chat_messages WHERE user_id = ? AND session_id = ?', (user_id, session_id))

            # Insert new messages
            for msg in messages:
                cursor.execute('''
                    INSERT INTO chat_messages (user_id, session_id, role, content)
                    VALUES (?, ?, ?, ?)
                ''', (user_id, session_id, msg["role"], msg["content"]))

            conn.commit()
        except Exception as e:
            conn.rollback()
            print(f"Error saving chat session: {e}")
            raise

def delete_chat_session_db(user_id, session_id):
    """Delete a chat session and its messages."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            cursor.execute('DELETE FROM chat_messages WHERE user_id = ? AND session_id = ?', (user_id, session_id))
            cursor.execute('DELETE FROM chat_sessions WHERE user_id = ? AND session_id = ?', (user_id, session_id))
            conn.commit()
        except Exception as e:
            conn.rollback()
            print(f"Error deleting chat session: {e}")
            raise