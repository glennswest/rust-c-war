#!/usr/bin/env python3
"""Memory-management act: C/Go/Rust models, GC task explosions on K8s/OpenShift, etcd scaling."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import matplotlib.font_manager as fm
import math, os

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


# ---------------------------------------------------------------- three memory models
def mem_models():
    fig, ax = plt.subplots(figsize=(12.8, 6.2)); fig.patch.set_facecolor("white")
    ax.set_xlim(0, 12); ax.set_ylim(0, 10); ax.axis("off")
    ax.text(6, 9.5, "Three ways to manage memory", ha="center", fontsize=18, fontweight="bold", color=DARK)
    cols = [
        ("C / C++", C_BLUE, "Manual", ["malloc / free by hand",
                                        "Fast, total control",
                                        "Bugs: leaks, double-free,",
                                        "use-after-free  ->  CVEs",
                                        "No pauses, but unsafe"]),
        ("Go", GO_CYAN, "Garbage-collected", ["Automatic — no free()",
                                               "Safe from UAF",
                                               "Cost: stop-the-world",
                                               "GC pauses + CPU assist",
                                               "Non-deterministic latency"]),
        ("Rust", RUST, "Ownership", ["Freed at end of scope",
                                      "Safe AND no GC",
                                      "Borrow checker at compile",
                                      "Deterministic, no pauses",
                                      "Predictable RSS"]),
    ]
    xs = [2.0, 6.0, 10.0]
    for (lang, col, model, pts), x in zip(cols, xs):
        rbox(ax, x-1.85, 0.8, 3.7, 7.9, "white", ec=col, lw=2.5)
        rbox(ax, x-1.85, 7.4, 3.7, 1.3, col, r=0.12)
        ax.text(x, 8.25, lang, ha="center", va="center", fontsize=18, fontweight="bold", color="white")
        ax.text(x, 7.75, model, ha="center", va="center", fontsize=11, color="white")
        for i, p in enumerate(pts):
            ax.text(x-1.65, 6.7-i*1.05, p, ha="left", va="center", fontsize=11, color=DARK)
    ax.text(6, 0.25, "Rust gets C-class control and memory safety — without Go's GC tax",
            ha="center", fontsize=11.5, color=MID, style="italic")
    save(fig, "mem_models.png")


# ---------------------------------------------------------------- GC sawtooth + latency
def gc_explosion():
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(12.6, 6.4), sharex=True,
                                 gridspec_kw={"height_ratios": [1, 1]})
    fig.patch.set_facecolor("white")
    N = 240
    t = [i for i in range(N)]
    # Go heap sawtooth toward a limit, with one runaway "explosion"
    heap = []
    v = 30.0
    for i in range(N):
        v += 1.7
        if v > 78 and (i % 22 < 1):
            v = 34.0  # GC sweep
        if 150 <= i <= 178:
            v += 1.6  # allocation outpaces GC -> climbing toward limit
        heap.append(min(v, 96))
    rust_heap = [31 + 0.6*math.sin(i/12) for i in range(N)]
    a1.axhline(95, color=RED, lw=1.4, ls=(0, (4, 3)))
    a1.text(N-2, 95.5, "memory limit  ->  OOMKill", ha="right", va="bottom", color=RED, fontsize=10, fontweight="bold")
    a1.plot(t, heap, color=GO_CYAN, lw=2.0, label="Go (etcd) — GC sawtooth")
    a1.plot(t, rust_heap, color=RUST, lw=2.2, label="Rust (fastetcd) — flat")
    a1.fill_between(t, rust_heap, color=RUST, alpha=0.10)
    a1.set_ylabel("Heap (MB)", fontsize=11, color=DARK); a1.set_ylim(20, 105)
    a1.legend(fontsize=10, frameon=False, loc="upper left", ncol=2)
    a1.set_title("Memory pressure builds, GC fights to keep up", fontsize=12.5, fontweight="bold", color=DARK)

    # p99 latency: Go spikes at each GC + a big explosion in the climbing window
    lat_go = []
    for i in range(N):
        base = 2.0
        if i % 22 < 1:
            base = 12
        if 150 <= i <= 178:
            base = 12 + (i-150)*2.4  # task explosion: queues grow, latency blows up
        lat_go.append(base + (0.6 if i % 3 else 0))
    lat_rust = [1.6 + (0.3 if i % 5 else 0) for i in range(N)]
    a2.plot(t, lat_go, color=GO_CYAN, lw=2.0, label="Go p99")
    a2.plot(t, lat_rust, color=RUST, lw=2.2, label="Rust p99")
    a2.annotate("task explosion:\nGC assist steals CPU,\nqueues + goroutines pile up",
                xy=(168, 55), xytext=(95, 56), fontsize=10, color=RED, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.8))
    a2.set_ylabel("p99 latency (ms)", fontsize=11, color=DARK); a2.set_ylim(0, 72)
    a2.set_xlabel("time  ->", fontsize=11, color=DARK)
    a2.legend(fontsize=10, frameon=False, loc="upper left")
    for ax in (a1, a2):
        ax.spines[["top", "right"]].set_visible(False); ax.tick_params(colors=DARK, labelsize=10)
        ax.set_xticks([]); ax.set_axisbelow(True); ax.yaxis.grid(True, color="#EEEEEE")
    fig.suptitle("The GC tax is a tail-latency tax  (illustrative)", fontsize=16, fontweight="bold", color=DARK, y=1.0)
    fig.tight_layout(); save(fig, "gc_explosion.png")


# ---------------------------------------------------------------- task-explosion cascade
def gc_cascade():
    fig, ax = plt.subplots(figsize=(11.4, 6.2)); fig.patch.set_facecolor("white")
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    ax.text(5, 9.5, "How a GC stall becomes a cluster outage", ha="center", fontsize=16, fontweight="bold", color=DARK)
    steps = [
        ("Heap grows under load", GO_CYAN),
        ("GC runs — STW pause + GC-assist steals CPU from request handlers", GO_CYAN),
        ("Request latency spikes; work queues + goroutines pile up", "#E08A1E"),
        ("Liveness / readiness probes time out  ·  memory crosses limit", RED),
        ("OOMKill  ->  pod restart  ->  load shifts to peers  ->  repeat", RED),
    ]
    y = 8.0
    for i, (txt, col) in enumerate(steps):
        rbox(ax, 0.7, y-0.55, 8.6, 1.05, "white", ec=col, lw=2.2)
        ax.text(1.05, y, str(i+1), ha="center", va="center", fontsize=15, fontweight="bold", color=col)
        ax.text(1.7, y, txt, ha="left", va="center", fontsize=11.5, color=DARK)
        if i < len(steps)-1:
            ax.add_patch(FancyArrowPatch((5, y-0.58), (5, y-1.0), arrowstyle="-|>", mutation_scale=16, color=MID, lw=2))
        y -= 1.55
    ax.text(5, 0.2, "Realtime, control-plane, and tail-latency-sensitive workloads cannot absorb this",
            ha="center", fontsize=11, color=MID, style="italic")
    save(fig, "gc_cascade.png")


# ---------------------------------------------------------------- etcd memory in OpenShift
def etcd_openshift():
    fig, ax = plt.subplots(figsize=(12.4, 5.8)); fig.patch.set_facecolor("white")
    comps = ["kube-apiserver", "etcd", "kube-controller-mgr", "scheduler", "everything else"]
    vals = [100, 72, 34, 18, 28]
    cols = [MID, RED, MID, MID, "#CFCFCF"]
    y = range(len(comps))[::-1]
    ax.barh(list(y), vals, color=cols, height=0.62)
    for yi, v, c in zip(y, vals, comps):
        ax.text(vals[len(comps)-1-yi] if False else v+1.5, yi, f"{v}", va="center", fontsize=12, color=DARK, fontweight="bold")
    ax.set_yticks(list(y)); ax.set_yticklabels(comps, fontsize=12, color=DARK)
    ax.set_xlabel("relative control-plane memory (illustrative)", fontsize=11, color=DARK)
    ax.set_xlim(0, 115)
    ax.spines[["top", "right"]].set_visible(False); ax.tick_params(colors=DARK)
    # highlight etcd
    ax.text(86, 3, "#2 consumer", va="center", fontsize=12, color=RED, fontweight="bold")
    ax.set_title("etcd is the #2 memory consumer — and the #1 control-plane scaling limit",
                 fontsize=15, fontweight="bold", color=DARK, pad=12)
    fig.tight_layout(); save(fig, "etcd_openshift.png")


# ---------------------------------------------------------------- GOMAXPROC many-core GC storm
def gomaxproc():
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(12.8, 6.0))
    fig.patch.set_facecolor("white")
    cols, rows = 12, 8  # 96 "cores" — a current-gen EPYC / Xeon socket
    cw, ch, gap = 1.0, 1.0, 0.16

    def grid(ax, gc_frac, title, sub, gc_col, app_col, gc_label, app_label):
        ax.set_xlim(0, cols*(cw+gap)+gap); ax.set_ylim(-1.7, rows*(ch+gap)+1.0); ax.axis("off")
        n = cols*rows
        ngc = int(n*gc_frac)
        for idx in range(n):
            r, c = divmod(idx, cols)
            x = gap + c*(cw+gap); y = gap + r*(ch+gap)
            on = idx < ngc
            rbox(ax, x, y, cw, ch, gc_col if on else app_col, r=0.18, z=2)
        ax.text((cols*(cw+gap))/2, rows*(ch+gap)+0.45, title, ha="center", fontsize=15, fontweight="bold", color=DARK)
        ax.text((cols*(cw+gap))/2, -0.7, sub, ha="center", fontsize=10.5, color=MID)
        # legend — only show the GC swatch on a panel that actually has GC
        if ngc > 0:
            rbox(ax, gap, -1.55, 0.6, 0.6, gc_col, r=0.15)
            ax.text(gap+0.85, -1.25, gc_label, va="center", fontsize=9.5, color=DARK)
            rbox(ax, cols*(cw+gap)/2+0.4, -1.55, 0.6, 0.6, app_col, r=0.15)
            ax.text(cols*(cw+gap)/2+1.25, -1.25, app_label, va="center", fontsize=9.5, color=DARK)
        else:
            rbox(ax, gap, -1.55, 0.6, 0.6, app_col, r=0.15)
            ax.text(gap+0.85, -1.25, app_label, va="center", fontsize=9.5, color=DARK)

    grid(axL, 0.86, "Go — during one GC", "GOMAXPROC = NumCPU(): GC workers + mark-assist on (nearly) every core",
         GO_CYAN, "#E4E4E4", "GC worker / assist", "serving requests")
    grid(axR, 0.0, "Rust / fastetcd", "no GC fan-out — cores stay on the work, caches stay warm",
         GO_CYAN, RUST, "GC worker / assist", "app work")
    fig.suptitle("On a 96-core box, one GC = hundreds of threads scanning the heap — and a cold cache",
                 fontsize=15.5, fontweight="bold", color=DARK, y=1.0)
    fig.text(0.5, -0.01, "In a container GOMAXPROC sees HOST cores, not the cgroup limit: a 2-vCPU pod still fans GC across all 96  (fix: automaxprocs)",
             ha="center", fontsize=10, color=RED, style="italic")
    fig.tight_layout(); save(fig, "gomaxproc.png")


mem_models(); gc_explosion(); gc_cascade(); etcd_openshift(); gomaxproc()
print("done")
