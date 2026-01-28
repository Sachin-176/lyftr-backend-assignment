
from datetime import datetime
from app.models import get_db

def insert_message(data):
    db = get_db()
    try:
        db.execute(
            "INSERT INTO messages VALUES (?,?,?,?,?,?)",
            (
                data["message_id"],
                data["from"],
                data["to"],
                data["ts"],
                data.get("text"),
                datetime.utcnow().isoformat() + "Z",
            ),
        )
        db.commit()
        return "created"
    except Exception:
        return "duplicate"
    finally:
        db.close()

def list_messages(filters, limit, offset):
    db = get_db()
    query = "SELECT * FROM messages WHERE 1=1"
    params = []

    if filters.get("from"):
        query += " AND from_msisdn=?"
        params.append(filters["from"])
    if filters.get("since"):
        query += " AND ts>=?"
        params.append(filters["since"])
    if filters.get("q"):
        query += " AND LOWER(text) LIKE ?"
        params.append(f"%{filters['q'].lower()}%")

    total = db.execute(
        query.replace("*", "COUNT(*)"), params
    ).fetchone()[0]

    query += " ORDER BY ts ASC, message_id ASC LIMIT ? OFFSET ?"
    params.extend([limit, offset])
    rows = db.execute(query, params).fetchall()
    db.close()
    return rows, total
