"""Non-destructive quality audit of the newest raw NASA Exoplanet Archive TOI snapshot."""
from __future__ import annotations
import csv, hashlib, json, math, re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

NULLS={"","null","none","nan","--"}
NUMERIC_TYPES={"double","float","real","integer","int","long","short"}

def sha256(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()

def newest(folder, pattern):
    files=sorted(folder.glob(pattern), key=lambda p:p.stat().st_mtime)
    if not files: raise FileNotFoundError(f"No se encontro {pattern} en {folder}")
    return files[-1]

def is_null(v): return v.strip().lower() in NULLS

def to_float(v):
    try:
        x=float(v)
        return x if math.isfinite(x) else None
    except (TypeError,ValueError): return None

def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)

def main():
    root=Path(__file__).resolve().parents[1]
    raw=newest(root/"data/raw/nasa_exoplanet_archive","toi_*.csv")
    manifest=newest(root/"data/metadata","toi_manifest_*.json")
    schema=newest(root/"data/metadata","toi_schema_*.csv")
    meta=json.loads(manifest.read_text(encoding="utf-8"))
    actual=sha256(raw); expected=meta.get("sha256")
    if actual!=expected: raise RuntimeError(f"SHA-256 no coincide: esperado={expected}, actual={actual}")

    with schema.open(encoding="utf-8-sig",newline="") as f:
        schema_rows=list(csv.DictReader(f))
    smap={r.get("column_name",""):r for r in schema_rows}
    with raw.open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f); fields=reader.fieldnames or []
        rows=list(reader)
    n=len(rows)
    if n!=meta.get("rows"): raise RuntimeError(f"Filas no coinciden: manifiesto={meta.get('rows')} lectura={n}")

    audit=[]
    for col in fields:
        vals=[r.get(col,"") for r in rows]
        present=[v for v in vals if not is_null(v)]
        nums=[x for x in map(to_float,present) if x is not None]
        s=smap.get(col,{})
        audit.append({"column":col,"datatype":s.get("datatype",""),"unit":s.get("unit",""),
          "description":s.get("description",""),"rows":n,"present":len(present),"missing":n-len(present),
          "missing_percent":round(100*(n-len(present))/n,4) if n else 0,"unique_present":len(set(present)),
          "numeric_parsed":len(nums),"min":min(nums) if nums else "","max":max(nums) if nums else ""})
    write_csv(root/"results/tables/toi_column_audit.csv",list(audit[0]),audit)
    write_csv(root/"results/tables/toi_missingness.csv",
      ["column","missing","missing_percent","present"],
      sorted(({k:r[k] for k in ("column","missing","missing_percent","present")} for r in audit),key=lambda x:x["missing_percent"],reverse=True))

    disp_col=next((c for c in ("tfopwg_disp","toi_disposition","disposition") if c in fields),None)
    disp=Counter((r.get(disp_col,"").strip() or "<MISSING>") for r in rows) if disp_col else Counter()
    write_csv(root/"results/tables/toi_disposition_counts.csv",["column","value","count","percent"],
      [{"column":disp_col or "NOT_FOUND","value":k,"count":v,"percent":round(100*v/n,4)} for k,v in disp.most_common()])

    duplicate_rows=[]
    for col in ("toi","tid"):
        if col in fields:
            c=Counter(r[col].strip() for r in rows if not is_null(r[col]))
            duplicate_rows += [{"identifier":col,"value":k,"count":v} for k,v in c.items() if v>1]
    write_csv(root/"results/tables/toi_duplicate_audit.csv",["identifier","value","count"],duplicate_rows)

    rules={
      "pl_orbper":lambda x:x<=0,"pl_trandurh":lambda x:x<=0,"pl_trandep":lambda x:x<0,
      "pl_rade":lambda x:x<=0,"st_rad":lambda x:x<=0,"st_teff":lambda x:x<=0,
      "ra":lambda x:not (0<=x<360),"dec":lambda x:not (-90<=x<=90),
    }
    flags=[]
    for col,rule in rules.items():
        if col in fields:
            bad=[]
            for i,r in enumerate(rows,start=2):
                x=to_float(r.get(col,""))
                if x is not None and rule(x): bad.append((i,r.get("toi",""),x))
            for line,toi,x in bad[:1000]: flags.append({"column":col,"csv_line":line,"toi":toi,"value":x,"rule":"basic_physical_range"})
    write_csv(root/"results/tables/toi_physical_range_flags.csv",["column","csv_line","toi","value","rule"],flags)

    key_candidates=["toi","tid","tfopwg_disp","pl_orbper","pl_orbpererr1","pl_orbpererr2","pl_tranmid","pl_tranmiderr1","pl_tranmiderr2","pl_trandurh","pl_trandurherr1","pl_trandurherr2","pl_trandep","pl_rade","pl_radeerr1","pl_radeerr2","st_rad","st_raderr1","st_raderr2","st_tmag"]
    coverage=[]
    for c in key_candidates:
        if c in fields:
            a=next(x for x in audit if x["column"]==c)
            coverage.append({"column":c,"present":a["present"],"missing_percent":a["missing_percent"],"unit":a["unit"],"description":a["description"]})
    write_csv(root/"results/tables/toi_key_parameter_coverage.csv",["column","present","missing_percent","unit","description"],coverage)

    now=datetime.now(timezone.utc).isoformat()
    report=["# TOI data-quality audit","",f"- Generated UTC: `{now}`",f"- Raw file: `{raw.relative_to(root).as_posix()}`",f"- SHA-256 verified: `{actual}`",f"- Rows: **{n}**",f"- Columns: **{len(fields)}**","",
      "## Disposition counts"]
    report += [f"- `{k}`: {v} ({100*v/n:.2f}%)" for k,v in disp.most_common()]
    report += ["","## Key parameter coverage"]
    report += [f"- `{r['column']}`: {r['present']}/{n} present; {r['missing_percent']}% missing; unit `{r['unit']}`" for r in coverage]
    report += ["",f"## Duplicate identifier groups","",f"- Groups flagged: **{len(duplicate_rows)}**","",f"## Basic physical-range flags","",f"- Values flagged: **{len(flags)}**","",
      "## Interpretation constraint","This report describes completeness and basic consistency only. It does not define eligibility, scientific utility, observational cost, or historical availability. No rows were removed and the raw file was not modified."]
    out=root/"results/reports/toi_quality_report.md"; out.write_text("\n".join(report)+"\n",encoding="utf-8")
    run={"generated_at_utc":now,"raw_file":str(raw.relative_to(root)),"raw_sha256":actual,"rows":n,"columns":len(fields),"outputs":["results/tables/toi_column_audit.csv","results/tables/toi_missingness.csv","results/tables/toi_disposition_counts.csv","results/tables/toi_duplicate_audit.csv","results/tables/toi_physical_range_flags.csv","results/tables/toi_key_parameter_coverage.csv","results/reports/toi_quality_report.md"]}
    (root/"results/reports/toi_quality_run.json").write_text(json.dumps(run,indent=2),encoding="utf-8")
    print(json.dumps({"status":"ok","rows":n,"columns":len(fields),"disposition_column":disp_col,"duplicate_groups":len(duplicate_rows),"physical_flags":len(flags),"report":"results/reports/toi_quality_report.md"},indent=2))
if __name__=="__main__": main()
