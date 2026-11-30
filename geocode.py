import json
import re
import time
import urllib.parse
import urllib.request

import psycopg

USER_AGENT = "NTUST-student-project (allen131559@gmail.com)"


def search(query):
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
        {"q": query, "format": "jsonv2", "countrycodes": "tw", "limit": 1}
    )
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        results = json.load(resp)
    time.sleep(1.1)
    return results[0] if results else None


def short_name(full_name):
    name = re.split(r"[－-]委託", full_name)[0]
    name = re.sub(r"[（(].*?[)）]", "", name)
    name = re.sub(r"^.*?法人", "", name)
    return name.strip()


def candidates(full_name, address):
    queries = []
    if full_name:
        queries.append(("name", full_name))
        short = short_name(full_name)
        if short and short != full_name:
            queries.append(("short", short))
        if short and "臺" in short:
            queries.append(("short_tai", short.replace("臺", "台")))
    if address:
        queries.append(("address", address.split("、")[0]))
    return queries


def main():
    with psycopg.connect("dbname=er") as conn:
        rows = conn.execute(
            "SELECT hosp_id, name, full_name, address FROM hospitals WHERE lat IS NULL ORDER BY hosp_id"
        ).fetchall()
        ok = 0
        failed = []
        for hosp_id, name, full_name, address in rows:
            hit = None
            source = None
            for label, query in candidates(full_name, address):
                hit = search(query)
                if hit:
                    source = f"osm:{label}"
                    break
            if hit:
                conn.execute(
                    "UPDATE hospitals SET lat = %s, lng = %s, geo_source = %s WHERE hosp_id = %s",
                    (float(hit["lat"]), float(hit["lon"]), source, hosp_id),
                )
                conn.commit()
                ok += 1
                print(f"{hosp_id} {name} -> {source} {hit['display_name'][:40]}")
            else:
                failed.append(hosp_id)
                print(f"{hosp_id} {name} -> 找不到")
        print(f"成功 {ok}，失敗 {len(failed)}")


if __name__ == "__main__":
    main()
