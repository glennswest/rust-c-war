#!/usr/bin/env python3
"""Title-slide illustration: homage to the two iconic books —
K&R 'The C Programming Language' beside 'The Rust Programming Language' (Ferris)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse, Circle, Rectangle, Polygon
import matplotlib.font_manager as fm
import glob, os

DARK = "#151515"; CREAM = "#F2EEDF"; TEAL = "#1C8C84"; INK = "#1A1A1A"
RUST = "#D9602E"; RUSTDK = "#B84A1E"; WHITE = "#FFFFFF"; SHADOW = "#00000022"

for _f in glob.glob(os.path.expanduser("~/Library/Fonts") + "/RedHat*[wght].ttf"):
    try:
        fm.fontManager.addfont(_f)
    except Exception:
        pass
plt.rcParams["font.family"] = "Red Hat Text"

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "images")


def rbox(ax, x, y, w, h, fc, ec="none", lw=0, r=0.06, z=2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.0,rounding_size={r}",
                 fc=fc, ec=ec, lw=lw, zorder=z, mutation_aspect=1))


def c_book(ax, x0, y0, w, h):
    # drop shadow + cover
    rbox(ax, x0+0.12, y0-0.12, w, h, "#0000001A", z=1)
    rbox(ax, x0, y0, w, h, CREAM, ec="#C9C2A8", lw=1.2, z=2)
    # spine highlight
    ax.add_patch(Rectangle((x0, y0), 0.10, h, color="#D8D2BC", zorder=3))
    # teal title band
    bandh = h*0.20
    ax.add_patch(Rectangle((x0+0.10, y0+h-bandh-0.22*h), w-0.10, bandh, color=TEAL, zorder=3))
    cx = x0 + w/2 + 0.05
    ax.text(cx, y0+h-0.22*h-bandh/2, "The C\nProgramming\nLanguage", ha="center", va="center",
            fontsize=12.5, color=WHITE, fontweight="bold", zorder=4, linespacing=1.0)
    # authors
    ax.text(cx, y0+h*0.40, "Brian W. Kernighan", ha="center", fontsize=10, color=INK, zorder=4)
    ax.text(cx, y0+h*0.33, "Dennis M. Ritchie", ha="center", fontsize=10, color=INK, zorder=4)
    # edition + publisher footer
    ax.text(cx, y0+h*0.55, "SECOND EDITION", ha="center", fontsize=7.5, color="#777777", zorder=4)
    ax.add_patch(Rectangle((x0+0.10, y0+0.04*h), w-0.10, 0.5, color="#E7E1CC", zorder=3))
    ax.text(cx, y0+0.04*h+0.25, "PRENTICE HALL  ·  ANSI C", ha="center", va="center",
            fontsize=7, color="#5B5B5B", zorder=4)


def ferris(ax, cx, cy, s, body=WHITE, edge="#F6C9B0"):
    # friendly crab: rounded body, eyes on stalks, two claws, little legs
    ax.add_patch(Ellipse((cx, cy), 2.1*s, 1.35*s, color=body, zorder=5))
    # legs
    for dx in (-0.95, -0.62, 0.62, 0.95):
        ax.plot([cx+dx*s, cx+dx*1.35*s], [cy-0.45*s, cy-0.95*s], color=body, lw=3*s, zorder=4,
                solid_capstyle="round")
    # claws
    for sgn in (-1, 1):
        ax.add_patch(Ellipse((cx+sgn*1.25*s, cy+0.15*s), 0.7*s, 0.5*s, angle=sgn*20, color=body, zorder=6))
        ax.plot([cx+sgn*0.95*s, cx+sgn*1.05*s], [cy+0.1*s, cy+0.12*s], color=body, lw=3*s, zorder=5,
                solid_capstyle="round")
    # eyes on stalks
    for sgn in (-1, 1):
        ax.plot([cx+sgn*0.30*s, cx+sgn*0.40*s], [cy+0.55*s, cy+0.95*s], color=body, lw=2.6*s, zorder=6,
                solid_capstyle="round")
        ax.add_patch(Circle((cx+sgn*0.42*s, cy+1.02*s), 0.18*s, color=body, zorder=7))
        ax.add_patch(Circle((cx+sgn*0.42*s, cy+1.04*s), 0.08*s, color=INK, zorder=8))
    # smile
    ax.plot([cx-0.32*s, cx, cx+0.32*s], [cy-0.05*s, cy-0.20*s, cy-0.05*s], color=RUSTDK, lw=2.2*s,
            zorder=7, solid_capstyle="round")


def rust_book(ax, x0, y0, w, h):
    rbox(ax, x0+0.12, y0-0.12, w, h, "#0000001A", z=1)
    rbox(ax, x0, y0, w, h, RUST, ec=RUSTDK, lw=1.2, z=2)
    ax.add_patch(Rectangle((x0, y0), 0.10, h, color=RUSTDK, zorder=3))
    cx = x0 + w/2 + 0.05
    ax.text(cx, y0+h-0.13*h, "The Rust\nProgramming Language", ha="center", va="center",
            fontsize=12, color=WHITE, fontweight="bold", zorder=4, linespacing=1.0)
    ferris(ax, cx, y0+h*0.45, s=0.95*(w/4.3))
    ax.text(cx, y0+h*0.12, "Steve Klabnik  &  Carol Nichols", ha="center", fontsize=8.5,
            color=WHITE, zorder=4)


fig, ax = plt.subplots(figsize=(7.6, 8.0))
fig.patch.set_facecolor("white")
ax.set_xlim(0, 10); ax.set_ylim(0, 10.6); ax.axis("off")
# subtle desk line
ax.plot([0.2, 9.8], [1.25, 1.25], color="#E2E2E2", lw=2, zorder=0)
c_book(ax, 0.5, 1.3, 4.35, 8.2)
rust_book(ax, 5.25, 1.3, 4.35, 8.2)
fig.savefig(os.path.join(OUT, "title_books.png"), dpi=200, bbox_inches="tight", facecolor="white")
plt.close(fig)
print("wrote title_books.png")
