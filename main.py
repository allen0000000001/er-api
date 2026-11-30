import os
from datetime import datetime, timezone

import psycopg
from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles
from psycopg.rows import dict_row

DATABASE_URL = os.environ.get("DATABASE_URL", "dbname=er")

app = FastAPI(title="急診即時狀況 API")

AREAS_SQL = """
SELECT area_no, min(left(address, 3)) AS county, count(*) AS hospitals
FROM hospitals
GROUP BY area_no
ORDER BY area_no
"""

HOSPITALS_SQL = """
WITH latest AS (
    SELECT DISTINCT ON (hosp_id) *
    FROM readings
    ORDER BY hosp_id, batch_at DESC
),
area AS (
    SELECT area_no, min(left(address, 3)) AS county
    FROM hospitals
    GROUP BY area_no
)
SELECT h.hosp_id, h.name, h.full_name, h.lat, h.lng, h.area_no, a.county,
       r.batch_at, r.wait_see, r.wait_bed, r.wait_general, r.wait_icu, r.inform_full,
       CASE WHEN %(lat)s::float8 IS NULL THEN NULL ELSE
           6371 * 2 * asin(sqrt(
               power(sin(radians(h.lat - %(lat)s::float8) / 2), 2)
               + cos(radians(%(lat)s::float8)) * cos(radians(h.lat))
                 * power(sin(radians(h.lng - %(lng)s::float8) / 2), 2)
           ))
       END AS distance_km
FROM hospitals h
LEFT JOIN latest r USING (hosp_id)
LEFT JOIN area a USING (area_no)
WHERE h.lat IS NOT NULL
  AND (%(area)s::text IS NULL OR h.area_no = %(area)s::text)
ORDER BY distance_km NULLS LAST, h.area_no, h.name
"""


def query_hospitals(lat, lng, area):
    params = {"lat": lat, "lng": lng, "area": area}
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        rows = conn.execute(HOSPITALS_SQL, params).fetchall()
    now = datetime.now(timezone.utc)
    for row in rows:
        if row["distance_km"] is not None:
            row["distance_km"] = round(row["distance_km"], 1)
        row["maps_url"] = f"https://www.google.com/maps/dir/?api=1&destination={row['lat']},{row['lng']}"
        row["data_age_min"] = int((now - row["batch_at"]).total_seconds() // 60) if row["batch_at"] else None
    return {"count": len(rows), "hospitals": rows}


@app.get("/")
def read_root():
    return {"message": "API is running"}


@app.get("/api/areas")
def areas():
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        return {"areas": conn.execute(AREAS_SQL).fetchall()}


@app.get("/api/hospitals")
def hospitals(
    lat: float | None = Query(None, ge=21, le=26.5),
    lng: float | None = Query(None, ge=118, le=123),
    area: str | None = Query(None, max_length=2),
):
    if lat is None or lng is None:
        lat = lng = None
    return query_hospitals(lat, lng, area or None)


@app.get("/api/hospitals/nearby")
def nearby(
    lat: float = Query(..., ge=21, le=26.5),
    lng: float = Query(..., ge=118, le=123),
):
    return query_hospitals(lat, lng, None)


app.mount("/app", StaticFiles(directory="frontend", html=True), name="frontend")
