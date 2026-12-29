import os

from flask import Flask, jsonify

from db import get_connection, release_connection

app = Flask(__name__)

PAID = "paid"


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/orders")
def list_orders():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, customer_name, total, created_at
                FROM orders
                WHERE status = %s
                ORDER BY created_at DESC
                LIMIT 50
                """,
                (PAID,),
            )
            rows = cur.fetchall()
    finally:
        release_connection(conn)

    return jsonify(
        [
            {
                "id": row[0],
                "customer_name": row[1],
                "total": float(row[2]),
                "created_at": row[3].isoformat(),
            }
            for row in rows
        ]
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
