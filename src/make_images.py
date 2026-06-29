#!/usr/bin/env python3
"""Generate the visual assets for the Rust-vs-C deck in the house Red Hat style."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
import matplotlib.font_manager as fm
import os

RED = "#EE0000"
DARK = "#151515"
GRAY = "#F3F3F3"
MIDGRAY = "#8A8A8A"
C_BLUE = "#4B6EAF"
RUST = "#D8612E"
GREEN = "#2E8B57"

# Register the Red Hat variable fonts (house style) so charts match the slides.
import glob as _glob
for _f in _glob.glob(os.path.expanduser("~/Library/Fonts") + "/RedHat*[wght].ttf"):
    try:
        fm.fontManager.addfont(_f)
    except Exception:
        pass
plt.rcParams["font.family"] = "Red Hat Text"

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "images")
os.makedirs(OUT, exist_ok=True)


def save(fig, name):
    p = os.path.join(OUT, name)
    fig.savefig(p, dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print("wrote", name)


# ---------------------------------------------------------------- 1. memory safety data (full page)
def memory_safety():
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 6.0))
    fig.patch.set_facecolor("white")

    # left: Microsoft CVEs
    ax = axes[0]
    ax.bar(["Memory\nsafety", "All other"], [70, 30], color=[RED, "#D9D9D9"], width=0.62)
    ax.set_ylim(0, 100)
    for i, v in enumerate([70, 30]):
        ax.text(i, v + 2, f"{v}%", ha="center", va="bottom", fontsize=20, fontweight="bold",
                color=RED if i == 0 else MIDGRAY)
    ax.set_title("Microsoft (MSRC)\nSevere CVEs by root cause", fontsize=15, fontweight="bold", color=DARK, pad=12)
    ax.set_ylabel("% of severe CVEs", fontsize=11, color=DARK)

    # right: Android before/after Rust
    ax = axes[1]
    ax.bar(["Before Rust", "After Rust"], [76, 35], color=[C_BLUE, GREEN], width=0.62)
    ax.set_ylim(0, 100)
    for i, v in enumerate([76, 35]):
        ax.text(i, v + 2, f"{v}%", ha="center", va="bottom", fontsize=20, fontweight="bold",
                color=DARK)
    arr = FancyArrowPatch((0.18, 70), (0.82, 41), transform=ax.transData,
                          arrowstyle="-|>", mutation_scale=22, color=RED, lw=2.4)
    ax.add_patch(arr)
    ax.text(0.5, 60, "−41 pts", ha="center", color=RED, fontsize=14, fontweight="bold")
    ax.set_title("Android\nMemory-safety vulns as % of total", fontsize=15, fontweight="bold", color=DARK, pad=12)

    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(labelsize=12, colors=DARK)
        ax.set_axisbelow(True)
        ax.yaxis.grid(True, color="#EEEEEE")
    fig.suptitle("~70% of serious security bugs trace to memory unsafety in C / C++",
                 fontsize=17, fontweight="bold", color=DARK, y=1.02)
    fig.tight_layout()
    save(fig, "memory_safety.png")


# ---------------------------------------------------------------- 2. timeline (full page)
def timeline():
    fig, ax = plt.subplots(figsize=(12.8, 5.6))
    fig.patch.set_facecolor("white")
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.plot([0.4, 9.6], [3, 3], color=DARK, lw=3, zorder=1)

    events = [
        ("2022", "Rust for Linux\nmerged into 6.1", RED, 1.0, True),
        ("2024", "Wedson Almeida Filho\nresigns: “non-technical\n nonsense”", DARK, 1.0, False),
        ("2024", "Asahi's Hector Martin\nclashes over VFS\nRust bindings", DARK, 1.0, True),
        ("2024", "White House ONCD:\nmove off C/C++ to\nmemory-safe langs", C_BLUE, 1.0, False),
        ("2026", "Torvalds at OSS Summit\nbacks Rust, calls out\n“religious arguments”", RED, 1.0, True),
    ]
    xs = [1.0, 3.0, 5.0, 7.0, 9.0]
    for x, (yr, label, col, _, up) in zip(xs, events):
        ax.add_patch(Circle((x, 3), 0.16, color=col, zorder=3))
        ax.add_patch(Circle((x, 3), 0.16, fill=False, lw=2, edgecolor="white", zorder=4))
        y = 3.0 + (1.0 if up else -1.0)
        ax.plot([x, x], [3, y], color=MIDGRAY, lw=1.2, ls=(0, (3, 2)))
        va = "bottom" if up else "top"
        ytxt = y + (0.12 if up else -0.12)
        ax.text(x, ytxt, label, ha="center", va=va, fontsize=11.5, color=DARK)
        ax.text(x, 3.0 + (0.42 if up else -0.42), yr, ha="center",
                va="center", fontsize=15, fontweight="bold", color=col,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none"))
    ax.text(5, 5.7, "Five years from merge to a maintainer civil war",
            ha="center", fontsize=16, fontweight="bold", color=DARK)
    save(fig, "timeline.png")


# ---------------------------------------------------------------- helpers for concept cards
def card(name, draw, w=6.6, h=5.0, bg="white"):
    fig, ax = plt.subplots(figsize=(w, h))
    fig.patch.set_facecolor(bg)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10 * h / w)
    ax.axis("off")
    draw(ax, 10, 10 * h / w)
    save(fig, name)


def rbox(ax, x, y, w, h, fc, ec="none", lw=0, r=0.12, alpha=1.0, zorder=2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.02,rounding_size={r}",
                                fc=fc, ec=ec, lw=lw, alpha=alpha, zorder=zorder,
                                mutation_aspect=1))


# ---------------------------------------------------------------- 3. setup: Linux runs the world
def setup_world():
    def d(ax, W, H):
        ax.text(W/2, H-0.55, "30 years. One language.", ha="center", fontsize=18,
                fontweight="bold", color=DARK)
        rbox(ax, 2.8, H/2-1.0, 4.4, 1.8, DARK, r=0.2)
        ax.text(5.0, H/2-0.1, "C", ha="center", va="center", fontsize=52,
                fontweight="bold", color="white")
        labels = ["Android", "Servers", "Cloud", "Cars", "Space", "Routers"]
        import math
        cx, cy, rad = 5.0, H/2, 3.45
        for i, lb in enumerate(labels):
            a = math.pi * (0.10 + 0.80 * (i / (len(labels)-1)))  # keep off the extremes
            x = cx + rad*math.cos(a)
            y = cy + 0.85 + 0.95*math.sin(a)                      # low arc, clears the title
            ax.text(x, y, lb, ha="center", va="center", fontsize=11.5, color=DARK,
                    bbox=dict(boxstyle="round,pad=0.3", fc=GRAY, ec="#DDDDDD"))
        ax.text(W/2, 0.5, "The foundation under global IT", ha="center",
                fontsize=12, color=MIDGRAY, style="italic")
    card("setup_world.png", d)


# ---------------------------------------------------------------- 4. civil war split
def civil_war():
    def d(ax, W, H):
        rbox(ax, 0.4, 1.2, 4.2, H-2.4, "#EAF0FB", ec=C_BLUE, lw=2)
        rbox(ax, 5.4, 1.2, 4.2, H-2.4, "#FBEAE2", ec=RUST, lw=2)
        ax.text(2.5, H-1.4, "C", ha="center", fontsize=44, fontweight="bold", color=C_BLUE)
        ax.text(2.5, 2.1, "The old guard\n30 yrs muscle memory", ha="center", fontsize=11, color=DARK)
        ax.text(7.5, H-1.4, "Rust", ha="center", fontsize=34, fontweight="bold", color=RUST)
        ax.text(7.5, 2.1, "The new generation\nmemory-safe by design", ha="center", fontsize=11, color=DARK)
        ax.text(W/2, H/2, "VS", ha="center", va="center", fontsize=30, fontweight="bold",
                color=RED, bbox=dict(boxstyle="circle,pad=0.5", fc="white", ec=RED, lw=2.5))
        ax.text(W/2, 0.5, "“Less a forum, more a public divorce”", ha="center",
                fontsize=11.5, color=MIDGRAY, style="italic")
    card("civil_war.png", d)


# ---------------------------------------------------------------- 5/6 quote cards
def quote_card(name, quote, who, role, accent):
    def d(ax, W, H):
        rbox(ax, 0.3, 0.3, W-0.6, H-0.6, GRAY, r=0.25)
        rbox(ax, 0.3, 0.3, 0.28, H-0.6, accent, r=0.0)
        ax.text(1.1, H-1.0, "“", fontsize=70, color=accent, va="top", fontweight="bold")
        ax.text(W/2+0.3, H/2+0.5, quote, ha="center", va="center", fontsize=13.5,
                color=DARK, style="italic", wrap=True)
        ax.text(W-0.8, 1.2, who, ha="right", fontsize=14, fontweight="bold", color=accent)
        ax.text(W-0.8, 0.75, role, ha="right", fontsize=10.5, color=MIDGRAY)
    card(name, d)


# ---------------------------------------------------------------- 7. government / memory safety mandate
def govt_shield():
    def d(ax, W, H):
        cx = W/2
        # shield
        sx = [cx-1.7, cx+1.7, cx+1.7, cx, cx-1.7]
        sy = [H-1.0, H-1.0, H-3.0, H-4.6, H-3.0]
        ax.fill(sx, sy, color=RED, zorder=2)
        ax.plot([cx-0.7, cx-0.2, cx+0.85], [H-2.5, H-3.0, H-1.85],
                color="white", lw=8, solid_capstyle="round", zorder=3)
        ax.text(cx, H-0.5, "Memory safety = national security", ha="center",
                fontsize=14, fontweight="bold", color=DARK)
        for i, t in enumerate(["White House ONCD report (2024)",
                                "“Back to the Building Blocks”",
                                "Urges industry off C / C++"]):
            ax.text(cx, 2.1-i*0.6, t, ha="center", fontsize=11.5,
                    color=DARK if i == 0 else MIDGRAY,
                    fontweight="bold" if i == 0 else "normal")
    card("govt_shield.png", d)


# ---------------------------------------------------------------- 8. legacy-ification COBOL -> C
def cobol_legacy():
    def d(ax, W, H):
        ax.text(W/2, H-0.7, "The Legacy-ification curve", ha="center", fontsize=16,
                fontweight="bold", color=DARK)
        stages = [("COBOL", "banking's\nlegacy", MIDGRAY),
                  ("C / C++", "becoming\nlegacy", RED),
                  ("Rust", "the new\ndefault", RUST)]
        xs = [2.0, 5.0, 8.0]
        for (lab, sub, col), x in zip(stages, xs):
            rbox(ax, x-1.1, H/2-0.5, 2.2, 1.5, "white", ec=col, lw=2.5)
            ax.text(x, H/2+0.55, lab, ha="center", va="center", fontsize=16, fontweight="bold", color=col)
            ax.text(x, H/2-0.1, sub, ha="center", va="center", fontsize=10, color=DARK)
        for x0, x1 in [(3.1, 3.9), (6.1, 6.9)]:
            ax.add_patch(FancyArrowPatch((x0, H/2+0.25), (x1, H/2+0.25),
                         arrowstyle="-|>", mutation_scale=20, color=DARK, lw=2))
        ax.text(W/2, 1.0, "“Starting a new systems project in C today is technical negligence”",
                ha="center", fontsize=10.5, color=MIDGRAY, style="italic")
    card("cobol_legacy.png", d)


# ---------------------------------------------------------------- 9. memory safety concept (C vs Rust)
def safety_concept():
    def d(ax, W, H):
        rbox(ax, 0.4, 0.6, 4.3, H-1.4, "#FBEAEA", ec=RED, lw=2)
        ax.text(2.55, H-1.1, "C", ha="center", fontsize=26, fontweight="bold", color=RED)
        for i, t in enumerate(["Manual memory control", "Buffer overflows", "Use-after-free", "Caught at runtime —\nas a CVE"]):
            ax.text(2.55, H-2.0-i*0.95, t, ha="center", fontsize=11, color=DARK)
        rbox(ax, 5.3, 0.6, 4.3, H-1.4, "#E9F6EE", ec=GREEN, lw=2)
        ax.text(7.45, H-1.1, "Rust", ha="center", fontsize=22, fontweight="bold", color=GREEN)
        for i, t in enumerate(["Ownership + borrow checker", "Bugs rejected by the", "compiler — they never", "ship at all"]):
            ax.text(7.45, H-2.0-i*0.8, t, ha="center", fontsize=11, color=DARK)
    card("safety_concept.png", d, h=5.0)


memory_safety()
timeline()
setup_world()
civil_war()
quote_card("quote_filho.png",
           "I am no longer willing to deal with the\nnon-technical nonsense — the toxicity,\nthe active sabotage, the ego-driven\npushbacks.",
           "Wedson Almeida Filho", "Former Rust for Linux maintainer (2024)", RED)
quote_card("quote_linus.png",
           "I did not expect the religious arguments.\nIt reminds me of when people argued about\nC versus Assembly. People feel threatened\nby change.",
           "Linus Torvalds", "Creator of Linux — Open Source Summit", DARK)
govt_shield()
cobol_legacy()
safety_concept()
print("done")
