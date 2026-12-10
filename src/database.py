"""Download an immutable current snapshot of the NASA Exoplanet Archive TOI table."""
import csv, hashlib, json, sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

TAP = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
AGENT = "TESS-Prioritization-Q1/0.1 academic project"

def download(query, path):
    url = TAP + "?" + urlencode({"query": query, "format": "csv"})
    tmp = path.with_suffix(path.suffix + ".part")
    req = Request(url, headers={"User-Agent": AGENT})
    try:
        with urlopen(req, timeout=180) as response, tmp.open("wb") as out:
            if response.status != 200:
                raise RuntimeError(f"HTTP {response.status}")
            while True:
                block = response.read(1024 * 1024)
                if not block: break
                out.write(block)
        tmp.replace(path)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise
    return url

def checksum(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""): h.update(block)
    return h.hexdigest()

def main():
    root = Path(__file__).resolve().parents[1]
    raw = root / "data/raw/nasa_exoplanet_archive"
    meta = root / "data/metadata"
    reports = root / "results/reports"
    for d in (raw, meta, reports): d.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc); stamp = now.strftime("%Y%m%dT%H%M%SZ")
    data_file = raw / f"toi_{stamp}.csv"
    schema_file = meta / f"toi_schema_{stamp}.csv"
    data_query = "select * from toi order by toi"
    schema_query = "select column_name,datatype,description,unit,ucd from TAP_SCHEMA.columns where table_name='toi'"
    print("[1/4] Descargando esquema TOI..."); schema_url = download(schema_query, schema_file)
    print("[2/4] Descargando instantanea TOI..."); data_url = download(data_query, data_file)
    with data_file.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f); header = next(reader); rows = sum(1 for _ in reader)
    missing = sorted({"toi","tid","tfopwg_disp","ra","dec"} - set(header))
    if rows == 0 or missing: raise RuntimeError(f"Descarga invalida: rows={rows}, faltan={missing}")
    manifest = {"dataset":"NASA Exoplanet Archive TOI","retrieved_at_utc":now.isoformat(),
      "warning":"Current mutable snapshot; not valid alone for historical validation.",
      "query":data_query,"schema_query":schema_query,"request_url":data_url,"schema_url":schema_url,
      "raw_file":data_file.relative_to(root).as_posix(),"schema_file":schema_file.relative_to(root).as_posix(),
      "rows":rows,"columns":len(header),"sha256":checksum(data_file),"schema_sha256":checksum(schema_file),
      "python":sys.version}
    (meta/f"toi_manifest_{stamp}.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    (reports/f"toi_ingestion_{stamp}.txt").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    print("[3/4] Validacion estructural correcta.")
    print("[4/4] Manifiesto y checksum guardados.")
    print(json.dumps({k:manifest[k] for k in ("raw_file","rows","columns","sha256")},indent=2))
if __name__ == "__main__": main()
