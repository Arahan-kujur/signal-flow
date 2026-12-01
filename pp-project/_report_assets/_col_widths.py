"""Find table column widths (summing to 17 cm) that make each report table as short as possible.

Simulates Word's greedy line wrapping with Calibri metrics, cell margins of 70 twips and
1 pt / 2 pt paragraph spacing, then searches widths in 0.1 cm steps.
"""
import itertools
import sys
from functools import lru_cache
from pathlib import Path

from PIL import ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _write_pp_report as r  # noqa: E402

FONTS = {False: r"C:\Windows\Fonts\calibri.ttf", True: r"C:\Windows\Fonts\calibrib.ttf"}
TOTAL = 17.0
MARGIN = 2 * 70 / 567
PARA_GAP = 3 / 72 * 2.54
CELL_PAD = 2 * 70 / 567


@lru_cache(maxsize=None)
def font(bold):
    return ImageFont.truetype(FONTS[bold], 1000)


def text_cm(text, size, bold):
    return font(bold).getlength(text) / 1000 * size / 72 * 2.54


@lru_cache(maxsize=None)
def lines(text, size, bold, width_tenths):
    avail = width_tenths / 10 - MARGIN
    total = 0
    for para in text.split("\n"):
        count, line = 1, ""
        for word in para.split():
            trial = f"{line} {word}" if line else word
            if line and text_cm(trial, size, bold) > avail:
                count += 1
                line = word
            else:
                line = trial
        total += count
    return total, len(text.split("\n"))


def cell_height(text, size, bold, width_tenths):
    n_lines, n_paras = lines(text, size, bold, width_tenths)
    return n_lines * 1.2207 * size / 72 * 2.54 + n_paras * PARA_GAP


def table_height(headers, rows, widths, size, header_size):
    tenths = [round(w * 10) for w in widths]
    height = max(cell_height(h, header_size, True, t) for h, t in zip(headers, tenths)) + CELL_PAD
    for row in rows:
        height += max(cell_height(r.fill(v), size, c == 0, t) for c, (v, t) in enumerate(zip(row, tenths))) + CELL_PAD
    return height


def min_width(texts, size, bold):
    return max(text_cm(w, size, bold) for t in texts for w in r.fill(t).split()) + MARGIN + 0.1


def optimise(name, headers, rows, size, header_size, first_range):
    cols = len(headers)
    mins = [max(min_width([row[c] for row in rows], size, c == 0), min_width([headers[c]], header_size, True))
            for c in range(cols)]
    best = None
    steps = [x / 10 for x in range(15, 121)]
    for first in first_range:
        if first < mins[0]:
            continue
        for middle in itertools.product(steps, repeat=cols - 2):
            last = round(TOTAL - first - sum(middle), 1)
            widths = [first, *middle, last]
            if any(w < m for w, m in zip(widths, mins)):
                continue
            h = table_height(headers, rows, widths, size, header_size)
            if best is None or h < best[0]:
                best = (h, widths)
    h, widths = best
    print(f"{name}: {h:.1f} cm of table ({h / 25.7:.2f} pages); widths {widths}; minimum widths {[round(m, 2) for m in mins]}")


optimise("SC 9pt", r.SC_HEADERS, r.SC_ROWS, 9, 9, [x / 10 for x in range(20, 34)])
optimise("EVAL 11pt", r.EVAL_HEADERS, r.EVAL_ROWS, 11, 11, [x / 10 for x in range(24, 34)])
