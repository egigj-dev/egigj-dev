"""Tests for the heatmap: level bucketing and cell placement (run: python3 scripts/test_heatmap.py).

Variables:
  T      - light theme tokens used for rendering
  weeks  - small synthetic calendar: a partial first week starting on Wednesday
"""
import re

from profile_svgs import THEMES, heatmap, levels

T = THEMES["light"]

# levels: zero stays 0; non-zero days split into 4 increasing buckets
assert levels([0, 0, 0]) == [0, 0, 0]
lv = levels([0, 1, 2, 3, 4, 5, 6, 7, 8])
assert lv[0] == 0 and min(lv[1:]) == 1 and max(lv[1:]) == 4, lv
assert lv == sorted(lv), "levels must not decrease as counts grow"

# placement: a week starting on Wednesday puts its first cell in row 3 (Sunday = row 0)
weeks = [[("2026-12-02", 1), ("2026-12-03", 0)],                       # Wed, Thu
         [(f"2026-12-{d:02d}", 5) for d in range(6, 13)]]               # Sun..Sat
svg = heatmap(T, weeks)
cells = re.findall(r'<rect x="(\d+)" y="(\d+)" width="11"', svg)
cells = [c for c in cells if int(c[1]) < 130]                            # drop legend squares
assert len(cells) == 9, len(cells)
assert cells[0] == ("34", str(26 + 3 * 14)), cells[0]                    # Wednesday row
assert cells[2] == ("48", "26"), cells[2]                                # next Sunday, column 2
print("heatmap tests passed")
