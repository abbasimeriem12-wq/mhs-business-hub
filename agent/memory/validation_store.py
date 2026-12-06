"""
memory/validation_store.py
Sauvegarde l'historique des validations et corrections utilisateur.
"""
import json
from datetime import datetime
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from database import get_db_connection


def save_validation(analysis_id: int, req_id: str, status: str,
                    response_text: str, user_comment: str = "", validated_by: str = "Ingénieur MHS"):
    """Sauvegarde une validation utilisateur."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO ao_validations
            (analysis_id, req_id, status, response_text, user_comment, validated_by, validated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (analysis_id, req_id, status, response_text, user_comment, validated_by,
          datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()


def get_history(analysis_id: int) -> list:
    """Retourne l'historique des validations pour une analyse."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM ao_validations WHERE analysis_id=? ORDER BY validated_at DESC",
                   (analysis_id,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def get_all_memory() -> list:
    """Retourne tout l'historique de corrections."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM ao_validations ORDER BY validated_at DESC LIMIT 200")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows
