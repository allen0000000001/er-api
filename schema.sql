-- 醫院基本資料：一家一筆，名稱可以更新
CREATE TABLE hospitals (
    hosp_id    text PRIMARY KEY,
    name       text NOT NULL,
    area_no    text,
    cont_type  text,
    updated_at timestamptz NOT NULL DEFAULT now()
);

-- 每一批抓到的數字：一直累積
CREATE TABLE readings (
    id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    hosp_id      text NOT NULL REFERENCES hospitals (hosp_id),
    batch_at     timestamptz NOT NULL,
    fetched_at   timestamptz NOT NULL,
    wait_see     integer,
    wait_bed     integer,
    wait_general integer,
    wait_icu     integer,
    inform_full  boolean,
    UNIQUE (hosp_id, batch_at)
);
