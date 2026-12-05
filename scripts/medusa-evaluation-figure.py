"""
Square evaluation summary for the Medusa blog post.

Three rows of the paper's evaluation figures (SecurED comparison, schema
matching, imputation), Semi-honest | Malicious columns labeled once on top.
Data loading and per-panel drawing are the artifact's own (medusa-artifact
branch, scripts/edit-distance), so every point is the paper's; only the layout
and fonts change. Output is SVG with live text, so the website's font is used.

Regenerate (from the site root; leaves ~/secrecy-private's checkout alone):
  D=$(mktemp -d)
  git -C ~/secrecy-private archive medusa-artifact scripts/edit-distance | tar -x -C "$D"
  python3 -I scripts/medusa-evaluation-figure.py "$D/scripts/edit-distance" \
      content/posts/medusa/evaluation.svg
"""

import re
import sys
from pathlib import Path

ART = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
sys.path.insert(0, str(ART))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter

import plotting_format as pf
import data_loader as dl
from bandwidth_common import format_mb
from plotting_format import COLORS, PALETTE
import plot_common as pc
from plot_common import (NETWORK_STYLE, annotate_pair, draw_merged_panel,
                         load_bandwidth, load_runtimes, register_points,
                         style_merged_axes, place_pair_labels)

# ---- Website look: sans-serif live text, grays, transparent background ------
INK = "#333333"          # --color-neutral-800, the site's heading color
MUTED = "#777777"        # --text-muted
pf.PLOT_PARAMS.clear()   # merged_figure is not used; keep rcParams ours
plt.rcParams.update({
    "text.usetex": False,
    "font.family": "sans-serif",
    # Layout metrics only: the SVG's font-family is rewritten to the site's.
    "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
    "svg.fonttype": "none",
    "svg.hashsalt": "medusa-evaluation",  # same ids on every run
    "font.size": 9,
    "axes.labelsize": 9,
    "axes.titlesize": 10.5,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 8,
    "text.color": INK,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "axes.edgecolor": INK,
    "lines.markersize": 4,
    "savefig.transparent": True,
})
LABEL_FS = 6.8           # bandwidth boxes
pc.PAIR_BBOX = dict(boxstyle="round,pad=0.18", facecolor="white",
                    edgecolor="0.65", linewidth=0.3, alpha=0.95)

SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def pow10(y, _):
    """10^k with Unicode superscripts, so the tick stays plain text."""
    return "10" + str(int(round(np.log10(y)))).translate(SUP)


def finish_axes(ax):
    for s in ax.spines.values():
        s.set_color(INK)
        s.set_linewidth(0.7)
    if ax.get_yscale() == "log":
        ax.yaxis.set_major_formatter(FuncFormatter(pow10))


# ---- Row 1: Medusa-Viper vs. SecurED (vector-comparison/plot.py) -----------
VC = ART / "data" / "vector-comparison"
VC_SIZES = [1000, 2000, 3000, 4000]
VC_MODES = {"GC": "above", "ours": "below"}
VC_SERIES = [
    ("SS",   "SecurED (SS)", "o", COLORS["securED_ss"]),
    ("GC",   "SecurED (GC)", "s", COLORS["securED_gc"]),
    ("ours", "Medusa-Viper", "^", COLORS["ours"]),
]


def draw_vector(ax, security, ylabel):
    runtimes = load_runtimes(VC / f"securED-{security}.json")
    runtimes.update(load_runtimes(VC / f"secure-edit-distance-{security}.json"))
    bandwidth = load_bandwidth(VC / f"bandwidth-{security}.json", "m")
    draw_merged_panel(ax, runtimes, VC_SERIES, VC_SIZES, "Size", ylabel=ylabel,
                      bandwidth=bandwidth, modes=VC_MODES, fontsize=LABEL_FS)


# ---- Row 2: stable matching (schema-matching/plot.py) ----------------------
SM = ART / "data" / "schema-matching"
SM_CASES = [
    ("mondal-lookup",  "Mondal et al.",  "o", COLORS["mondal"]),
    ("chothia-table",  "Chothia et al.", "s", COLORS["chothia_table"]),
    ("chothia-vector", "Medusa",         "^", COLORS["chothia_vector"]),
]
SM_LABELS = {"Initialization", "Stable Matching Loop", "Extract Matching",
             "Stable Matching"}
SM_NUDGES = {("malicious", "chothia-table"): (-16.0, 0.0),
             ("malicious", "mondal-lookup"): (6.0, 0.0)}
SM_X_MARGIN = (3.5, 3.5)


def sm_runtime(stem, security, setting):
    rec = dl.load_records(SM / f"{stem}-{security}-{setting}.json")[0]
    return sum(v["mean"] for k, v in rec["aggregated_data"].items()
               if k in SM_LABELS)


def draw_schema(ax, security, ylabel):
    points, pairs = [], {}
    for stem, label, marker, color in SM_CASES:
        rounds = dl.rounds_count(SM / f"{stem}-{security}-matching-rounds.json")
        lower = (rounds, sm_runtime(stem, security, "lan"))
        upper = (rounds, sm_runtime(stem, security, "wan"))
        pairs[stem] = (lower, upper)
        for point, net in ((upper, "wan"), (lower, "lan")):
            filled = NETWORK_STYLE[net]["filled"]
            ax.plot(*point, marker, color=color, markersize=5.5, zorder=6,
                    markerfacecolor=color if filled else "white",
                    markeredgecolor=color, markeredgewidth=1.0,
                    label=label if filled else None)
        points.extend((lower, upper))
    register_points(ax, points)
    for stem, _, _, color in SM_CASES:
        bw = dl.bandwidth_mb(SM / f"{stem}-{security}-matching-bandwidth.json")
        annotate_pair(ax, *pairs[stem], format_mb(bw), color, fontsize=LABEL_FS,
                      mode="pair", nudge=SM_NUDGES.get((security, stem), (0, 0)))
    ax.set_xscale("log")
    ax.xaxis.set_major_locator(ticker.LogLocator(base=10.0))
    ax.xaxis.set_minor_locator(ticker.LogLocator(base=10.0, subs=tuple(range(2, 10)),
                                                 numticks=15))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{int(round(x)):,}"))
    ax.xaxis.set_minor_formatter(ticker.NullFormatter())
    # Round counts are written out in full, so they get a smaller size than
    # the other ticks to fit side by side.
    ax.tick_params(axis="x", which="major", direction="in", length=4, pad=5,
                   labelsize=6.8, top=False)
    ax.tick_params(axis="x", which="minor", direction="in", length=2, top=False)
    style_merged_axes(ax, "Rounds", ylabel=ylabel)
    counts = [x for x, _ in points]
    ax.set_xlim(min(counts) / SM_X_MARGIN[0], max(counts) * SM_X_MARGIN[1])


# ---- Row 3: imputation (imputation/plot.py) --------------------------------
IM = ART / "data" / "imputation"
IM_RECORDS = [125, 250, 500, 1000]
IM_PHASES = ["Edit Distance", "Selection"]
IM_COLOR = PALETTE["teal_hydra"]


def im_bandwidth(security):
    import json
    data = json.loads((IM / f"bandwidth-{security}.json").read_text())
    return {int(r["records"]): r["bandwidth_mb"] for r in data.get("results", [])
            if r.get("bandwidth_mb") is not None}


def im_cost(security, setting):
    data = dl.index_by_exp_arg(IM / f"imputation-{security}-{setting}.json", "-M")
    sizes, total = [], []
    for n in IM_RECORDS:
        if n not in data:
            continue
        agg = data[n].get("aggregated_data", {})
        sizes.append(n)
        total.append(sum(agg.get(p, {}).get("mean", 0.0) / n for p in IM_PHASES))
    return sizes, np.array(total)


def draw_imputation(ax, security, ylabel):
    bandwidth = im_bandwidth(security)
    curves = {}
    for setting in ("wan", "lan"):
        sizes, curves[setting] = im_cost(security, setting)
    x = np.arange(len(sizes), dtype=float)
    points = []
    for setting in ("wan", "lan"):
        style = NETWORK_STYLE[setting]
        ax.plot(x, curves[setting], marker="o", color=IM_COLOR, markersize=4.2,
                linewidth=0.9, linestyle=style["linestyle"], zorder=4,
                markerfacecolor=IM_COLOR if style["filled"] else "white",
                markeredgecolor=IM_COLOR, markeredgewidth=0.9,
                label="Medusa" if setting == "wan" else None)
        points.extend(zip(x, curves[setting]))
    register_points(ax, points)
    for xi, n in zip(x, sizes):
        if n in bandwidth:
            annotate_pair(ax, (xi, curves["lan"][int(xi)]), (xi, curves["wan"][int(xi)]),
                          format_mb(bandwidth[n]), IM_COLOR, fontsize=LABEL_FS)
    style_merged_axes(ax, "Records", ylabel=ylabel,
                      ylabel_text="Latency (s / record)")
    ax.set_xlim(-0.5, len(sizes) - 0.5)
    ax.set_xticks(x)
    ax.set_xticklabels([str(s) for s in sizes])
    ax.tick_params(axis="x", which="both", bottom=False, top=False)


# ---- Layout -----------------------------------------------------------------
ROWS = [
    ("Edit distance vs. SecurED", draw_vector),
    ("Schema matching", draw_schema),
    ("Data imputation", draw_imputation),
]
COLS = [("Semi-honest", "semihonest"), ("Malicious", "malicious")]
ALT = ("Six log-scale plots of Medusa's evaluation, semi-honest and malicious "
       "security, LAN and WAN: Medusa-Viper is faster than SecurED at every input "
       "size; for schema matching Medusa needs far fewer rounds and less time than "
       "Mondal et al. and Chothia et al.; and imputation's per-record latency "
       "falls as the number of records grows.")

SIZE = 6.4
fig = plt.figure(figsize=(SIZE, SIZE))
# Plots on the left, one key per row on the right. Two grids rather than one,
# so the key column's gutter can be narrower than the gap between the panels.
outer = fig.add_gridspec(1, 2, width_ratios=[1, 0.5], left=0.095, right=0.995,
                         top=0.955, bottom=0.06, wspace=0.02)
plots = outer[0].subgridspec(len(ROWS), 2, wspace=0.28, hspace=0.42)
keycol = outer[1].subgridspec(len(ROWS), 1, hspace=0.42)
LEGEND = dict(frameon=False, handlelength=2.0, handletextpad=0.6,
              borderaxespad=0, borderpad=0, labelspacing=0.55)
row_keys = []

for r, (title, draw) in enumerate(ROWS):
    axes = [fig.add_subplot(plots[r, c]) for c in range(2)]
    for c, (ax, (header, security)) in enumerate(zip(axes, COLS)):
        draw(ax, security, ylabel=(c == 0))
        if r == 0:
            ax.set_title(header, fontweight="bold", color=INK, pad=6)

    # Row key, laid out below once everything has a measurable size.
    key = fig.add_subplot(keycol[r, 0])
    key.axis("off")
    handles = {}
    for ax in axes:
        for h, l in zip(*ax.get_legend_handles_labels()):
            handles.setdefault(l, h)
    series = key.legend(list(handles.values()), list(handles.keys()),
                        loc="center left", bbox_to_anchor=(0, 0.5), **LEGEND)
    key.add_artist(series)
    nets = pc.network_handles(color="0.3", lines=draw is not draw_schema)
    styles = key.legend(nets, [n.get_label() for n in nets], loc="center left",
                        bbox_to_anchor=(0, 0.5), **LEGEND)
    heading = key.text(0, 0.5, title, fontsize=9.5, fontweight="bold",
                       ha="left", va="bottom", transform=key.transAxes)
    for t in series.get_texts() + styles.get_texts():
        t.set_color(INK)
    row_keys.append((key, axes[0], series, styles, heading))

# Each key is one block: its title on a line of its own, and under it the
# series with the LAN/WAN styles in a column to their right, centred on the
# series entries. The block is centred on its row of panels, and the LAN/WAN
# columns of all rows share one x, past the widest series column, so they
# line up.
fig.canvas.draw()
renderer = fig.canvas.get_renderer()
pt = fig.dpi / 72
INDENT, COL_GAP, TITLE_GAP = 4 * pt, 14 * pt, 5 * pt
series_w = max(s.get_window_extent(renderer).width for _, _, s, _, _ in row_keys)
for key, panel, series, styles, heading in row_keys:
    sb = series.get_window_extent(renderer)
    nb = styles.get_window_extent(renderer)
    hb = heading.get_window_extent(renderer)
    body = max(sb.height, nb.height)
    block = hb.height + TITLE_GAP + body
    pb = panel.get_window_extent(renderer)
    top = (pb.y0 + pb.y1) / 2 + block / 2
    body_mid = top - hb.height - TITLE_GAP - body / 2
    left = key.get_window_extent(renderer).x0 + INDENT
    to_axes = key.transAxes.inverted().transform
    series.set_bbox_to_anchor(to_axes((left, body_mid)), transform=key.transAxes)
    styles.set_bbox_to_anchor(to_axes((left + series_w + COL_GAP, body_mid)),
                              transform=key.transAxes)
    heading.set_position(to_axes((left, top - hb.height)))

place_pair_labels(fig)
for ax in fig.get_axes():
    finish_axes(ax)
    # Dotted leaders, as in the paper's figures.
    for label, low, *_ in getattr(ax, "_pair_labels", []):
        for ann in (label, low):
            if ann.arrow_patch is not None:
                ann.arrow_patch.set_linestyle((0, (2.5, 2.5)))
fig.canvas.draw()

fig.savefig(OUT, format="svg", transparent=True, metadata={"Date": None})

# Live text in the page's font: drop the layout font names.
svg = OUT.read_text()
svg = re.sub(r"font-family:\s*'?[^;\"]*'?;?", "", svg)
svg = re.sub(r"font: (\d+(?:\.\d+)?)px '[^']*'", r"font-size: \1px", svg)
svg = re.sub(r"font:\s*(bold|italic|normal)?\s*(\d+(?:\.\d+)?)px\s*'[^']*'",
             lambda m: (f"font-weight: {m.group(1)}; " if m.group(1) == "bold" else "")
             + f"font-size: {m.group(2)}px", svg)

# Made to be inlined in the page: no XML prolog or metadata, scales with its
# container, its one CSS rule kept to itself, and only the ids that something
# references (clip paths, marker shapes) kept, so none can collide.
svg = svg[svg.index("<svg"):]
svg = re.sub(r"\s*<metadata>.*?</metadata>", "", svg, flags=re.S)
svg = re.sub(r'<svg [^>]*viewBox="([^"]+)"[^>]*>',
             r'<svg xmlns="http://www.w3.org/2000/svg" '
             r'xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="\1" '
             r'class="eval-summary" role="img" aria-label="' + ALT + '">', svg, count=1)
svg = svg.replace("*{stroke-linejoin", ".eval-summary *{stroke-linejoin")
used = set(re.findall(r'(?:url\(#|href="#)([^)"]+)', svg))
svg = re.sub(r'\s+id="([^"]+)"', lambda m: m.group(0) if m.group(1) in used else "", svg)
OUT.write_text(svg)
print("wrote", OUT)
