from geocode import search

import psycopg

QUERIES = {
    "0101020017": ["臺北市立聯合醫院仁愛院區", "台北市立聯合醫院仁愛院區", "仁愛醫院 臺北市"],
    "0132010014": ["衛生福利部桃園醫院", "桃園醫院"],
    "0401180023": ["臺大兒童醫院", "台大兒童醫院"],
    "0412040012": ["臺大醫院新竹臺大分院", "台大醫院新竹分院", "新竹臺大分院"],
    "0501110514": ["三軍總醫院"],
    "1101100020": ["馬偕兒童醫院", "台北馬偕兒童醫院"],
    "1101150011": ["新光吳火獅紀念醫院", "新光醫院"],
    "1131010011": ["亞東紀念醫院", "亞東醫院"],
    "1134020019": ["羅東博愛醫院", "博愛醫院 羅東"],
    "1302050014": ["高雄醫學大學附設中和紀念醫院", "高醫附設中和紀念醫院", "高雄醫學大學附設醫院"],
    "1303260014": ["中國醫藥大學兒童醫院"],
    "1331040513": ["衛生福利部雙和醫院", "雙和醫院"],
    "1536030075": ["光田綜合醫院大甲院區", "光田醫院大甲院區", "大甲光田醫院"],
    "1112010537": ["新竹市立馬偕兒童醫院", "新竹馬偕兒童醫院"],
    "0936060016": ["童綜合醫院梧棲院區", "童綜合醫院(梧棲院區)", "童綜合醫院 梧棲"],
}


def main():
    with psycopg.connect("dbname=er") as conn:
        for hosp_id, queries in QUERIES.items():
            hit = None
            used = None
            for query in queries:
                hit = search(query)
                if hit:
                    used = query
                    break
            if hit:
                conn.execute(
                    "UPDATE hospitals SET lat = %s, lng = %s, geo_source = %s WHERE hosp_id = %s",
                    (float(hit["lat"]), float(hit["lon"]), f"osm:query:{used}", hosp_id),
                )
                conn.commit()
                print(f"{hosp_id} [{used}] -> {float(hit['lat']):.4f}, {float(hit['lon']):.4f} | {hit['display_name'][:60]}")
            else:
                print(f"{hosp_id} -> 找不到")


if __name__ == "__main__":
    main()
