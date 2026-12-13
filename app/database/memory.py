
import sqlite3
from pathlib import Path

# Get database folder path
BASE_DIR = Path(__file__).resolve().parent

# Database file
DB_PATH = BASE_DIR / "weather_memory.db"


def get_connection():

    connection = sqlite3.connect(DB_PATH)

    # Enable foreign key constraints
    connection.execute("PRAGMA foreign_keys = ON")

    return connection



def create_tables():

    connection = get_connection()

    cursor = connection.cursor()

    # Conversations table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Messages table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (conversation_id)
            REFERENCES conversations(id)
        )
    """)

    connection.commit()
    connection.close()

    print("Database tables created successfully!")



def create_conversation():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO conversations DEFAULT VALUES"
    )

    conversation_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return conversation_id


def save_message(conversation_id, role, content):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO messages (
            conversation_id,
            role,
            content
        )
        VALUES (?, ?, ?)
    """, (conversation_id, role, content))

    connection.commit()
    connection.close()

    print(f"{role} message saved successfully!")



def get_conversation_history(conversation_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT role, content, created_at
        FROM messages
        WHERE conversation_id = ?
        ORDER BY id ASC
    """, (conversation_id,))

    messages = cursor.fetchall()

    connection.close()

    return messages

def get_all_conversations():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, created_at
        FROM conversations
        ORDER BY id DESC
    """)

    conversations = cursor.fetchall()

    connection.close()

    return conversations


def display_conversations():

    conversations = get_all_conversations()

    if not conversations:
        print("No previous conversations found.")
        return

    print("\n===== PREVIOUS CONVERSATIONS =====")

    for conversation in conversations:

        conversation_id, created_at = conversation

        print(
            f"ID: {conversation_id} | Created: {created_at}"
        )
