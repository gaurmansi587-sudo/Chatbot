import sqlite3

DB_NAME = "chatbot.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Chat history
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT,
    user_message TEXT NOT NULL,
    bot_response TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Summary memory
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_summaries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    summary TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


def save_chat(session_id, user_message, bot_response):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO chat_history(
            session_id,
            user_message,
            bot_response
        )
        VALUES (?, ?, ?)
        """,
        (session_id, user_message, bot_response)
    )

    conn.commit()
    conn.close()


def get_chat_history(session_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT user_message, bot_response
        FROM chat_history
        WHERE session_id = ?
        ORDER BY id
    """, (session_id,))

    rows = cursor.fetchall()

    conn.close()
    return rows


def save_summary(session_id, summary):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO chat_summaries(
            session_id,
            summary
        )
        VALUES (?, ?)
    """, (session_id, summary))

    conn.commit()
    conn.close()

def get_latest_summary(session_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT summary
        FROM chat_summaries
        WHERE session_id = ?
        ORDER BY id DESC
        LIMIT 1
    """, (session_id,))

    row = cursor.fetchone()

    conn.close()

    return row[0] if row else None

def get_all_summaries():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, summary, created_at
    FROM chat_summaries
    ORDER BY id
    """)

    rows = cursor.fetchall()

    conn.close()

    return rows
