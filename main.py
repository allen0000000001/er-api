import os
from datetime import datetime, timezone

import psycopg
from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles
from psycopg.rows import dict_row

DATABASE_URL = os.environ.get("DATABASE_URL", "dbname=er")

app = FastAPI(title="急診即時狀況 API")

NEARBY_SQL = """
WITH latest AS (
    SELECT DISTINCT ON (hosp_id) *
    FROM readings
    ORDER BY hosp_id, batch_at DESC
)
SELECT h.hosp_id, h.name, h.full_name, h.lat, h.lng,
       r.batch_at, r.wait_see, r.wait_bed, r.wait_general, r.wait_icu, r.inform_full,
       6371 * 2 * asin(sqrt(
           power(sin(radians(h.lat - %(lat)s) / 2), 2)
           + cos(radians(%(lat)s)) * cos(radians(h.lat))
             * power(sin(radians(h.lng - %(lng)s) / 2), 2)
       )) AS distance_km
FROM hospitals h
LEFT JOIN latest r USING (hosp_id)
WHERE h.lat IS NOT NULL
ORDER BY distance_km
LIMIT %(limit)s
"""


@app.get("/")
def read_root():
    return {"message": "API is running"}


@app.get("/api/hospitals/nearby")
def nearby(
    lat: float = Query(..., ge=21, le=26.5),
    lng: float = Query(..., ge=118, le=123),
    limit: int = Query(59, ge=1, le=59),
):
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        rows = conn.execute(NEARBY_SQL, {"lat": lat, "lng": lng, "limit": limit}).fetchall()
    now = datetime.now(timezone.utc)
    for row in rows:
        row["distance_km"] = round(row["distance_km"], 1)
        row["maps_url"] = f"https://www.google.com/maps/dir/?api=1&destination={row['lat']},{row['lng']}"
        row["data_age_min"] = int((now - row["batch_at"]).total_seconds() // 60) if row["batch_at"] else None
    return {"count": len(rows), "hospitals": rows}
app.mount("/app", StaticFiles(directory="frontend", html=True), name="frontend")
