COPY hospitals (hosp_id, name, full_name, address, lat, lng, geo_source)
FROM '/seed/hospitals.csv' WITH (FORMAT csv, HEADER true);
