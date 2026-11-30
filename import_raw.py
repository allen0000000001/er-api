import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import psycopg

RAW_DIR = Path(os.environ.get("RAW_DIR", Path.home() / "er-api" / "raw"))


def to_int(value):
    if value is None or value == "":
        return None
    return int(value)


def main():
    files = [Path(p) for p in sys.argv[1:]] or sorted(RAW_DIR.glob("*.json"))
    ok = bad = inserted = 0
    with psycopg.connect(os.environ.get("DATABASE_URL", "dbname=er")) as conn:
        for path in files:
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
                hospitals = payload["data"]
                fetched_at = datetime.strptime(path.stem, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
                with conn.transaction():
                    with conn.cursor() as cur:
                        for h in hospitals:
                            cur.execute(
                                """
                                INSERT INTO hospitals (hosp_id, name, area_no, cont_type)
                                VALUES (%s, %s, %s, %s)
                                ON CONFLICT (hosp_id) DO UPDATE
                                  SET name = EXCLUDED.name,
                                      area_no = EXCLUDED.area_no,
                                      cont_type = EXCLUDED.cont_type,
                                      updated_at = now()
                                  WHERE (hospitals.name, hospitals.area_no, hospitals.cont_type)
                                        IS DISTINCT FROM
                                        (EXCLUDED.name, EXCLUDED.area_no, EXCLUDED.cont_type)
                                """,
                                (h["hosP_ID"], h["hosP_NAME"], h["areA_NO_N"], h["conT_TYPE"]),
                            )
                            cur.execute(
                                """
                                INSERT INTO readings (hosp_id, batch_at, fetched_at,
                                    wait_see, wait_bed, wait_general, wait_icu, inform_full)
                                VALUES (%s, (%s::timestamp AT TIME ZONE 'Asia/Taipei'), %s,
                                    %s, %s, %s, %s, %s)
                                ON CONFLICT (hosp_id, batch_at) DO NOTHING
                                """,
                                (
                                    h["hosP_ID"],
                                    h["txT_DATE"],
                                    fetched_at,
                                    to_int(h["waiT_SEE_CNT"]),
                                    to_int(h["waiT_BED_CNT"]),
                                    to_int(h["waiT_GENERAL_CNT"]),
                                    to_int(h["waiT_ICU_CNT"]),
                                    {"Y": True, "N": False}.get(h["inform"]),
                                ),
                            )
                            inserted += cur.rowcount
                ok += 1
            except (json.JSONDecodeError, KeyError, ValueError, UnicodeDecodeError) as e:
                print(f"略過 {path.name}：{e!r}", file=sys.stderr)
                bad += 1
    print(f"檔案：成功 {ok}、略過 {bad}；新增 readings {inserted} 筆")


if __name__ == "__main__":
    main()
