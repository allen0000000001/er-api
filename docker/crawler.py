import os
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

RAW_DIR = Path(os.environ.get("RAW_DIR", "/raw"))
URL = "https://info.nhi.gov.tw/api/inae4000/inae4001s01/SQL0002"
USER_AGENT = os.environ.get("USER_AGENT", "NTUST-student-project")
BODY = b'{"AREA_NO":"","CONT_TYPE":""}'
MINUTES = (2, 17, 32, 47)


def log(msg):
    print(f"{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ} {msg}", flush=True)


def seconds_until_next():
    now = datetime.now(timezone.utc)
    passed = now.minute * 60 + now.second
    for m in MINUTES + (MINUTES[0] + 60,):
        if m * 60 > passed:
            return m * 60 - passed


def fetch():
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    req = urllib.request.Request(
        URL,
        data=BODY,
        method="POST",
        headers={"Content-Type": "application/json", "User-Agent": USER_AGENT},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read()
    path = RAW_DIR / f"{ts}.json"
    path.write_bytes(body)
    return path


def run_import(*paths):
    subprocess.run([sys.executable, "import_raw.py", *map(str, paths)], check=True)


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    log("啟動：先匯入既有的原始檔")
    run_import()
    while True:
        wait = seconds_until_next()
        log(f"下一次抓取在 {wait} 秒後")
        time.sleep(wait)
        try:
            path = fetch()
            run_import(path)
            log(f"完成 {path.name}")
        except Exception as e:
            log(f"失敗：{e!r}")


if __name__ == "__main__":
    main()
