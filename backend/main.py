from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import psycopg2
import psycopg2.extras
import os

app = FastAPI()

# =============================
# CORS
# =============================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# =============================
# DB CONNECTION (ON DEMAND)
# =============================
def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "db"),
        database=os.getenv("DB_NAME", "testdb"),
        user=os.getenv("DB_USER", "testuser"),
        password=os.getenv("DB_PASSWORD", "testpass"),
        port=5432
    )

# =============================
# GET ALERT LIST
# =============================
@app.get("/alerts")
def get_alerts():
    """
    Trả danh sách SWIFT messages có hits
    Fields front-end cần:
      - id
      - type
      - swift_id
      - sender
      - amount
      - date
    """
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT
                sm.id,
                sm.message_type AS type,
                sm.swift_id,
                sm.sender,
                sm.amount,
                sm.date
            FROM swift_messages sm
            WHERE EXISTS (
                SELECT 1
                FROM watchlist_hits wh
                WHERE wh.swift_message_id = sm.id
            )
            ORDER BY sm.id DESC
        """)

        rows = cur.fetchall()

        data = [{
            "id": r[0],
            "type": r[1],
            "swift_id": r[2],
            "sender": r[3],
            "amount": f"${r[4]:,.2f}" if r[4] else None,
            "date": r[5].isoformat() if r[5] else None
        } for r in rows]

        cur.close()
        conn.close()
        return data

    except Exception as e:
        print("ERROR /alerts:", e)
        raise HTTPException(status_code=500, detail=str(e))


# =============================
# GET HITS BY ALERT
# =============================
@app.get("/alerts/{alert_id}/hits")
def get_alert_hits(alert_id: int):
    """
    Trả danh sách hits cho message
    Fields front-end cần:
      - watchlist
      - entity
      - detail
      - score
    """
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT
                watchlist_name AS watchlist,
                entity,
                hit_detail AS detail,
                score
            FROM watchlist_hits
            WHERE swift_message_id = %s
            ORDER BY score DESC
        """, (alert_id,))

        rows = cur.fetchall()

        data = [{
            "watchlist": r[0],
            "entity": r[1],
            "detail": r[2],
            "score": r[3]
        } for r in rows]

        cur.close()
        conn.close()
        return data

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =============================
# GET SWIFT DETAIL
# =============================
@app.get("/swift/{swift_id}")
def get_swift(swift_id: int):
    """
    Trả chi tiết SWIFT message
    Fields front-end cần:
      - swift_message_id
      - type
      - raw_message
      - created_at
      - status
    """
    try:
        conn = get_connection()
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

        cur.execute("""
            SELECT
                id AS swift_message_id,
                message_type AS type,
                raw_message,
                created_at,
                status
            FROM swift_messages
            WHERE id = %s
        """, (swift_id,))

        row = cur.fetchone()

        cur.close()
        conn.close()

        if not row:
            raise HTTPException(status_code=404, detail="SWIFT message not found")

        # đảm bảo status luôn có giá trị
        if not row.get("status"):
            row["status"] = "Pending Review"

        return row

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =============================
# RESOLVE ALERT (LOGICAL)
# =============================
@app.post("/alerts/{alert_id}/resolve")
def resolve_alert(alert_id: int):
    """
    Mark alert as resolved logically (status = 'Resolved')
    """
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("UPDATE swift_messages SET status='Resolved' WHERE id=%s", (alert_id,))
        conn.commit()

        cur.close()
        conn.close()

        return {
            "message": "Alert marked as resolved",
            "swift_message_id": alert_id
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
