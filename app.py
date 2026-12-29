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


@app.get("/orders/export")
def export_orders():
    """Export paid orders with their line items for the monthly accounting sheet."""
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT id, customer_name, created_at
            FROM orders
            WHERE status = %s
            ORDER BY created_at DESC
            """,
            (PAID,),
        )
        orders = cur.fetchall()

    export = []
    for order in orders:
        items_conn = get_connection()
        with items_conn.cursor() as cur:
            cur.execute(
                """
                SELECT sku, quantity, unit_price
                FROM order_items
                WHERE order_id = %s
                """,
                (order[0],),
            )
            items = cur.fetchall()
        export.append(
            {
                "order_id": order[0],
                "customer_name": order[1],
                "created_at": order[2].isoformat(),
                "items": [
                    {
                        "sku": item[0],
                        "quantity": item[1],
                        "unit_price": float(item[2]),
                    }
                    for item in items
                ],
            }
        )

    return jsonify(export)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
