"""R-48: compare our copy of the dataset with every version on the public Mendeley Data record.

Steps (each writes to reports/tables/):
    manifest  list every file of each version through the public API (path, size, SHA-256) and hash our copy
              -> phase4_dataset_manifest.csv (one row per path: our hash, v1 hash, v2 hash, equal flags)
    download  download each version's files into data/external/mendeley_v<k>/ and verify the SHA-256;
              a file whose bytes were already downloaded for another version (same hash) is copied locally
              -> phase4_dataset_download_log.csv
    rows      for the files used in modelling: row-level differences per sector (rows added / removed,
              changed values per column), our copy vs each version -> phase4_dataset_rowdiff.csv

Our copy (configs/paths.yaml dataset_root) is only read, never modified. Downloaded files are only read
as CSV / text, never executed.

Usage:
    python -m src.data.compare_versions --config configs/dataset_versions.yaml --step manifest
    python -m src.data.compare_versions --config configs/dataset_versions.yaml --step download
    python -m src.data.compare_versions --config configs/dataset_versions.yaml --step rows
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.utils import PROJECT_ROOT, load_config


def _get_json(cfg: dict, url: str) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": cfg["user_agent"]})
    with urllib.request.urlopen(req, timeout=cfg["timeout_s"]) as r:
        return json.loads(r.read().decode("utf-8"))


def sha256(path: Path, chunk: int = 1 << 20) -> str:
    """SHA-256 of a file, read in chunks."""
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for b in iter(lambda: fh.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def remote_manifest(cfg: dict, version: int) -> pd.DataFrame:
    """Every file of one version: relative path (folder names joined), size, SHA-256, download URL."""
    base = f"{cfg['api_base']}/{cfg['record_id']}"
    folders = _get_json(cfg, f"{base}/folders/{version}")
    by_id = {f["id"]: f for f in folders}

    def path_of(fid: str) -> str:
        parts = []
        while fid in by_id:
            parts.append(by_id[fid]["name"])
            fid = by_id[fid].get("parent_id", "")          # top-level folders have no parent_id
        return "/".join(reversed(parts))

    rows = []
    for fid in ["root"] + list(by_id):
        for f in _get_json(cfg, f"{base}/files?folder_id={fid}&version={version}"):
            folder = "" if fid == "root" else path_of(fid)
            cd = f["content_details"]
            rows.append({"path": f"{folder}/{f['filename']}".lstrip("/"), "size": cd["size"],
                         "sha256": cd["sha256_hash"], "url": cd["download_url"], "file_id": f["id"]})
    return pd.DataFrame(rows).sort_values("path").reset_index(drop=True)


def local_manifest(root: Path) -> pd.DataFrame:
    rows = [{"path": p.relative_to(root).as_posix(), "size": p.stat().st_size, "sha256": sha256(p)}
            for p in sorted(root.rglob("*")) if p.is_file()]
    return pd.DataFrame(rows)


def step_manifest(cfg: dict) -> pd.DataFrame:
    T = cfg["paths"]["tables_dir"]
    ours = local_manifest(cfg["paths"]["dataset_root"]).rename(columns={"size": "size_ours", "sha256": "sha256_ours"})
    out = ours
    for v in cfg["versions"]:
        m = remote_manifest(cfg, v)
        m.to_csv(T / f"phase4_dataset_remote_v{v}.csv", index=False)
        out = out.merge(m[["path", "size", "sha256"]].rename(columns={"size": f"size_v{v}", "sha256": f"sha256_v{v}"}),
                        on="path", how="outer")
    for v in cfg["versions"]:
        out[f"ours_equals_v{v}"] = out["sha256_ours"].notna() & (out["sha256_ours"] == out[f"sha256_v{v}"])
    if len(cfg["versions"]) == 2:
        a, b = cfg["versions"]
        out[f"v{a}_equals_v{b}"] = out[f"sha256_v{a}"].notna() & (out[f"sha256_v{a}"] == out[f"sha256_v{b}"])
    out = out.sort_values("path").reset_index(drop=True)
    out.to_csv(T / "phase4_dataset_manifest.csv", index=False)
    pd.set_option("display.width", 250)
    flags = [c for c in out.columns if "equals" in c]
    print(out[["path", "size_ours"] + [f"size_v{v}" for v in cfg["versions"]] + flags].to_string())
    print({c: f"{int(out[c].sum())}/{len(out)}" for c in flags})
    return out


def step_download(cfg: dict) -> pd.DataFrame:
    T = cfg["paths"]["tables_dir"]
    ext = PROJECT_ROOT / cfg["external_dir"]
    have: dict[str, Path] = {}          # sha256 -> first verified local copy
    log = []
    for v in cfg["versions"]:
        m = pd.read_csv(T / f"phase4_dataset_remote_v{v}.csv")
        dest_root = ext / f"mendeley_v{v}"
        for r in m.itertuples():
            dest = dest_root / Path(r.path)
            dest.parent.mkdir(parents=True, exist_ok=True)
            how = "already present"
            if not (dest.exists() and sha256(dest) == r.sha256):
                if r.sha256 in have:
                    shutil.copyfile(have[r.sha256], dest)
                    how = f"copied (same SHA-256 as {have[r.sha256].relative_to(ext).as_posix()})"
                else:
                    tmp = dest.with_suffix(dest.suffix + ".part")
                    req = urllib.request.Request(r.url, headers={"User-Agent": cfg["user_agent"]})
                    with urllib.request.urlopen(req, timeout=cfg["timeout_s"]) as resp, tmp.open("wb") as fh:
                        shutil.copyfileobj(resp, fh, cfg["chunk_bytes"])
                    tmp.replace(dest)
                    how = "downloaded"
            got = sha256(dest)
            have.setdefault(got, dest)
            log.append({"version": v, "path": r.path, "size": dest.stat().st_size, "how": how,
                        "sha256_verified": got == r.sha256})
            print(log[-1], flush=True)
    out = pd.DataFrame(log)
    out.to_csv(T / "phase4_dataset_download_log.csv", index=False)
    print("all verified:", bool(out["sha256_verified"].all()))
    return out


def _frame_diff(a: pd.DataFrame, b: pd.DataFrame, key: str, atol: float) -> dict[str, Any]:
    """Row and value differences of b relative to a, aligned on ``key``."""
    ka, kb = set(a[key]), set(b[key])
    rec: dict[str, Any] = {"rows_ours": len(a), "rows_other": len(b), "rows_only_ours": len(ka - kb),
                           "rows_only_other": len(kb - ka), "dup_keys_ours": int(a[key].duplicated().sum()),
                           "dup_keys_other": int(b[key].duplicated().sum()),
                           "cols_only_ours": ";".join(sorted(set(a.columns) - set(b.columns))),
                           "cols_only_other": ";".join(sorted(set(b.columns) - set(a.columns)))}
    common = sorted(ka & kb)
    A = a.drop_duplicates(key).set_index(key).loc[common]
    B = b.drop_duplicates(key).set_index(key).loc[common]
    changed = {}
    for c in [c for c in A.columns if c in B.columns]:
        x, y = A[c], B[c]
        if pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y):
            xv, yv = x.to_numpy(float), y.to_numpy(float)
            same = (np.isnan(xv) & np.isnan(yv)) | (np.abs(xv - yv) <= atol)
        else:
            same = (x.isna() & y.isna()) | (x.astype(str) == y.astype(str))
            same = same.to_numpy()
        n = int((~same).sum())
        if n:
            changed[c] = n
    rec["changed_cells"] = sum(changed.values())
    rec["changed_by_column"] = "; ".join(f"{k}={v}" for k, v in changed.items())
    return rec


def step_rows(cfg: dict) -> pd.DataFrame:
    T = cfg["paths"]["tables_dir"]
    ours_root = cfg["paths"]["dataset_root"]
    ext = PROJECT_ROOT / cfg["external_dir"]
    rows = []
    for v in cfg["versions"]:
        other_root = ext / f"mendeley_v{v}"
        for spec in cfg["row_level"]:
            for s in cfg["sectors"]:
                rel = spec["pattern"].format(s=s)
                pa, pb = ours_root / rel, other_root / rel
                rec = {"version": v, "file": rel, "sector": s}
                if not pb.exists():
                    rows.append(rec | {"note": "not in this version"})
                    continue
                if sha256(pa) == sha256(pb):
                    rows.append(rec | {"note": "identical bytes", "changed_cells": 0, "rows_only_ours": 0,
                                       "rows_only_other": 0})
                    continue
                rows.append(rec | {"note": "bytes differ"} | _frame_diff(pd.read_csv(pa), pd.read_csv(pb),
                                                                         spec["key"], cfg["float_atol"]))
        rel = cfg["row_level_events"]
        pa, pb = ours_root / rel, other_root / rel
        rec = {"version": v, "file": rel, "sector": "all"}
        if pb.exists() and sha256(pa) != sha256(pb):
            a, b = pd.read_csv(pa), pd.read_csv(pb)
            a["_k"] = a.astype(str).agg("|".join, axis=1)
            b["_k"] = b.astype(str).agg("|".join, axis=1)
            rec |= {"note": "bytes differ", "rows_ours": len(a), "rows_other": len(b),
                    "rows_only_ours": len(set(a["_k"]) - set(b["_k"])), "rows_only_other": len(set(b["_k"]) - set(a["_k"]))}
        else:
            rec |= {"note": "identical bytes" if pb.exists() else "not in this version"}
        rows.append(rec)
    out = pd.DataFrame(rows)
    out.to_csv(T / "phase4_dataset_rowdiff.csv", index=False)
    pd.set_option("display.width", 250)
    print(out.to_string())
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", required=True)
    ap.add_argument("--step", required=True, choices=["manifest", "download", "rows"])
    args = ap.parse_args()
    cfg = load_config(args.config)
    {"manifest": step_manifest, "download": step_download, "rows": step_rows}[args.step](cfg)


if __name__ == "__main__":
    main()
