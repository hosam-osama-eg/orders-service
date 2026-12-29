# orders-service

A small Flask API for the order side of my store. It talks to Postgres and
serves two things right now: a health check and the latest paid orders.

## Endpoints

- `GET /health` - liveness check.
- `GET /orders` - the 50 most recent paid orders.
- `GET /orders/export` - paid orders with their line items, for the accounting sheet.

## Running it

```bash
pip install -r requirements.txt
createdb orders
psql orders -f schema.sql
export DATABASE_URL=postgresql://localhost/orders
flask --app app run
```

`DB_POOL_SIZE` sets the size of the connection pool (default 5).
