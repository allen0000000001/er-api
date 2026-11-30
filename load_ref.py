import csv
import unicodedata
from pathlib import Path

import psycopg

REF_DIR = Path.home() / "er-api" / "ref"


def clean_address(addr):
    addr = unicodedata.normalize("NFKC", addr)
    return addr.split(";")[0].strip()


def main():
    ref = {}
    for path in sorted(REF_DIR.glob("*.csv")):
        with path.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                ref[row["醫事機構代碼"]] = (row["醫事機構名稱"], clean_address(row["地址"]))

    with psycopg.connect("dbname=er") as conn:
        ids = [r[0] for r in conn.execute("SELECT hosp_id FROM hospitals ORDER BY hosp_id")]
        missing = []
        for hosp_id in ids:
            if hosp_id in ref:
                full_name, address = ref[hosp_id]
                conn.execute(
                    "UPDATE hospitals SET full_name = %s, address = %s WHERE hosp_id = %s",
                    (full_name, address, hosp_id),
                )
            else:
                missing.append(hosp_id)

    print(f"名單共 {len(ref)} 家；我們的 {len(ids)} 家中，對到 {len(ids) - len(missing)} 家")
    for hosp_id in missing:
        print("找不到：", hosp_id)


if __name__ == "__main__":
    main()
