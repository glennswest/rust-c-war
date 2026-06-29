#!/usr/bin/env python3
"""Visuals for Act II — Rust systems in practice (crates, allocator, rocketsmbd, fastetcd)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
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


def rbox(ax, x, y, w, h, fc, ec="none", lw=0, r=0.12, alpha=1.0, z=2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.02,rounding_size={r}",
                 fc=fc, ec=ec, lw=lw, alpha=alpha, zorder=z, mutation_aspect=1))


def card(name, draw, w=6.6, h=5.0):
    fig, ax = plt.subplots(figsize=(w, h)); fig.patch.set_facecolor("white")
    ax.set_xlim(0, 10); ax.set_ylim(0, 10 * h / w); ax.axis("off")
    draw(ax, 10, 10 * h / w); save(fig, name)


# ---------------------------------------------------------------- crates model
def crates():
    def d(ax, W, H):
        ax.text(W/2, H-0.5, "Everything is a crate", ha="center", fontsize=16, fontweight="bold", color=DARK)
        # cargo at top
        rbox(ax, 1.5, H-1.9, 7.0, 0.9, DARK, r=0.15)
        ax.text(W/2, H-1.45, "cargo  +  crates.io", ha="center", va="center", fontsize=14, color="white", fontweight="bold")
        cols = [("core", "no_std\nintrinsics", C_BLUE), ("alloc", "Box, Vec,\nString", RUST), ("std", "(userspace\nonly)", MID)]
        xs = [2.0, 5.0, 8.0]
        for (lab, sub, col), x in zip(cols, xs):
            rbox(ax, x-1.2, H-3.7, 2.4, 1.3, "white", ec=col, lw=2.5)
            ax.text(x, H-2.85, lab, ha="center", fontsize=14, fontweight="bold", color=col)
            ax.text(x, H-3.35, sub, ha="center", fontsize=9.5, color=DARK)
        ax.text(W/2, 0.55, "Kernel Rust = no_std: core + alloc + vendored crates, no libstd",
                ha="center", fontsize=10.5, color=MID, style="italic")
    card("crates.png", d)


# ---------------------------------------------------------------- allocator
def allocator():
    def d(ax, W, H):
        ax.text(W/2, H-0.5, "One allocator, made explicit", ha="center", fontsize=16, fontweight="bold", color=DARK)
        rbox(ax, 1.2, H-2.3, 7.6, 1.1, "#EAF0FB", ec=C_BLUE, lw=2)
        ax.text(W/2, H-1.75, "Rust  alloc  ·  #[global_allocator] / GlobalAlloc", ha="center", va="center",
                fontsize=12.5, color=DARK, fontweight="bold")
        ax.add_patch(FancyArrowPatch((W/2, H-2.35), (W/2, H-3.0), arrowstyle="-|>", mutation_scale=18, color=DARK, lw=2))
        rbox(ax, 1.2, H-4.1, 7.6, 1.0, "#FBEAE2", ec=RUST, lw=2)
        ax.text(W/2, H-3.6, "kmalloc / page allocator   (GFP_KERNEL, GFP_ATOMIC)", ha="center", va="center",
                fontsize=12, color=DARK)
        for i, t in enumerate(["Fallible alloc: returns Result, not a silent OOM",
                                "No GC, no hidden frees — deterministic RSS",
                                "Same kernel allocator C uses, with safe ownership on top"]):
            ax.text(1.4, 0.95-i*0.42, "•  " + t, ha="left", fontsize=10.5, color=DARK)
    card("allocator.png", d, h=5.2)


# ---------------------------------------------------------------- LOC / binary scorecard (smbd)
def smb_size():
    fig, axes = plt.subplots(1, 2, figsize=(12.4, 5.6)); fig.patch.set_facecolor("white")
    # LOC (log scale)
    ax = axes[0]
    ax.bar(["rocketsmbd\n(Rust)", "Samba smbd\n(C)"], [7294, 2000000], color=[RUST, C_BLUE], width=0.6)
    ax.set_yscale("log"); ax.set_ylim(1e3, 5e6)
    ax.text(0, 7294*1.4, "7,294", ha="center", fontsize=16, fontweight="bold", color=RUST)
    ax.text(1, 2000000*1.4, "~2,000,000", ha="center", fontsize=16, fontweight="bold", color=C_BLUE)
    ax.set_title("Source lines of code (log scale)", fontsize=14, fontweight="bold", color=DARK, pad=10)
    ax.text(0.5, 3.0e6, "≈ 270× less code", ha="center", color=RED, fontsize=12, fontweight="bold")
    # binary / deps
    ax = axes[1]
    ax.bar(["rocketsmbd", "Samba smbd"], [0.55, 40], color=[RUST, C_BLUE], width=0.6)
    ax.text(0, 1.6, "0.55 MB", ha="center", fontsize=15, fontweight="bold", color=RUST)
    ax.text(1, 41.5, "~40 MB", ha="center", fontsize=15, fontweight="bold", color=C_BLUE)
    ax.set_ylim(0, 50)
    ax.set_title("On-disk footprint  ·  1 static binary vs smbd + dozens of libs",
                 fontsize=12.5, fontweight="bold", color=DARK, pad=10)
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False); ax.tick_params(labelsize=11, colors=DARK)
        ax.set_axisbelow(True); ax.yaxis.grid(True, color="#EEEEEE")
    fig.suptitle("rocketsmbd vs the Linux default smbd", fontsize=17, fontweight="bold", color=DARK, y=1.0)
    fig.tight_layout(); save(fig, "smb_size.png")


# ---------------------------------------------------------------- perf chart (smbd)
def smb_perf():
    fig, ax = plt.subplots(figsize=(12.2, 5.8)); fig.patch.set_facecolor("white")
    groups = ["1 GiB sequential\nread", "512 MiB sequential\nwrite"]
    rocket = [6.0, 1.0]; samba = [1.4, 0.64]
    x = range(len(groups)); w = 0.34
    b1 = ax.bar([i-w/2 for i in x], rocket, w, color=RUST, label="rocketsmbd")
    b2 = ax.bar([i+w/2 for i in x], samba, w, color=C_BLUE, label="Samba")
    for b, vals in [(b1, rocket), (b2, samba)]:
        for rect, v in zip(b, vals):
            ax.text(rect.get_x()+rect.get_width()/2, v+0.08, f"{v} GB/s", ha="center", fontsize=12.5, fontweight="bold", color=DARK)
    ax.set_xticks(list(x)); ax.set_xticklabels(groups, fontsize=12)
    ax.set_ylabel("GB/s (same host)", fontsize=12, color=DARK); ax.set_ylim(0, 7.2)
    ax.legend(fontsize=12, frameon=False, loc="upper right")
    ax.spines[["top", "right"]].set_visible(False); ax.tick_params(colors=DARK)
    ax.set_axisbelow(True); ax.yaxis.grid(True, color="#EEEEEE")
    ax.text(0, 6.6, "4.3× faster reads", ha="center", color=RED, fontsize=12.5, fontweight="bold")
    fig.suptitle("Single-client throughput  ·  + 21 GB/s (169 Gbps) with 4-channel SMB3 multichannel",
                 fontsize=14.5, fontweight="bold", color=DARK, y=0.99)
    fig.tight_layout(); save(fig, "smb_perf.png")


# ---------------------------------------------------------------- why io_uring path
def uring_path():
    fig, ax = plt.subplots(figsize=(12.6, 5.8)); fig.patch.set_facecolor("white")
    ax.set_xlim(0, 13); ax.set_ylim(0, 6); ax.axis("off")
    ax.text(6.5, 5.6, "Why io_uring: the zero-copy READ path", ha="center", fontsize=17, fontweight="bold", color=DARK)
    # ring
    rbox(ax, 0.5, 2.3, 2.0, 1.4, DARK, r=0.2)
    ax.text(1.5, 3.0, "io_uring\n1 ring /\nworker", ha="center", va="center", fontsize=11, color="white", fontweight="bold")
    nodes = [("page\ncache", "#EAF0FB", C_BLUE, 3.6),
             ("pipe", GRAY, MID, 6.2),
             ("socket", "#E9F6EE", GREEN, 8.8),
             ("client", "#FBEAE2", RUST, 11.4)]
    for lab, fc, ec, x in nodes:
        rbox(ax, x-0.95, 2.45, 1.9, 1.1, fc, ec=ec, lw=2)
        ax.text(x, 3.0, lab, ha="center", va="center", fontsize=12, color=DARK, fontweight="bold")
    labels = ["splice", "send +\nsplice", "TCP"]
    for (x0, x1), lb in zip([(4.55, 5.25), (7.15, 7.85), (9.75, 10.45)], labels):
        ax.add_patch(FancyArrowPatch((x0, 3.0), (x1, 3.0), arrowstyle="-|>", mutation_scale=18, color=DARK, lw=2))
        ax.text((x0+x1)/2, 3.45, lb, ha="center", fontsize=9, color=MID)
    ax.add_patch(FancyArrowPatch((2.5, 3.0), (2.65, 3.0), arrowstyle="-|>", mutation_scale=16, color=DARK, lw=2))
    ax.text(6.5, 1.55, "File data never enters userspace — kernel splices page-cache pages straight to the socket.",
            ha="center", fontsize=11.5, color=DARK)
    for i, t in enumerate(["Accept, recv, send and file I/O all batch through one ring — far fewer syscalls / context switches",
                           "No read()/write() copy into a userspace buffer  ->  ~0.03 s CPU per GiB served"]):
        ax.text(6.5, 0.95-i*0.45, "•  " + t, ha="center", fontsize=10.5, color=MID)
    save(fig, "uring_path.png")


# ---------------------------------------------------------------- etcd scorecard
def etcd_compare():
    fig, ax = plt.subplots(figsize=(11.6, 6.0)); fig.patch.set_facecolor("white")
    ax.set_xlim(0, 12); ax.set_ylim(0, 10); ax.axis("off")
    ax.text(6, 9.4, "fastetcd  vs  etcd", ha="center", fontsize=20, fontweight="bold", color=DARK)
    ax.text(3.4, 8.5, "fastetcd (Rust)", ha="center", fontsize=14, fontweight="bold", color=RUST)
    ax.text(8.7, 8.5, "etcd (Go)", ha="center", fontsize=14, fontweight="bold", color=GO_CYAN)
    rows = [("Language", "Rust — no GC", "Go — GC pauses"),
            ("Core source", "~12,600 LOC", "~150,000+ LOC"),
            ("Binary size", "9.7 MB", "~23 MB"),
            ("Consensus", "openraft 0.9", "raft (custom)"),
            ("Wire protocol", "etcd v3 gRPC — drop-in", "etcd v3 gRPC"),
            ("Storage", "redb  +  io_uring (Linux)", "boltdb / bbolt"),
            ("Apply-path jitter", "no GC stalls", "GC-induced p99 spikes")]
    y = 7.9
    for i, (k, a, b) in enumerate(rows):
        if i % 2 == 0:
            rbox(ax, 0.4, y-0.48, 11.2, 0.92, GRAY, r=0.1, z=1)
        ax.text(2.0, y, k, ha="center", va="center", fontsize=11.5, color=DARK, fontweight="bold")
        ax.text(5.2, y, a, ha="left", va="center", fontsize=11.5, color=RUST)
        ax.text(8.4, y, b, ha="left", va="center", fontsize=11.5, color=MID)
        y -= 1.05
    ax.text(6, 0.5, "Wire-compatible: unmodified etcdctl / etcd-client talk to fastetcd unchanged",
            ha="center", fontsize=10.5, color=MID, style="italic")
    save(fig, "etcd_compare.png")


crates(); allocator(); smb_size(); smb_perf(); uring_path(); etcd_compare()
print("done")
