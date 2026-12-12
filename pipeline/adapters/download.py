"""Download with cache, SHA-256 hash and strict compliance with robots.txt.

Rules (CONSIGNE.md, sections 2 and 5):
- each file goes into data/raw/<source_id>/ (or data/private/<source_id>/);
- a <nom>.sha256 file and a <nom>.meta.json file accompany it;
- a file already present is never downloaded again or modified;
- the host's robots.txt is read (and kept in data/raw/_robots/) before any
  download; a disallowed URL raises RobotsInterdit, with no possible override
  from the code (lifting this rule is a user decision, to be recorded
  in DECISIONS.md);
- robots.txt returning 404: no rule; 401/403/5xx or unreadable: host considered
  closed (RFC 9309);
- Crawl-delay respected; generic User-Agent, with no personal data.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import time
from pathlib import Path
from urllib.parse import urlsplit

import requests

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PRIVATE = ROOT / "data" / "private"
INTERIM = ROOT / "data" / "interim"
UA = "UnderParis-V0-research/0.1 (python-requests)"
UA_TOKEN = "underparis-v0-research"
_ROBOTS: dict[str, "Robots"] = {}
_LAST: dict[str, float] = {}


class RobotsForbidden(Exception):
    pass


def session() -> requests.Session:
    s = requests.Session()
    s.headers["User-Agent"] = UA
    return s


class Robots:
    """Minimal robots.txt parser (RFC 9309: groups, Allow/Disallow, * and $)."""

    def __init__(self, text: str | None, status: str):
        self.status = status
        self.closed = text is None
        self.rules: list[tuple[bool, str]] = []
        self.crawl_delay: float | None = None
        if text is None:
            return
        groups: list[tuple[list[str], list[tuple[str, str]]]] = []
        agents: list[str] = []
        lines: list[tuple[str, str]] = []
        last_was_agent = False
        for raw in text.splitlines():
            line = raw.split("#", 1)[0].strip()
            if ":" not in line:
                continue
            key, val = (x.strip() for x in line.split(":", 1))
            key = key.lower()
            if key == "user-agent":
                if not last_was_agent and (agents or lines):
                    groups.append((agents, lines))
                    agents, lines = [], []
                agents.append(val.lower())
                last_was_agent = True
            elif key in ("allow", "disallow", "crawl-delay"):
                lines.append((key, val))
                last_was_agent = False
        if agents or lines:
            groups.append((agents, lines))
        chosen = [g for g in groups if any(a != "*" and a in UA_TOKEN for a in g[0])]
        if not chosen:
            chosen = [g for g in groups if "*" in g[0]]
        for _, ls in chosen:
            for key, val in ls:
                if key == "crawl-delay":
                    try:
                        self.crawl_delay = float(val)
                    except ValueError:
                        pass
                elif val:
                    self.rules.append((key == "allow", val))

    @staticmethod
    def _rationale(rule: str) -> re.Pattern:
        end = rule.endswith("$")
        body = rule[:-1] if end else rule
        rx = "".join(".*" if c == "*" else re.escape(c) for c in body)
        return re.compile("^" + rx + ("$" if end else ""))

    def allowed(self, url: str) -> bool:
        if self.closed:
            return False
        p = urlsplit(url)
        path = (p.path or "/") + ("?" + p.query if p.query else "")
        best: tuple[int, bool] | None = None
        for allow, rule in self.rules:
            if self._rationale(rule).match(path):
                cand = (len(rule), allow)
                if best is None or cand > best:
                    best = cand
        return True if best is None else best[1]


def robots_host(url: str) -> Robots:
    p = urlsplit(url)
    host = f"{p.scheme}://{p.netloc}"
    if host in _ROBOTS:
        return _ROBOTS[host]
    folder = RAW / "_robots"
    folder.mkdir(parents=True, exist_ok=True)
    cache = folder / (p.netloc.replace(":", "_") + ".txt")
    fstatut = cache.with_suffix(".statut")
    if fstatut.exists():
        status = fstatut.read_text().strip()
        text = cache.read_text(errors="replace") if cache.exists() else None
    else:
        text = None
        try:
            r = session().get(host + "/robots.txt", timeout=30)
            status = str(r.status_code)
            if r.status_code == 200:
                if "<html" in r.text[:1000].lower():
                    text, status = "", "200-html (not a robots.txt, no rule)"
                else:
                    text = r.text
            elif 400 <= r.status_code < 500 and r.status_code not in (401, 403):
                text = ""  # no robots.txt: no rule
            # 401/403/5xx: text stays None => host closed
        except requests.RequestException as e:
            status = f"erreur {type(e).__name__}"
        if text is not None:
            cache.write_text(text)
        fstatut.write_text(status + "\n")
    _ROBOTS[host] = Robots(text, status)
    return _ROBOTS[host]


def robots(url: str) -> tuple[bool, str]:
    """Returns (allowed, diagnosis) for the URL according to the host's robots.txt."""
    rb = robots_host(url)
    if rb.closed:
        return False, f"robots.txt unreachable ({rb.status}): host considered closed"
    ok = rb.allowed(url)
    return ok, "allowed" if ok else "forbidden by robots.txt"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def download(
    url: str,
    source_id: str,
    display_name: str,
    *,
    private: bool = False,
    params: dict | None = None,
    delay: float = 1.0,
    timeout: int = 600,
    trials: int = 3,
    headers: dict | None = None,
    verify: bool = True,
) -> Path:
    """Downloads url to data/raw/<source_id>/<nom> (cache). Returns the path."""
    folder = (PRIVATE if private else RAW) / source_id
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / display_name
    if target.exists() and target.with_name(display_name + ".sha256").exists():
        return target
    complete = requests.Request("GET", url, params=params).prepare().url
    ok, diag = robots(complete)
    if not ok:
        raise RobotsForbidden(f"{complete} : {diag}")
    delay = max(delay, robots_host(complete).crawl_delay or 0)
    host = urlsplit(url).netloc
    last_err: Exception | None = None
    for i in range(trials):
        waiting = delay - (time.time() - _LAST.get(host, 0))
        if waiting > 0:
            time.sleep(waiting)
        try:
            s = session()
            if headers:
                s.headers.update(headers)
            # redirects followed by hand: each hop must be allowed by robots.txt
            # BEFORE it is requested
            address = complete
            for _ in range(6):
                r = s.get(address, timeout=timeout, stream=True, verify=verify, allow_redirects=False)
                if r.is_redirect or r.is_permanent_redirect:
                    next = requests.compat.urljoin(address, r.headers.get("Location", ""))
                    r.close()
                    ok2, diag2 = robots(next)
                    if not ok2:
                        raise RobotsForbidden(f"{next} (redirection depuis {address}) : {diag2}")
                    address = next
                    continue
                break
            else:
                raise requests.TooManyRedirects(f"too many redirects: {complete}")
            with r:
                _LAST[host] = time.time()
                r.raise_for_status()
                tmp = target.with_name(display_name + ".part")
                with open(tmp, "wb") as f:
                    for block in r.iter_content(1 << 20):
                        f.write(block)
                tmp.rename(target)
                meta = {
                    "url": r.url,
                    "date_download": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                    "http_status": r.status_code,
                    "content_type": r.headers.get("Content-Type"),
                    "last_modified": r.headers.get("Last-Modified"),
                    "size": target.stat().st_size,
                }
            hash = sha256_file(target)
            meta["sha256"] = hash
            target.with_name(display_name + ".sha256").write_text(f"{hash}  {display_name}\n")
            target.with_name(display_name + ".meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
            return target
        except requests.RequestException as e:
            last_err = e
            _LAST[host] = time.time()
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"failed after {trials} attempts: {complete}: {last_err}")


def meta(path: Path) -> dict:
    m = path.with_name(path.name + ".meta.json")
    return json.loads(m.read_text()) if m.exists() else {}


def sha(path: Path) -> str | None:
    f = path.with_name(path.name + ".sha256")
    return f.read_text().split()[0] if f.exists() else None
