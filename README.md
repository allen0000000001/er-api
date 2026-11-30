# er-api

急診即時狀況的後端：每 15 分鐘抓一次健保署「重度級急救責任醫院急診即時訊息」，存進 PostgreSQL，提供查詢 API。
前端網頁在 [er-web](https://github.com/allen0000000001/er-web)。

## 裡面有什麼

| 服務 | 做什麼 |
| --- | --- |
| `db` | PostgreSQL 16。第一次啟動會自動建表，並放入 59 家醫院的地址與座標（`data/hospitals.csv`） |
| `api` | FastAPI，對外開在 8000 port |
| `crawler` | 每小時第 2、17、32、47 分抓一次資料並匯入；第一次啟動會先匯入 `raw/` 裡已有的檔案 |

## 需要

- Docker 與 Docker Compose v2
- 可以連到 `info.nhi.gov.tw` 的網路

## 部署

```bash
git clone https://github.com/allen0000000001/er-api.git
cd er-api
./deploy.sh
```

第一次執行會從 `.env.example` 建立 `.env`，資料庫密碼會自動隨機產生。
請把 `.env` 裡的 `USER_AGENT` 改成自己的聯絡方式，再執行一次 `./deploy.sh`。

確認有沒有跑起來：

```bash
curl http://localhost:8000/api/areas
```

## 設定（.env）

| 變數 | 說明 |
| --- | --- |
| `POSTGRES_PASSWORD` | 資料庫密碼，不要 commit |
| `USER_AGENT` | 爬蟲送給健保署的身分說明，請寫自己的聯絡方式 |
| `API_PORT` | API 對外的 port，預設 8000 |

## API

| 路徑 | 說明 |
| --- | --- |
| `GET /api/areas` | 縣市清單 |
| `GET /api/hospitals?area=01` | 某個縣市的醫院 |
| `GET /api/hospitals?lat=25.04&lng=121.51` | 依位置由近到遠 |
| `GET /docs` | 自動產生的 API 文件 |

## 常用指令

```bash
docker compose logs -f crawler   # 看爬蟲紀錄
docker compose down              # 停止（資料會保留）
```

## 資料來源

- 急診等待人數：衛生福利部中央健康保險署，每 15 分鐘更新
- 醫院地址：健保署「健保特約醫事機構」開放資料
- 醫院座標：© OpenStreetMap 貢獻者，部分手動修正（見 `geo_source` 欄位）
