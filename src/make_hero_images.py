#!/usr/bin/env python3
"""Hero/architecture cards for the fastetcd and rocketsmbd case-study intro slides."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import matplotlib.font_manager as fm
import os

RED = "#EE0000"; DARK = "#151515"; GRAY = "#F3F3F3"; MID = "#8A8A8A"
C_BLUE = "#4B6EAF"; RUST = "#D8612E"; GREEN = "#2E8B57"; GO_CYAN = "#00ADD8"

import glob as _glob
for _f in _glob.glob(os.path.expanduser("~/Library/Fonts") + "/RedHat*[wght].ttf"):
    try:
        fm.fontManager.addfont(_f)
    except Exception:
        pass
plt.rcParams["font.family"] = "Red Hat Text"

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "images")


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig); print("wrote", name)


def rbox(ax, x, y, w, h, fc, ec="none", lw=0, r=0.12, z=2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.02,rounding_size={r}",
                 fc=fc, ec=ec, lw=lw, zorder=z, mutation_aspect=1))


def fastetcd_hero():
    fig, ax = plt.subplots(figsize=(6.6, 5.2)); fig.patch.set_facecolor("white")
    ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.axis("off")
    layers = [
        ("etcdctl / etcd-client  (unmodified)", MID, 7.0, "white", MID),
        ("tonic gRPC — KV · Watch · Lease · Auth", C_BLUE, 5.6, "#EAF0FB", DARK),
        ("openraft 0.9 — consensus & replication", RUST, 4.4, "#FBEAE2", DARK),
        ("MVCC — revisions · leases · txn", GREEN, 3.2, "#E9F6EE", DARK),
        ("redb (default)   |   io_uring (Linux)", DARK, 2.0, GRAY, DARK),
    ]
    for txt, ec, y, fc, tc in layers:
        rbox(ax, 0.6, y, 8.8, 1.0, fc, ec=ec, lw=2)
        ax.text(5.0, y+0.5, txt, ha="center", va="center", fontsize=11.5, color=tc, fontweight="bold")
    for y in (6.85, 5.45, 4.25, 3.05):
        ax.annotate("", xy=(5, y-0.02), xytext=(5, y+0.12),
                    arrowprops=dict(arrowstyle="-|>", color=MID, lw=1.6))
    ax.text(5.0, 1.1, "drop-in etcd v3  ·  no GC  ·  ~12.6k LOC  ·  9.7 MB",
            ha="center", fontsize=10.5, color=RED, fontweight="bold")
    save(fig, "fastetcd_hero.png")


def rocketsmbd_hero():
    fig, ax = plt.subplots(figsize=(6.6, 5.2)); fig.patch.set_facecolor("white")
    ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.axis("off")
    rbox(ax, 0.6, 6.6, 8.8, 1.0, "white", ec=MID, lw=2)
    ax.text(5, 7.1, "Windows  ·  cifs.ko  clients", ha="center", va="center", fontsize=11.5, color=DARK, fontweight="bold")
    ax.text(5, 6.25, "SMB 2.0.2 – 3.1.1  (NTLMv2 · signing · AES-GCM/CCM)", ha="center", fontsize=9.5, color=MID)
    rbox(ax, 0.6, 3.9, 8.8, 1.9, "#FBEAE2", ec=RUST, lw=2.5)
    ax.text(5, 5.35, "rocketsmbd", ha="center", fontsize=16, fontweight="bold", color=RUST)
    ax.text(5, 4.75, "one io_uring ring per worker", ha="center", fontsize=11, color=DARK)
    ax.text(5, 4.25, "multichannel · leases · byte-range locks · change-notify", ha="center", fontsize=9, color=MID)
    rbox(ax, 0.6, 2.4, 8.8, 1.0, "#E9F6EE", ec=GREEN, lw=2)
    ax.text(5, 2.9, "zero-copy splice:  page cache  ->  pipe  ->  socket", ha="center", va="center", fontsize=11, color=DARK, fontweight="bold")
    for y in (6.5, 3.85):
        ax.annotate("", xy=(5, y-0.02), xytext=(5, y+0.12), arrowprops=dict(arrowstyle="-|>", color=MID, lw=1.6))
    ax.text(5.0, 1.5, "static 0.55 MB  ·  7.3k LOC  ·  io_uring >= 5.15", ha="center", fontsize=10.5, color=RED, fontweight="bold")
    save(fig, "rocketsmbd_hero.png")


fastetcd_hero(); rocketsmbd_hero()
print("done")
