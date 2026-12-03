import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "commands"))

import pager  # noqa: E402
import popular_pager  # noqa: E402


ROWS = [
    ["2025-12-30 10:00:00", "a.jpg", "/p/a.jpg", "s"],
    ["2025-12-30 10:00:00", "a.jpg", "/p/a.jpg", "s"],
    ["2025-12-30 10:00:00", "a.jpg", "/p/a.jpg", "s"],
    ["2026-01-02 10:00:00", "b.jpg", "/p/b.jpg", "s"],
    ["2026-01-03 10:00:00", "b.jpg", "/p/b.jpg", "s"],
    ["2026-01-04 10:00:00", "c.jpg", "/p/c.jpg", "s"],
    ["2026-01-04 10:00:00", "gone.jpg", "/p/gone.jpg", "s"],
    ["2026-01-05 10:00:00", "gone.jpg", "/p/gone.jpg", "s"],
]


def exists(p):
    return p != "/p/gone.jpg"


def test_rank_all_time_skips_missing_files():
    images, counts = popular_pager.rank_images(ROWS, exists=exists)
    assert images == ["/p/a.jpg", "/p/b.jpg", "/p/c.jpg"]
    assert counts["/p/a.jpg"] == 3


def test_rank_this_year_only_counts_views_since_jan_1():
    images, _ = popular_pager.rank_images(ROWS, since="2026-01-01", exists=exists)
    assert images == ["/p/b.jpg", "/p/c.jpg"]


def test_pick_page_resets_daily_and_wraps():
    assert pager.pick_page({"date": "2026-11-26", "page": 3}, "2026-11-26", 10) == 3
    assert pager.pick_page({"date": "2026-11-25", "page": 3}, "2026-11-26", 10) == 0
    assert pager.pick_page({"date": "2026-11-26", "page": 12}, "2026-11-26", 10) == 2
