#!/usr/bin/env python3
"""HTML report of movies added in the last 12 months, grouped by month, opened in Brave."""

import html
import json
import os
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import quote

from paths import MOVIES_DIR

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CACHE_PATH = DATA_DIR / "movie_probe_cache.json"
REPORT_PATH = DATA_DIR / "movie_stats.html"
VIDEO_EXTS = {".mp4", ".m4v", ".mkv", ".mov", ".avi", ".mpg", ".mpeg", ".wmv", ".flv", ".webm"}
FFPROBE = "/usr/local/bin/ffprobe"
WINDOW = timedelta(days=365)


def find_movies() -> list[Path]:
    movies = []
    for root, dirs, files in os.walk(MOVIES_DIR):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for name in files:
            p = Path(root, name)
            if p.suffix.lower() in VIDEO_EXTS:
                movies.append(p)
    return movies


def added_time(st: os.stat_result) -> datetime:
    """When the file landed in the archive: birth time, falling back to mtime."""
    return datetime.fromtimestamp(getattr(st, "st_birthtime", st.st_mtime))


def recent_movies() -> list[Path]:
    """Movies added within WINDOW, newest first."""
    cutoff = datetime.now() - WINDOW
    dated = [(added_time(p.stat()), p) for p in find_movies()]
    return [p for added, p in sorted(dated, reverse=True) if added >= cutoff]


def probe(path: Path) -> dict:
    """Return duration (seconds) and resolution via ffprobe."""
    try:
        out = subprocess.run(
            [FFPROBE, "-v", "error", "-select_streams", "v:0",
             "-show_entries", "format=duration:stream=width,height",
             "-of", "json", str(path)],
            capture_output=True, text=True, timeout=30,
        ).stdout
        data = json.loads(out or "{}")
        stream = (data.get("streams") or [{}])[0]
        return {
            "duration": float(data.get("format", {}).get("duration") or 0),
            "width": stream.get("width"),
            "height": stream.get("height"),
        }
    except (subprocess.TimeoutExpired, ValueError, json.JSONDecodeError):
        return {"duration": 0, "width": None, "height": None}


def load_cache() -> dict:
    try:
        return json.loads(CACHE_PATH.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def collect() -> list[dict]:
    cache = load_cache()
    cutoff = datetime.now() - WINDOW
    movies, to_probe = [], []
    for p in find_movies():
        st = p.stat()
        added = added_time(st)
        if added < cutoff:
            continue
        key = f"{p}|{st.st_size}|{int(st.st_mtime)}"
        item = {
            "path": p,
            "size": st.st_size,
            "added": added,
            "key": key,
        }
        if key in cache:
            item.update(cache[key])
        else:
            to_probe.append(item)
        movies.append(item)

    if to_probe:
        print(f"Probing {len(to_probe)} new files...")
        with ThreadPoolExecutor(max_workers=8) as pool:
            for item, info in zip(to_probe, pool.map(lambda i: probe(i["path"]), to_probe)):
                item.update(info)

    new_cache = dict(cache)
    for m in movies:
        new_cache[m["key"]] = {k: m.get(k) for k in ("duration", "width", "height")}
    DATA_DIR.mkdir(exist_ok=True)
    CACHE_PATH.write_text(json.dumps(new_cache))
    return movies


def fmt_dur(seconds: float) -> str:
    s = int(round(seconds))
    h, rem = divmod(s, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def fmt_hours(seconds: float) -> str:
    return f"{seconds / 3600:.1f} h"


def fmt_size(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.0f} {unit}" if unit in ("B", "KB") else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.2f} TB"


def res_label(m: dict) -> str:
    h = m.get("height")
    if not h:
        return "?"
    for cutoff, label in ((2160, "4K"), (1080, "1080p"), (720, "720p"), (480, "480p")):
        if h >= cutoff * 0.95:
            return label
    return f"{h}p"


def stat_tile(label: str, value: str) -> str:
    return f'<div class="tile"><div class="v">{value}</div><div class="l">{label}</div></div>'


def render(movies: list[dict]) -> str:
    groups = defaultdict(list)
    for m in movies:
        groups[m["added"].strftime("%Y-%m")].append(m)

    total_dur = sum(m["duration"] for m in movies)
    total_size = sum(m["size"] for m in movies)
    with_dur = [m for m in movies if m["duration"] > 0]
    longest = max(movies, key=lambda m: m["duration"])
    busiest = max(groups.items(), key=lambda kv: len(kv[1]))
    res_counts = defaultdict(int)
    for m in movies:
        res_counts[res_label(m)] += 1
    res_summary = " · ".join(f"{k} {v}" for k, v in sorted(res_counts.items(), key=lambda kv: -kv[1]))

    summary = "".join([
        stat_tile("movies", f"{len(movies):,}"),
        stat_tile("total runtime", fmt_hours(total_dur)),
        stat_tile("total size", fmt_size(total_size)),
        stat_tile("avg length", fmt_dur(total_dur / len(with_dur)) if with_dur else "–"),
        stat_tile("longest", fmt_dur(longest["duration"])),
        stat_tile("months", str(len(groups))),
        stat_tile("busiest month", f'{datetime.strptime(busiest[0], "%Y-%m"):%b %Y} ({len(busiest[1])})'),
    ])

    max_group_dur = max(sum(m["duration"] for m in g) for g in groups.values()) or 1
    sections = []
    for ym in sorted(groups, reverse=True):
        g = sorted(groups[ym], key=lambda m: m["added"], reverse=True)
        g_dur = sum(m["duration"] for m in g)
        g_size = sum(m["size"] for m in g)
        g_with = [m for m in g if m["duration"] > 0]
        g_avg = fmt_dur(g_dur / len(g_with)) if g_with else "–"
        g_long = max(g, key=lambda m: m["duration"])
        bar = 100 * g_dur / max_group_dur
        rows = "".join(
            "<tr>"
            f'<td class="name"><a href="file://{quote(str(m["path"]))}">{html.escape(str(m["path"].relative_to(MOVIES_DIR)))}</a></td>'
            f'<td>{m["added"]:%b %d}</td>'
            f'<td class="num">{fmt_dur(m["duration"]) if m["duration"] else "?"}</td>'
            f'<td class="num">{res_label(m)}</td>'
            f'<td class="num">{fmt_size(m["size"])}</td>'
            "</tr>"
            for m in g
        )
        label = datetime.strptime(ym, "%Y-%m").strftime("%B %Y")
        sections.append(f"""
<details>
  <summary>
    <span class="month">{label}</span>
    <span class="bar"><span style="width:{bar:.1f}%"></span></span>
    <span class="stats">
      <b>{len(g)}</b> movies · <b>{fmt_hours(g_dur)}</b> · avg {g_avg} · longest {fmt_dur(g_long["duration"])} · {fmt_size(g_size)}
    </span>
  </summary>
  <table>
    <thead><tr><th>File</th><th>Added</th><th class="num">Length</th><th class="num">Res</th><th class="num">Size</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
</details>""")

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Movie Stats</title>
<style>
:root {{ --bg:#111317; --panel:#1a1d23; --line:#2a2e36; --text:#e6e8eb; --muted:#8b919c; --accent:#5b9cf5; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--text); font:14px/1.45 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }}
main {{ max-width:1100px; margin:0 auto; padding:32px 16px 64px; }}
h1 {{ font-size:22px; margin:0 0 4px; }}
.sub {{ color:var(--muted); margin-bottom:24px; }}
.tiles {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(140px,1fr)); gap:10px; margin-bottom:12px; }}
.tile {{ background:var(--panel); border:1px solid var(--line); border-radius:8px; padding:12px 14px; }}
.tile .v {{ font-size:20px; font-weight:600; font-variant-numeric:tabular-nums; }}
.tile .l {{ color:var(--muted); font-size:12px; text-transform:uppercase; letter-spacing:.04em; }}
.res {{ color:var(--muted); margin-bottom:28px; font-size:13px; }}
.controls {{ margin-bottom:10px; display:flex; gap:8px; }}
button {{ background:var(--panel); color:var(--text); border:1px solid var(--line); border-radius:6px; padding:5px 10px; cursor:pointer; }}
details {{ background:var(--panel); border:1px solid var(--line); border-radius:8px; margin-bottom:6px; }}
summary {{ display:grid; grid-template-columns:150px 160px 1fr; gap:14px; align-items:center; padding:10px 14px; cursor:pointer; list-style:none; }}
summary::-webkit-details-marker {{ display:none; }}
.month {{ font-weight:600; }}
.bar {{ height:8px; background:var(--line); border-radius:4px; overflow:hidden; }}
.bar span {{ display:block; height:100%; background:var(--accent); }}
.stats {{ color:var(--muted); font-variant-numeric:tabular-nums; }}
.stats b {{ color:var(--text); font-weight:600; }}
table {{ width:100%; border-collapse:collapse; border-top:1px solid var(--line); }}
th, td {{ padding:6px 14px; text-align:left; border-bottom:1px solid var(--line); }}
th {{ color:var(--muted); font-weight:500; font-size:12px; }}
td.num, th.num {{ text-align:right; font-variant-numeric:tabular-nums; white-space:nowrap; }}
td.name {{ word-break:break-all; }}
a {{ color:var(--text); text-decoration:none; }}
a:hover {{ color:var(--accent); }}
@media (max-width:700px) {{ summary {{ grid-template-columns:1fr; gap:6px; }} }}
</style></head>
<body><main>
<h1>Movie Stats</h1>
<div class="sub">{html.escape(str(MOVIES_DIR))} · added in the last 12 months, grouped by month · generated {datetime.now():%b %d %Y %H:%M}</div>
<div class="tiles">{summary}</div>
<div class="res">Resolution: {res_summary}</div>
<div class="controls">
  <button onclick="document.querySelectorAll('details').forEach(d=>d.open=true)">Expand all</button>
  <button onclick="document.querySelectorAll('details').forEach(d=>d.open=false)">Collapse all</button>
</div>
{"".join(sections)}
</main></body></html>
"""


def build_report(open_browser: bool = True) -> int:
    movies = collect()
    if not movies:
        print(f"No movies added in the last 12 months in {MOVIES_DIR}")
        return 1
    REPORT_PATH.write_text(render(movies))
    print(f"Wrote report for {len(movies)} movies to {REPORT_PATH}")
    if open_browser:
        subprocess.run(["open", "-a", "Brave Browser", str(REPORT_PATH)], check=False)
    return 0


def main() -> int:
    return build_report(open_browser="--no-open" not in sys.argv)


if __name__ == "__main__":
    sys.exit(main())
