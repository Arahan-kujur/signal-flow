"""Build report-sized figure assets from the project's own evidence files."""

import csv
import sys
from collections import defaultdict
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = Path(r"c:\Users\Noah\Projects\pp\ARAHAN KUJUR_Personal Project -20260907T043103Z-1-001\ARAHAN KUJUR_Personal Project")
SIM_DIR = ROOT / "Criterion D - Product" / "traffic_sim"
EVIDENCE = SIM_DIR / "evidence"

STRATEGIES = ["fixed-time", "queue-responsive", "vehicle-actuated"]
SCENARIOS = ["Normal", "Peak", "Uneven", "Chaos"]
BEHAVIOURS = [("Rule-following", "Rule-following"), ("Free-left", "Free-left"), ("Real-world", "Realistic")]
COLOURS = ["#1f77b4", "#ff7f0e", "#2ca02c"]


def _results():
    with open(EVIDENCE / "results.csv", newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _bars(ax, groups, values, labels, ylim, label_fmt="{:.1f}"):
    width = 0.27
    for i, strategy in enumerate(STRATEGIES):
        means = [values[(strategy, g)] for g in groups]
        xs = [x + (i - 1) * width for x in range(len(groups))]
        bars = ax.bar(xs, means, width, label=strategy, color=COLOURS[i])
        for bar, mean in zip(bars, means):
            ax.text(bar.get_x() + bar.get_width() / 2, mean + ylim * 0.015, label_fmt.format(mean),
                    ha="center", va="bottom", fontsize=7.5, rotation=90)
    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels(labels)
    ax.set_ylim(0, ylim)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def waiting_graphs() -> None:
    rows = _results()
    by_level, by_mode = defaultdict(list), defaultdict(list)
    for row in rows:
        wait = float(row["average_waiting_time_s"])
        if row["behaviour"] == "Rule-following":
            by_level[(row["strategy"], row["scenario"])].append(wait)
        if row["scenario"] == "Peak":
            by_mode[(row["strategy"], row["behaviour"])].append(wait)
    mean = lambda d: {k: sum(v) / len(v) for k, v in d.items()}

    plt.rcParams.update({"font.family": "Calibri", "font.size": 9.5})
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.6, 2.75), dpi=300,
                               gridspec_kw={"width_ratios": [4, 3]})
    _bars(a, SCENARIOS, mean(by_level), SCENARIOS, 88)
    a.set_title("(a) Each traffic level, Rule-following drivers", fontsize=9.5)
    a.set_xlabel("Traffic level")
    a.set_ylabel("Average waiting time (s)")
    a.legend(title="Signal method", loc="upper left", fontsize=8, title_fontsize=8, frameon=True)
    _bars(b, [k for k, _ in BEHAVIOURS], mean(by_mode), [v for _, v in BEHAVIOURS], 16)
    b.set_title("(b) Each driver mode, Peak traffic", fontsize=9.5)
    b.set_xlabel("Driver mode")
    fig.tight_layout(w_pad=1.5)
    fig.savefig(HERE / "report_graph_waiting.png")
    plt.close(fig)


def junction_layout_small() -> None:
    sys.path.insert(0, str(SIM_DIR))
    from matplotlib.patches import Rectangle
    from sim import config, junction_layout as jl

    colours = {"left": "#2ecc71", "straight": "#3498db", "right": "#e67e22"}
    view = 15.0
    plt.rcParams.update({"font.family": "Calibri", "font.size": 9})
    fig, ax = plt.subplots(figsize=(3.0, 3.0), dpi=300)
    ax.add_patch(Rectangle((-jl.ROAD_HALF, -view), jl.ROAD_HALF * 2, view * 2, color="#2f2f33", zorder=1))
    ax.add_patch(Rectangle((-view, -jl.ROAD_HALF), view * 2, jl.ROAD_HALF * 2, color="#2f2f33", zorder=1))
    ax.add_patch(Rectangle((-jl.JUNCTION_HALF, -jl.JUNCTION_HALF), jl.JUNCTION_HALF * 2,
                           jl.JUNCTION_HALF * 2, color="#3a3a3f", zorder=2))
    for approach in config.APPROACHES:
        for movement in config.MOVEMENTS:
            pts = [p for p in jl.densify(jl.path(approach, movement), 0.4)
                   if abs(p[0]) <= view and abs(p[1]) <= view]
            ax.plot([p[0] for p in pts], [-p[1] for p in pts], color=colours[movement], lw=1.6, zorder=4)
        x, z = jl.STOP_POINT[approach]
        ax.plot([x], [-z], marker="s", color="w", ms=4, zorder=5)
        ax.annotate(approach, (x, -z), textcoords="offset points", xytext=(5, 4),
                    color="w", fontsize=10, weight="bold", zorder=6)
    handles = [plt.Line2D([], [], color=colours[m], lw=2.2, label=m) for m in config.MOVEMENTS]
    ax.legend(handles=handles, loc="upper right", fontsize=8, framealpha=0.9, handlelength=1.4)
    ax.set_xlim(-view, view)
    ax.set_ylim(-view, view)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_facecolor("#4a7a3a")
    fig.tight_layout(pad=0.2)
    fig.savefig(HERE / "report_junction_layout.png")
    plt.close(fig)


def compare_crop() -> None:
    img = Image.open(HERE / "final_compare_chaos.png")
    img.crop((1275, 394, 1909, 762)).save(HERE / "report_compare_chaos_card.png")


def checklist_extract() -> None:
    doc = fitz.open(HERE / "supervisor_checklist.pdf")
    zoom = 200 / 72
    mat = fitz.Matrix(zoom, zoom)

    def clip(page_no: int, rect: tuple, blur_words=()) -> Image.Image:
        page = doc[page_no]
        r = fitz.Rect(*rect)
        pix = page.get_pixmap(matrix=mat, clip=r)
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        for word in blur_words:
            for hit in page.search_for(word):
                if not r.intersects(hit):
                    continue
                box = (
                    int((hit.x0 - r.x0 - 3) * zoom), int((hit.y0 - r.y0 - 2) * zoom),
                    int((hit.x1 - r.x0 + 3) * zoom), int((hit.y1 - r.y0 + 2) * zoom),
                )
                region = im.crop(box).filter(ImageFilter.GaussianBlur(9))
                im.paste(region, box)
        return im

    parts = [
        clip(0, (296, 183, 519, 229), blur_words=("Supervisor",)),
        clip(0, (72, 343, 407, 518)),
        clip(2, (72, 372, 350, 393)),
        clip(2, (350, 372, 457, 393)),
    ]
    gap = 14
    width = max(p.width for p in parts)
    height = sum(p.height for p in parts) + gap * (len(parts) - 1)
    sheet = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(sheet)
    y = 0
    for i, part in enumerate(parts):
        sheet.paste(part, (0, y))
        y += part.height
        if i < len(parts) - 1:
            if i < 2:
                draw.line([(0, y + gap // 2), (width, y + gap // 2)], fill=(150, 150, 150), width=2)
            y += gap
    sheet.save(HERE / "report_checklist_extract.png")


def _pair(left: Image.Image, right: Image.Image, height: int = 300, gap: int = 24) -> Image.Image:
    def scaled(im: Image.Image) -> Image.Image:
        return im.resize((round(im.width * height / im.height), height), Image.LANCZOS)

    a, b = scaled(left), scaled(right)
    out = Image.new("RGB", (a.width + gap + b.width, height), "white")
    out.paste(a, (0, 0))
    out.paste(b, (a.width + gap, 0))
    return out


def wait_before_after() -> None:
    before = Image.open(EVIDENCE / "godot_junction_chaos.png").convert("RGB")
    after = Image.open(HERE / "final_chaos_live_wait.png").convert("RGB")
    _pair(before.crop((15, 196, 450, 344)), before.crop((944, 15, 1265, 209))).save(
        HERE / "report_wait_before.png")
    _pair(after.crop((22, 309, 600, 506)), after.crop((1419, 71, 1920, 278))).save(
        HERE / "report_wait_after.png")


def smart_rows() -> None:
    """The Specific and Measurable rows of the SMART sheet: the letter column beside the answer column.

    The template's instruction column in the middle is left out so the answers stay readable.
    """
    sheet = Image.open(HERE / "smart_sheet_screenshot.png").convert("RGB")
    top, bottom = 16, 283
    letters = sheet.crop((24, top, 169, bottom))
    answers = sheet.crop((434, top, 617, bottom))
    out = Image.new("RGB", (letters.width + answers.width, letters.height), "white")
    out.paste(letters, (0, 0))
    out.paste(answers, (letters.width, 0))
    out.resize((out.width * 2, out.height * 2), Image.LANCZOS).save(HERE / "report_smart_rows.png")


def _listing(lines: list, out_name: str) -> None:
    font = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 30)
    char_w = font.getlength("M")
    line_h = 40
    pad = 26
    width = int(pad * 2 + char_w * max(len(l) for l in lines))
    height = pad * 2 + line_h * len(lines)
    im = Image.new("RGB", (width, height), (247, 247, 247))
    draw = ImageDraw.Draw(im)
    draw.rectangle([0, 0, width - 1, height - 1], outline=(160, 160, 160), width=2)
    for i, line in enumerate(lines):
        draw.text((pad, pad + i * line_h), line, font=font, fill=(0, 0, 0))
    im.save(HERE / out_name)


def _wrap(lines: list, cols: int) -> list:
    out = []
    for l in lines:
        while len(l) > cols:
            cut = l.rfind(" ", 0, cols)
            out.append(l[:cut])
            l = "    " + l[cut + 1:]
        out.append(l)
    return out


def _function_block(path: Path, name: str) -> list:
    lines = path.read_text(encoding="utf-8").splitlines()
    start = next(i for i, l in enumerate(lines) if f"def {name}" in l)
    block = [lines[start]]
    for l in lines[start + 1:]:
        if l.strip().startswith("def ") or (l and not l.startswith(" ")):
            break
        block.append(l)
    while block and not block[-1].strip():
        block.pop()
    indent = len(block[0]) - len(block[0].lstrip())
    return [l[indent:] for l in block]


def drift_test_photo() -> None:
    """Lines 83-95 of test_scenario_rates.py, from a photo of the editor."""
    photo = Image.open(HERE / "fig11_test_photo.png").convert("RGB")
    crop = photo.crop((222, 212, 708, 372))
    crop.resize((crop.width * 2, crop.height * 2), Image.LANCZOS).save(HERE / "report_drift_test_photo.png")


def engine_step_listing() -> None:
    engine = SIM_DIR / "sim" / "engine.py"
    lines = engine.read_text(encoding="utf-8").splitlines()
    doc_end = next(i for i, l in enumerate(lines[1:], start=1) if l.strip() == '"""')
    header = lines[: doc_end + 1]
    _listing(header + ["", "..."] + _function_block(engine, "step"), "report_engine_step.png")


def overlap_listing() -> None:
    text = (EVIDENCE / "overlap_check.txt").read_text(encoding="utf-8").splitlines()
    start = next(i for i, l in enumerate(text) if l.startswith("--- overlap check"))
    keep = [l for l in text[start:] if not l.startswith("longest a car sat")]
    _listing(_wrap(keep, 44), "report_overlap_check.png")


if __name__ == "__main__":
    waiting_graphs()
    junction_layout_small()
    compare_crop()
    checklist_extract()
    smart_rows()
    wait_before_after()
    drift_test_photo()
    engine_step_listing()
    overlap_listing()
    print("done")
