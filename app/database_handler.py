import sqlite3
import json
from datetime import datetime

DB_NAME = "smart_bi_enterprise.db"

def init_db():
    """Inisialisasi tabel database SQLite untuk riwayat AI"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ai_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_name TEXT,
            timestamp TEXT,
            user_metrics TEXT,
            ai_response TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_ai_log(user_data, ai_response):
    """Menyimpan log riwayat analisis AI"""
    try:
        init_db()
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        metrics_json = json.dumps(user_data)
        
        cursor.execute("""
            INSERT INTO ai_history (user_name, timestamp, user_metrics, ai_response)
            VALUES (?, ?, ?, ?)
        """, (user_data.get("name", "Unknown"), timestamp, metrics_json, ai_response))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[DB ERROR] Gagal menyimpan log: {e}")
        return False