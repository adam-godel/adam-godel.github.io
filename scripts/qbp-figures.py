"""
Figures for the QuantumBenchPhase blog post.

Every data figure reads the run logs the paper's own figures were made from
(evaluation/ in the QBP repository, the same files evaluation/plots/generate.py
loads), so every value is the paper's; only the layout, fonts and colors change.
The colors are the paper's magma family: deep purple for exact references,
magma for values, reds for errors. Output is SVG with live text, so the
website's font is used.

Regenerate (from the site root):
  python3 -I scripts/qbp-figures.py ~/qsl-majorana-systems/evaluation \
      content/posts/qbp
"""

import json
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, MaxNLocator, MultipleLocator

EVAL = Path(sys.argv[1]).expanduser().resolve()
OUT = Path(sys.argv[2]).resolve()

# ---- Website look, paper palette --------------------------------------------
INK = "#333333"          # --color-neutral-800, the site's heading color
MUTED = "#777777"        # --text-muted
DEEP = "#3D0F71"         # paper: exact references, stage boxes
PLUM = "#7B2382"
MAGENTA = "#BC3978"
CORAL = "#E75263"
PEACH = "#FB835F"
MARK_EDGE = "#4a4a4a"

plt.rcParams.update({
    "text.usetex": False,
    "font.family": "sans-serif",
    # Layout metrics only: the SVG's font-family is rewritten to the site's.
    "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
    "svg.fonttype": "none",
    "svg.hashsalt": "quantumbenchphase",  # same ids on every run
    "font.size": 9,
    "axes.labelsize": 9,
    "axes.titlesize": 9.5,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 8,
    "text.color": INK,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "axes.edgecolor": INK,
    "axes.linewidth": 0.7,
    "xtick.major.width": 0.7,
    "ytick.major.width": 0.7,
    "xtick.major.size": 3,
    "ytick.major.size": 3,
    "savefig.transparent": True,
})


def magma():
    """The paper's magma_dark: magma without its near-white top."""
    return LinearSegmentedColormap.from_list(
        "magma_dark", plt.cm.magma(np.linspace(0.05, 0.82, 256)), N=96)


def reds():
    """The paper's reds_dark."""
    return LinearSegmentedColormap.from_list(
        "reds_dark", plt.cm.Reds(np.linspace(0.07, 1.0, 256)), N=96)


# Math in labels. Matplotlib's mathtext would break the text into glyphs in
# its own fonts, so labels carry markers that become <tspan>s afterwards:
# ⟨i:x⟩ is an italic x, and ⟨s:x⟩ a subscript x (only ever at the end).
def it(s):
    return f"⟨i:{s}⟩"


def sub(s):
    return f"⟨s:{s}⟩"


N_OCC = it("N") + sub("occ")
PI = "π"
RASTER_DPI = 250


def load(*parts):
    return json.loads(EVAL.joinpath(*parts).read_text())


def series(data, method):
    res = data["result"][method]
    return np.array([res[str(i)] for i in range(len(res))], dtype=float)


def grid(data, method):
    nx, ny = len(data["x_values"]), len(data["y_values"])
    out = np.full((nx, ny), np.nan)
    for xi, row in data["result"][method].items():
        for yi, value in row.items():
            out[int(xi), int(yi)] = value
    return out


def edges(a):
    a = np.asarray(a, dtype=float)
    d = np.diff(a) / 2.0
    return np.concatenate([[a[0] - d[0]], a[:-1] + d, [a[-1] + d[-1]]])


def finish(ax):
    for s in ax.spines.values():
        s.set_color(INK)
        s.set_linewidth(0.7)


def heatmap(ax, x, y, Z, cmap, vmin, vmax):
    # The cells (and the colorbars) are embedded as an image at RASTER_DPI:
    # hundreds of vector cells would make the SVG several times the size.
    mesh = ax.pcolormesh(edges(x), edges(y), Z.T, cmap=cmap, vmin=vmin,
                         vmax=vmax, shading="flat", rasterized=True)
    ax.set_xlim(edges(x)[0], edges(x)[-1])
    ax.set_ylim(edges(y)[0], edges(y)[-1])
    finish(ax)
    return mesh


def colorbar(fig, mesh, cax, label, nbins=4):
    cb = fig.colorbar(mesh, cax=cax)
    cb.solids.set_rasterized(True)
    cb.outline.set_linewidth(0.6)
    cb.outline.set_edgecolor(INK)
    cb.ax.tick_params(labelsize=7.5, length=2, width=0.6, pad=1.5)
    cb.locator = MaxNLocator(nbins=nbins)
    cb.update_ticks()
    cb.set_label(label, fontsize=8.5, labelpad=6)
    return cb


def phi_ticks(ax):
    ax.xaxis.set_major_locator(FixedLocator([-np.pi, 0, np.pi]))
    ax.set_xticklabels(["−" + PI, "0", PI])


# ---- Haldane phase diagram (paper Fig. 1) -----------------------------------
def fig_phase_diagram():
    fig = plt.figure(figsize=(4.0, 2.75))
    ax = fig.add_axes([0.15, 0.17, 0.8, 0.78])
    phi = np.linspace(-np.pi, np.pi, 721)
    b = 3 * np.sqrt(3) * np.sin(phi)
    ymax = 3 * np.sqrt(3) * 1.3
    # Lobes: |M/t2| < 3√3 |sin φ|, Chern number −1 for φ < 0 and +1 for φ > 0.
    neg, pos = phi <= 0, phi >= 0
    ax.fill_between(phi[neg], b[neg], -b[neg], color=CORAL, alpha=0.22, lw=0)
    ax.fill_between(phi[pos], -b[pos], b[pos], color=PLUM, alpha=0.22, lw=0)
    ax.plot(phi, b, color=DEEP, lw=1.4)
    ax.plot(phi, -b, color=DEEP, lw=1.4)
    for x, y, text in ((-np.pi / 2, 0, it("ν") + " = −1"),
                       (np.pi / 2, 0, it("ν") + " = +1"),
                       (0, 3.6, it("ν") + " = 0"), (0, -3.6, it("ν") + " = 0")):
        ax.text(x, y, text, ha="center", va="center", fontsize=9.5, color=INK)
    ax.set_xlim(-np.pi, np.pi)
    ax.set_ylim(-ymax, ymax)
    phi_ticks(ax)
    ax.yaxis.set_major_locator(FixedLocator([-3 * np.sqrt(3), 0, 3 * np.sqrt(3)]))
    ax.set_yticklabels(["−3√3", "0", "3√3"])
    ax.set_xlabel(it("φ"), labelpad=1)
    ax.set_ylabel(it("M") + " / " + it("t") + sub("2"), labelpad=2)
    finish(ax)
    save(fig, "phase-diagram.svg",
         "The Haldane phase diagram: two sinusoidal boundaries, M/t2 = ±3√3 sin φ, "
         "enclose a lobe with Chern number −1 for negative φ and a lobe with "
         "Chern number +1 for positive φ; outside them is the trivial insulator "
         "with Chern number 0.")


# ---- Haldane energy over φ and M (paper Fig. 9) -----------------------------
def fig_haldane_energy():
    analytic = load("M-vs-phi", "simulated-ideal-analytic-E-M-vs-phi.json")
    vqe = load("M-vs-phi", "simulated-ideal-vqe-E-M-vs-phi.json")
    dmrg = load("M-vs-phi", "simulated-ideal-dmrg-E-M-vs-phi.json")
    phi = np.array(analytic["x_values"], dtype=float)
    M = np.array(analytic["y_values"], dtype=float)
    A, V, D = grid(analytic, "analytic"), grid(vqe, "vqe"), grid(dmrg, "dmrg")
    ev, ed = np.abs(V - A), np.abs(D - A)
    print(f"  Haldane: VQE MAE {np.nanmean(ev):.3f}, DMRG MAE {np.nanmean(ed):.4f}")

    # A 2 x 2 grid of square panels, laid out in inches: Exact and VQE on top
    # (one shared scale, carried by the VQE panel), the two error maps below,
    # each on its own scale. Columns line up, so the right column starts past
    # the bottom-left panel's colorbar. The canvas is as wide as the Hubbard
    # figure's (both are shown at full column width, so they scale alike) and
    # the panels are as big as its panels (1.38 x 1.46 in), with the grid
    # centered.
    side, bottom, row_gap = 1.42, 0.38, 0.32
    W, H = 6.4, bottom + 2 * side + row_gap + 0.24
    grid_w = 0.42 + side + 0.75 + side + 0.70
    left = (W - grid_w) / 2 + 0.42
    col2 = left + side + 0.75
    row2 = bottom + side + row_gap
    fig = plt.figure(figsize=(W, H))

    def rect(x, y, w, h):
        return [x / W, y / H, w / W, h / H]

    lo, hi = float(min(A.min(), V.min())), float(max(A.max(), V.max()))
    panels = [("Exact", A, magma(), lo, hi, None, left, row2),
              ("VQE", V, magma(), lo, hi, it("E"), col2, row2),
              ("VQE error", ev, reds(), 0.0, float(ev.max()), "abs. error",
               left, bottom),
              ("DMRG error", ed, reds(), 0.0, float(ed.max()), "abs. error",
               col2, bottom)]
    for title, Z, cmap, vmin, vmax, clabel, x0, y0 in panels:
        ax = fig.add_axes(rect(x0, y0, side, side))
        mesh = heatmap(ax, phi, M, Z, cmap, vmin, vmax)
        phi_ticks(ax)
        ax.yaxis.set_major_locator(FixedLocator([-5, 0, 5]))
        if y0 == bottom:
            ax.set_xlabel(it("φ"), labelpad=1)
        else:
            ax.set_xticklabels([])
        if x0 == left:
            ax.set_ylabel(it("M"), labelpad=1)
        else:
            ax.set_yticklabels([])
        ax.set_title(title, fontweight="bold", pad=5)
        if clabel is not None:
            cax = fig.add_axes(rect(x0 + side + 0.07, y0, 0.08, side))
            colorbar(fig, mesh, cax, clabel, nbins=3)
    save(fig, "haldane-energy.svg",
         "Four heatmaps of the Haldane model's ground-state energy over flux "
         "phi and mass M: the exact surface, the VQE surface on the same color "
         "scale, which looks nearly identical, and the absolute errors of VQE, "
         f"up to about {ev.max():.1f}, and of DMRG, up to about {ed.max():.2f}.")


# ---- Hubbard spin structure factors (paper Fig. 12) -------------------------
def free_spin_correlation(n_occ, n_sites):
    n_eff = np.minimum(n_occ, 2 * n_sites - n_occ)
    return 0.75 * n_eff / float(n_sites) ** 2


def s_stag(A, n_occ, n_sites):
    """S(pi, pi) in units of its uncorrelated value: 1 is paramagnetic."""
    floor = free_spin_correlation(n_occ, n_sites)
    out = np.full_like(A, np.nan)
    ok = floor > 0
    out[ok] = A[ok] / floor[ok, None]
    return out


def s_total(A, n_occ, n_sites):
    """<S^2>, undoing the 1/N^2 the measured operator carries."""
    return np.clip(A, 0.0, None) * float(n_sites) ** 2


def resample_y(A, y_src, y_dst):
    return np.array([np.interp(y_dst, y_src, row) for row in A])


UNDEFINED = "#000000"
# Where the exact panels show each phase: (N_occ, U, label, ink).
PHASE_LABELS = {
    "S_stag": [(4, 40, "AFM", INK), (1, 40, "PM", "white"), (7, 40, "PM", "white")],
    "S_total": [(3, 67, "FM", INK), (5, 67, "FM", INK)],
}


def fig_hubbard_spin():
    fig = plt.figure(figsize=(6.4, 4.1))
    rows = [("S_stag", it("S") + sub("stag"), s_stag),
            ("S_total", it("S") + sub("total"), s_total)]
    left, w, bottom0, h, vgap = 0.08, 0.215, 0.1, 0.355, 0.1
    xs = [left, left + w + 0.035, left + 2 * w + 0.17]
    for r, (key, symbol, transform) in enumerate(rows):
        ad = load("magnetization", key,
                  f"simulated-ideal-analytic-{key}-n_occ-vs-U.json")
        vd = load("magnetization", key,
                  f"simulated-ideal-vqe-{key}-n_occ-vs-U.json")
        n_occ = np.array(ad["x_values"], dtype=float)
        Ua = np.array(ad["y_values"], dtype=float)
        Uv = np.array(vd["y_values"], dtype=float)
        n_sites = int(round(n_occ.max() / 2))
        A = transform(grid(ad, "analytic"), n_occ, n_sites)
        V = transform(grid(vd, "vqe"), n_occ, n_sites)
        err = np.abs(V - resample_y(A, Ua, Uv))
        print(f"  Hubbard {key}: VQE MAE {np.nanmean(err):.3f}")
        lo = float(min(np.nanmin(A), np.nanmin(V)))
        hi = float(max(np.nanmax(A), np.nanmax(V)))
        # The exact sweep's (finer) extent, so no panel shows empty strips.
        ylim = (edges(Ua)[0], edges(Ua)[-1])
        y0 = bottom0 + (1 - r) * (h + vgap)
        panels = [("Exact", Ua, A, magma(), lo, hi),
                  ("VQE", Uv, V, magma(), lo, hi),
                  ("VQE error", Uv, err, reds(), 0.0, float(np.nanmax(err)))]
        for c, (title, U, Z, cmap, vmin, vmax) in enumerate(panels):
            ax = fig.add_axes([xs[c], y0, w, h])
            # S_stag is undefined on an empty or full lattice (N_occ = 0 and
            # 2N): those cells are drawn rather than left transparent, black
            # on the value panels and the scale's lightest color on the error
            # panel, where black would outweigh every real error.
            cmap.set_bad(UNDEFINED if c < 2 else cmap(0.0))
            mesh = heatmap(ax, n_occ, U, Z, cmap, vmin, vmax)
            if c == 0:
                for x, y, text, color in PHASE_LABELS[key]:
                    # Vertical, to fit inside a one-filling column.
                    ax.text(x, y, text, ha="center", va="center", fontsize=7,
                            fontweight="bold", color=color, rotation=90)
            ax.set_ylim(*ylim)
            ax.xaxis.set_major_locator(MultipleLocator(2))
            ax.yaxis.set_major_locator(MultipleLocator(20))
            ax.xaxis.set_major_formatter(lambda v, _: f"{int(round(v))}")
            ax.yaxis.set_major_formatter(lambda v, _: f"{int(round(v))}")
            if r == 1:
                ax.set_xlabel(N_OCC, labelpad=1)
            else:
                ax.set_xticklabels([])
                ax.set_title(title, fontweight="bold", pad=5)
            if c == 0:
                ax.set_ylabel(it("U"), labelpad=1)
            else:
                ax.set_yticklabels([])
            if c >= 1:
                cax = fig.add_axes([xs[c] + w + 0.01, y0, 0.013, h])
                colorbar(fig, mesh, cax, symbol if c == 1 else "abs. error",
                         nbins=4 if c == 1 else 3)
    save(fig, "hubbard-spin.svg",
         "Heatmaps of the Hubbard model's staggered and uniform spin structure "
         "factors over filling and repulsion U, exact and from VQE, with the "
         "VQE's absolute error. The staggered factor rises at half filling "
         "(antiferromagnetic); one electron away from half filling the uniform "
         "factor jumps to its fully polarized value at large U (ferromagnetic), "
         "a jump the VQE makes at too small a U.")


# ---- Hardware runs, with and without mitigation (paper Figs. 14 and 17) -----
def fig_hardware():
    hx = load("hardware", "hubbard", "analytic-n_occ-U3.json")
    hn = load("hardware", "hubbard", "iqm-garnet-nomit-vqe-n_occ-U3.json")
    hm = load("hardware", "hubbard", "iqm-garnet-vqe-n_occ-U3.json")
    sn = load("hardware", "max3sat", "iqm-garnet-nomit-vqe-ratio-n4.json")
    sm = load("hardware", "max3sat", "iqm-garnet-vqe-ratio-n4.json")

    h_x = np.array(hx["x_values"], dtype=float)
    h_exact = series(hx, "analytic")
    h_nomit, h_mit = series(hn, "vqe"), series(hm, "vqe")

    n = int(re.search(r"_n-(\d+)_", sn["parameters"]["keys"][0]).group(1))
    s_x = np.array(sn["x_values"], dtype=float)
    clauses = n * s_x
    s_exact = clauses - np.round(series(sn, "analytic"))
    s_nomit = clauses - series(sn, "vqe")
    s_mit = clauses - series(sm, "vqe")
    for name, ex, a, b in (("Hubbard", h_exact, h_nomit, h_mit),
                           ("3-SAT", s_exact, s_nomit, s_mit)):
        print(f"  {name}: MAE unmitigated {np.mean(np.abs(a - ex)):.2f}, "
              f"mitigated {np.mean(np.abs(b - ex)):.2f}")

    fig = plt.figure(figsize=(6.4, 2.55))
    axes = [fig.add_axes([0.075, 0.17, 0.39, 0.64]),
            fig.add_axes([0.585, 0.17, 0.39, 0.64])]
    panels = [(axes[0], h_x, h_exact, h_nomit, h_mit, N_OCC, it("E"),
               "Hubbard model"),
              (axes[1], s_x, s_exact, s_nomit, s_mit, it("α"),
               it("n") + sub("viol"), "3-SAT")]
    for ax, x, ex, nomit, mit, xl, yl, title in panels:
        ax.plot(x, ex, color=DEEP, lw=1.6, zorder=3, solid_capstyle="round")
        for vals, color in ((nomit, PEACH), (mit, MAGENTA)):
            ax.plot(x, vals, ls="none", marker="o", markersize=6.2,
                    markerfacecolor=color, markeredgecolor=MARK_EDGE,
                    markeredgewidth=0.6, zorder=4)
        ax.set_xticks(x)
        ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}")
        ax.grid(axis="y", color="#000000", alpha=0.12, lw=0.5)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.set_xlabel(xl, labelpad=2)
        ax.set_ylabel(yl, labelpad=2)
        ax.set_title(title, fontweight="bold", pad=5)
        pad = 0.06 * (x[-1] - x[0])
        ax.set_xlim(x[0] - pad, x[-1] + pad)
        finish(ax)
    axes[1].yaxis.set_major_locator(MultipleLocator(0.5))
    handles = [
        Line2D([0], [0], color=DEEP, lw=1.6, label="Exact"),
        Line2D([0], [0], ls="none", marker="o", markersize=6.2,
               markerfacecolor=PEACH, markeredgecolor=MARK_EDGE,
               markeredgewidth=0.6, label="No mitigation"),
        Line2D([0], [0], ls="none", marker="o", markersize=6.2,
               markerfacecolor=MAGENTA, markeredgecolor=MARK_EDGE,
               markeredgewidth=0.6, label="With mitigation"),
    ]
    leg = fig.legend(handles=handles, loc="upper center", ncol=3,
                     bbox_to_anchor=(0.5, 1.0), frameon=False,
                     handlelength=2.0, columnspacing=1.8, fontsize=8.5)
    for t in leg.get_texts():
        t.set_color(INK)
    save(fig, "hardware.svg",
         "Two plots of VQE runs on the IQM Garnet quantum computer, each run "
         "once with error mitigation and once without, against the exact "
         "answer. Left: Hubbard model ground-state energy over filling; the "
         "mitigated points sit much closer to the exact curve. Right: the "
         "minimum number of violated 3-SAT clauses over the clause-to-variable "
         "ratio, which steps from 0 to 1 between ratios 3 and 4; both runs "
         "follow the step, the mitigated one more closely.")


# ---- Output -----------------------------------------------------------------
def save(fig, name, alt):
    path = OUT / name
    fig.savefig(path, format="svg", transparent=True, dpi=RASTER_DPI,
                metadata={"Date": None})
    plt.close(fig)
    cls = "qbp-" + name.removesuffix(".svg")
    svg = path.read_text()

    # Live text in the page's font: drop the layout font names.
    svg = re.sub(r"font-family:\s*'?[^;\"]*'?;?", "", svg)
    svg = re.sub(r"font:\s*(bold|italic|normal)?\s*(\d+(?:\.\d+)?)px\s*'[^']*'",
                 lambda m: (f"font-weight: {m.group(1)}; " if m.group(1) == "bold" else "")
                 + f"font-size: {m.group(2)}px", svg)

    # Math markers -> tspans.
    svg = re.sub(r"⟨i:([^⟩]+)⟩", r'<tspan font-style="italic">\1</tspan>', svg)
    svg = re.sub(r"⟨s:([^⟩]+)⟩",
                 r'<tspan dy="0.3em" font-size="0.75em">\1</tspan>', svg)

    # Made to be inlined in the page: no XML prolog or metadata, scales with
    # its container, its one CSS rule kept to itself, and only the ids that
    # something references (clip paths, marker shapes) kept, prefixed so that
    # two figures on one page cannot collide.
    svg = svg[svg.index("<svg"):]
    svg = re.sub(r"\s*<metadata>.*?</metadata>", "", svg, flags=re.S)
    svg = re.sub(r'<svg [^>]*viewBox="([^"]+)"[^>]*>',
                 r'<svg xmlns="http://www.w3.org/2000/svg" '
                 r'xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="\1" '
                 f'class="{cls}" role="img" aria-label="{alt}">', svg, count=1)
    svg = svg.replace("*{stroke-linejoin", f".{cls} *{{stroke-linejoin")
    used = set(re.findall(r'(?:url\(#|href="#)([^)"]+)', svg))
    svg = re.sub(r'\s+id="([^"]+)"',
                 lambda m: f' id="{cls}-{m.group(1)}"' if m.group(1) in used else "",
                 svg)
    svg = re.sub(r'(url\(#|href="#)([^)"]+)',
                 lambda m: f"{m.group(1)}{cls}-{m.group(2)}", svg)
    path.write_text(svg)
    print("wrote", path, f"({len(svg) // 1024} KB)")


OUT.mkdir(parents=True, exist_ok=True)
fig_phase_diagram()
fig_haldane_energy()
fig_hubbard_spin()
fig_hardware()
