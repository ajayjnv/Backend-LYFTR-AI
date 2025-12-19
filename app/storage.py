from datetime import datetime
import sqlite3
from app.models import get_connection

def insert_message(data: dict) -> bool:
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO messages
            (message_id, from_msisdn, to_msisdn, ts, text, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                data["message_id"],
                data["from"],
                data["to"],
                data["ts"],
                data.get("text"),
                datetime.utcnow().isoformat() + "Z",
            ),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def fetch_messages(limit, offset, sender, receiver, since, q):
    conn = get_connection()
    cursor = conn.cursor()

    base_query = """
        FROM messages
        WHERE 1=1
    """
    params = []

    if sender:
        base_query += " AND from_msisdn = ?"
        params.append(sender)

    if receiver:
        base_query += " AND to_msisdn = ?"
        params.append(receiver)

    if since:
        base_query += " AND ts >= ?"
        params.append(since)

    if q:
        base_query += " AND text LIKE ?"
        params.append(f"%{q}%")

    # total count
    cursor.execute("SELECT COUNT(*) " + base_query, params)
    total = cursor.fetchone()[0]

    # paginated data
    cursor.execute(
        """
        SELECT message_id, from_msisdn, to_msisdn, ts, text
        """
        + base_query
        + " ORDER BY ts ASC, message_id ASC LIMIT ? OFFSET ?",
        params + [limit, offset],
    )

    rows = cursor.fetchall()
    conn.close()

    data = [
        {
            "message_id": r[0],
            "from": r[1],
            "to": r[2],
            "ts": r[3],
            "text": r[4],
        }
        for r in rows
    ]

    return {
        "data": data,
        "total": total,
        "limit": limit,
        "offset": offset,
    }
    conn = get_connection()
    cursor = conn.cursor()

    query = "SELECT message_id, from_msisdn, to_msisdn, ts, text FROM messages WHERE 1=1"
    params = []

    if sender:
        query += " AND from_msisdn = ?"
        params.append(sender)

    if receiver:
        query += " AND to_msisdn = ?"
        params.append(receiver)

    query += " ORDER BY ts DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    return [
        {
            "message_id": r[0],
            "from": r[1],
            "to": r[2],
            "ts": r[3],
            "text": r[4],
        }
        for r in rows
    ]


def get_stats():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM messages")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT from_msisdn) FROM messages")
    senders_count = cursor.fetchone()[0]

    cursor.execute(
        """
        SELECT from_msisdn, COUNT(*)
        FROM messages
        GROUP BY from_msisdn
        ORDER BY COUNT(*) DESC
        """
    )
    messages_per_sender = [
        {"from": r[0], "count": r[1]} for r in cursor.fetchall()
    ]

    cursor.execute("SELECT MIN(ts), MAX(ts) FROM messages")
    first_ts, last_ts = cursor.fetchone()

    conn.close()

    return {
        "total_messages": total,
        "senders_count": senders_count,
        "messages_per_sender": messages_per_sender,
        "first_message_ts": first_ts,
        "last_message_ts": last_ts,
    }



def check_db_health() -> bool:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        conn.close()
        return True
    except Exception:
        return False
