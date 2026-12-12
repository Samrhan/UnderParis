"""Overpass client with an immutable cache.

Rules (CONSIGNE section 5):
  - a single query at a time (file lock), delay >= 5 s between queries;
  - each raw response is written only once to data/raw/osm/<nom>.json,
    with <nom>.json.sha256 and the query in <nom>.overpassql; never modified;
  - if the file exists, it is not downloaded again;
  - 429/504/runtime error: wait then retry (3 attempts on the main
    server), then one attempt per mirror; complete failure -> recorded, we continue.

Read-only: no writing to OpenStreetMap.
"""
from __future__ import annotations

import fcntl
import hashlib
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw" / "osm"

USER_AGENT = "underparis-v0"
ENDPOINT = "https://overpass-api.de/api/interpreter"
MIRRORS = [
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]
DELAY_MIN_S = 20.0           # >= 5 s required; the main server returns 502 below ~15 s
MAIN_TRIALS = 3
EXPECTATIONS_S = [30.0, 90.0]          # wait before the 2nd then the 3rd attempt
TIMEOUT_HTTP_S = 420

_FILE_LOCK = RAW_DIR / ".overpass.lock"
_FILE_CLOCK = RAW_DIR / ".overpass.last"
_FILE_FAILURES = RAW_DIR / "_echecs.jsonl"


class OverpassFailure(RuntimeError):
    """The query could not be obtained from any server."""


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def paths(display_name: str) -> dict[str, Path]:
    return {
        "json": RAW_DIR / f"{display_name}.json",
        "sha": RAW_DIR / f"{display_name}.json.sha256",
        "ql": RAW_DIR / f"{display_name}.overpassql",
        "meta": RAW_DIR / f"{display_name}.meta.json",
    }


def in_cache(display_name: str) -> bool:
    return paths(display_name)["json"].exists()


def _attendre_delay() -> None:
    """Guarantees DELAY_MIN_S since the end of the previous query (even from another process)."""
    if _FILE_CLOCK.exists():
        try:
            last = float(_FILE_CLOCK.read_text().strip())
        except ValueError:
            last = 0.0
        rest = DELAY_MIN_S - (time.time() - last)
        if rest > 0:
            time.sleep(rest)


def _mark_end() -> None:
    _FILE_CLOCK.write_text(f"{time.time():.3f}")


def _trial(url: str, query: str) -> tuple[bytes | None, str]:
    """One HTTP attempt. Returns (content, diagnosis); content None on failure."""
    _attendre_delay()
    try:
        r = requests.post(url, data={"data": query},
                          headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
                          timeout=TIMEOUT_HTTP_S)
    except requests.RequestException as exc:
        _mark_end()
        return None, f"exception {type(exc).__name__}: {exc}"[:300]
    _mark_end()
    if r.status_code != 200:
        return None, f"HTTP {r.status_code}"
    content = r.content
    try:
        doc = json.loads(content)
    except ValueError:
        text = re.sub(r"<[^>]+>", " ", content.decode("utf-8", "replace"))
        m = re.search(r"(Error\s*:.*)", text, re.S)
        return None, "non-JSON response: " + " ".join((m.group(1) if m else text).split())[:240]
    if "elements" not in doc:
        return None, "JSON sans 'elements'"
    remark = doc.get("remark", "")
    if remark and ("error" in remark.lower() or "timed out" in remark.lower()):
        return None, f"Overpass remark: {remark}"[:300]
    return content, "ok"


def _note_failure(display_name: str, journal: list[dict]) -> None:
    with _FILE_FAILURES.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"display_name": display_name, "date": datetime.now(timezone.utc).isoformat(),
                            "trials": journal}, ensure_ascii=False) + "\n")


def query(display_name: str, ql: str, *, verbeux: bool = True) -> dict:
    """Returns the Overpass JSON of the query `ql`, from the cache or the network.

    Raises OverpassEchec if no server answered (the failure is recorded in
    data/raw/osm/_echecs.jsonl). Raises ValueError if a cache with the same name exists
    for a different query: a raw file is never replaced, another name is needed.
    """
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    p = paths(display_name)
    ql = ql.strip() + "\n"
    if p["json"].exists():
        if p["ql"].exists() and p["ql"].read_text(encoding="utf-8") != ql:
            raise ValueError(f"cache {display_name}.json obtained with another query; "
                             "change the name rather than overwrite a raw file")
        raw = p["json"].read_bytes()
        if p["sha"].exists():
            expected = p["sha"].read_text().split()[0]
            if _sha256(raw) != expected:
                raise ValueError(f"hash of {display_name}.json differs from {display_name}.json.sha256")
        if verbeux:
            print(f"[overpass] {display_name} : cache ({len(raw) / 1e6:.2f} Mo)")
        return json.loads(raw)

    with _FILE_LOCK.open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)          # a single query at a time
        try:
            journal: list[dict] = []
            plan = [(ENDPOINT, a) for a in [0.0] + EXPECTATIONS_S[:MAIN_TRIALS - 1]]
            plan += [(m, 10.0) for m in MIRRORS]
            content, url_ok = None, None
            for url, waiting in plan:
                if waiting:
                    time.sleep(waiting)
                t0 = time.time()
                content, diag = _trial(url, ql)
                journal.append({"url": url, "diagnostic": diag,
                                "duration_s": round(time.time() - t0, 1)})
                if verbeux:
                    print(f"[overpass] {display_name} : {url.split('/')[2]} -> {diag} "
                          f"({time.time() - t0:.0f} s)")
                if content is not None:
                    url_ok = url
                    break
            if content is None:
                _note_failure(display_name, journal)
                raise OverpassFailure(f"{display_name} : " + " | ".join(j["diagnostic"] for j in journal))
            p["ql"].write_text(ql, encoding="utf-8")
            p["json"].write_bytes(content)
            p["sha"].write_text(f"{_sha256(content)}  {display_name}.json\n")
            doc = json.loads(content)
            p["meta"].write_text(json.dumps({
                "display_name": display_name, "url": url_ok,
                "date_download": datetime.now(timezone.utc).isoformat(),
                "sha256": _sha256(content), "octets": len(content),
                "osm_base": doc.get("osm3s", {}).get("timestamp_osm_base"),
                "generateur": doc.get("generator"),
                "license": "ODbL 1.0, © les contributeurs d'OpenStreetMap",
                "trials": journal,
            }, ensure_ascii=False, indent=1), encoding="utf-8")
            return doc
        finally:
            fcntl.flock(lock, fcntl.LOCK_A)


def meta(display_name: str) -> dict:
    p = paths(display_name)["meta"]
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def failures() -> list[dict]:
    if not _FILE_FAILURES.exists():
        return []
    return [json.loads(l) for l in _FILE_FAILURES.read_text(encoding="utf-8").splitlines() if l]
