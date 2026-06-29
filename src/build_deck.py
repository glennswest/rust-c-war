#!/usr/bin/env python3
"""Build 'Rust vs C in the Linux Kernel' deck in the house Red Hat style.

Style derived from the existing GoLangMaxProc deck:
  - 10x7.5 (4:3), Blank layouts only
  - Title slide: full-width red band on top, big red title, dark subtitle
  - Content slide: gray (F3F3F3) header band + thin red (EE0000) accent line,
    32pt Red Hat Display dark title, 18pt Red Hat Text body
  - Two-column = bullets left / image right ; Full-bleed = image fills slide
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

RED = RGBColor(0xEE, 0x00, 0x00)
DARK = RGBColor(0x15, 0x15, 0x15)
GRAY = RGBColor(0xF3, 0xF3, 0xF3)
MID = RGBColor(0x6A, 0x6A, 0x6A)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

DISPLAY = "Red Hat Display"
TEXT = "Red Hat Text"

HERE = os.path.dirname(__file__)
IMG = os.path.join(HERE, "..", "assets", "images")
OUT = os.path.join(HERE, "..", "dist", "Rust-vs-C-Linux-Kernel.pptx")

prs = Presentation()
prs.slide_width = Inches(10)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = Inches(10), Inches(7.5)


def _set(run, *, size, color, font=TEXT, bold=False, italic=False):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color


def rect(slide, l, t, w, h, color):
    sp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, t, w, h)
    sp.fill.solid()
    sp.fill.fore_color.rgb = color
    sp.line.fill.background()
    sp.shadow.inherit = False
    return sp


def header(slide, title):
    """Gray header band + red accent line + title text."""
    rect(slide, 0, 0, SW, Inches(1.2), GRAY)
    rect(slide, 0, Inches(1.2), SW, Inches(0.1), RED)
    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.22), Inches(9.0), Inches(0.85))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    r = p.add_run(); r.text = title
    _set(r, size=32, color=DARK, font=DISPLAY, bold=True)


def add_bullets(slide, bullets, l, t, w, h, size=18):
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(bullets):
        # item may be (text, level) or text; supports sub-bullets with leading "  "
        text = item
        lvl = 0
        if text.startswith("\t"):
            lvl = 1
            text = text.lstrip("\t")
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.level = lvl
        p.space_after = Pt(10)
        p.line_spacing = 1.08
        bullet = "–  " if lvl else "•  "
        r = p.add_run(); r.text = bullet + text
        _set(r, size=size - (2 if lvl else 0), color=DARK if lvl == 0 else MID)
    return tb


def place_image(slide, path, box_l, box_t, box_w, box_h, frame=False):
    """Fit image inside the box, centered, preserving aspect ratio."""
    iw, ih = Image.open(path).size
    ar = iw / ih
    bw, bh = box_w, box_h
    if bw / bh > ar:
        h = bh; w = int(bh * ar)
    else:
        w = bw; h = int(bw / ar)
    l = box_l + (box_w - w) // 2
    t = box_t + (box_h - h) // 2
    pic = slide.shapes.add_picture(path, l, t, width=w, height=h)
    if frame:
        pic.line.color.rgb = RGBColor(0xDD, 0xDD, 0xDD)
        pic.line.width = Pt(0.75)
    return pic


# ---------------------------------------------------------------- slide builders
def title_slide(title, subtitle, presenter, date, tag, image=None):
    s = prs.slides.add_slide(BLANK)
    rect(s, 0, 0, SW, Inches(1.0), RED)
    # book illustration on the right
    if image:
        place_image(s, os.path.join(IMG, image), Inches(5.95), Inches(1.4),
                    Inches(3.85), Inches(5.85))
    TW = Inches(5.4)  # left text column
    # title
    tb = s.shapes.add_textbox(Inches(0.8), Inches(2.0), TW, Inches(1.9))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run(); r.text = title
    _set(r, size=42, color=RED, font=DISPLAY, bold=True)
    # subtitle
    sb = s.shapes.add_textbox(Inches(0.82), Inches(3.95), TW, Inches(1.2))
    tf = sb.text_frame; tf.word_wrap = True
    r = tf.paragraphs[0].add_run(); r.text = subtitle
    _set(r, size=20, color=DARK, font=DISPLAY)
    # presenter / date
    pb = s.shapes.add_textbox(Inches(0.82), Inches(5.55), TW, Inches(1.2))
    tf = pb.text_frame; tf.word_wrap = True
    for i, line in enumerate([f"Presented by: {presenter}", f"Date: {date}"]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run(); r.text = line
        _set(r, size=14, color=MID)
    # credit tag bottom (optional — credits live on the closing Sources slide)
    if tag:
        eb = s.shapes.add_textbox(Inches(0.82), Inches(6.9), Inches(8.6), Inches(0.5))
        eb.text_frame.word_wrap = True
        r = eb.text_frame.paragraphs[0].add_run(); r.text = tag
        _set(r, size=10, color=MID, italic=True)
    return s


def two_col(title, bullets, image, frame=False, kicker=None):
    s = prs.slides.add_slide(BLANK)
    header(s, title)
    # bullets end at ~6.45; image a touch shorter; kicker sits below in its own band
    body_h = Inches(4.55) if kicker else Inches(5.2)
    add_bullets(s, bullets, Inches(0.5), Inches(1.6), Inches(4.55), body_h, size=17)
    img_h = Inches(4.7) if kicker else Inches(5.3)
    place_image(s, os.path.join(IMG, image), Inches(5.15), Inches(1.6),
                Inches(4.5), img_h, frame=frame)
    if kicker:
        # thin divider rule + italic kicker, clearly below the body
        rect(s, Inches(0.5), Inches(6.62), Inches(9.0), Pt(1.2), RGBColor(0xDD, 0xDD, 0xDD))
        kb = s.shapes.add_textbox(Inches(0.5), Inches(6.72), Inches(9), Inches(0.55))
        kb.text_frame.word_wrap = True
        r = kb.text_frame.paragraphs[0].add_run(); r.text = kicker
        _set(r, size=11, color=MID, italic=True)
    return s


def full_bleed(image, caption=None):
    s = prs.slides.add_slide(BLANK)
    place_image(s, os.path.join(IMG, image), Inches(0.25), Inches(0.35),
                Inches(9.5), Inches(6.8))
    if caption:
        cb = s.shapes.add_textbox(Inches(0.5), Inches(7.05), Inches(9), Inches(0.4))
        cb.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
        r = cb.text_frame.paragraphs[0].add_run(); r.text = caption
        _set(r, size=11, color=MID, italic=True)
    return s


def statement_slide(big, attribution, rule=True):
    s = prs.slides.add_slide(BLANK)
    rect(s, 0, 0, SW, SH, DARK)
    if rule:
        rect(s, 0, Inches(3.05), SW, Inches(0.06), RED)
    tb = s.shapes.add_textbox(Inches(0.8), Inches(2.55), Inches(8.4), Inches(2.4))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = big
    _set(r, size=34, color=WHITE, font=DISPLAY, bold=True)
    # narrower box so longer subtext wraps instead of running edge to edge
    ab = s.shapes.add_textbox(Inches(1.6), Inches(5.25), Inches(6.8), Inches(1.2))
    tf = ab.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.TOP
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = attribution
    _set(r, size=14, color=RGBColor(0xC8, 0xC8, 0xC8), italic=True)
    return s


def references_slide(title, items):
    s = prs.slides.add_slide(BLANK)
    header(s, title)
    tb = s.shapes.add_textbox(Inches(0.5), Inches(1.55), Inches(9.0), Inches(5.6))
    tf = tb.text_frame; tf.word_wrap = True
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(8); p.line_spacing = 1.05
        r = p.add_run(); r.text = it
        _set(r, size=13, color=DARK)
    return s


def links_slide(title, entries, footer=None):
    """entries: str -> section header; (label, url) -> bulleted clickable link."""
    s = prs.slides.add_slide(BLANK)
    header(s, title)
    tb = s.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(9.0), Inches(5.5))
    tf = tb.text_frame; tf.word_wrap = True
    LINK = RGBColor(0x1A, 0x57, 0xC2)
    first = True
    for e in entries:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.line_spacing = 1.03
        if isinstance(e, str):
            p.space_before = Pt(7); p.space_after = Pt(3)
            r = p.add_run(); r.text = e
            _set(r, size=13, color=DARK, font=DISPLAY, bold=True)
        else:
            label, url = e
            p.space_after = Pt(3)
            r = p.add_run(); r.text = "•  " + label + "  —  "
            _set(r, size=11, color=DARK)
            r2 = p.add_run(); r2.text = url
            _set(r2, size=11, color=LINK)
            r2.font.underline = True
            r2.hyperlink.address = url
    if footer:
        fb = s.shapes.add_textbox(Inches(0.5), Inches(6.95), Inches(9.0), Inches(0.45))
        fb.text_frame.word_wrap = True
        r = fb.text_frame.paragraphs[0].add_run(); r.text = footer
        _set(r, size=10, color=MID, italic=True)
    return s


def divider_slide(act, title, subtitle):
    s = prs.slides.add_slide(BLANK)
    rect(s, 0, 0, SW, SH, DARK)
    rect(s, 0, Inches(2.55), SW, Inches(0.9), RED)
    ab = s.shapes.add_textbox(Inches(0.8), Inches(2.62), Inches(8.4), Inches(0.8))
    ab.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    r = ab.text_frame.paragraphs[0].add_run(); r.text = act
    _set(r, size=18, color=WHITE, font=DISPLAY, bold=True)
    tb = s.shapes.add_textbox(Inches(0.8), Inches(3.7), Inches(8.4), Inches(1.2))
    tb.text_frame.word_wrap = True
    p = tb.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = title
    _set(r, size=34, color=WHITE, font=DISPLAY, bold=True)
    sb = s.shapes.add_textbox(Inches(0.8), Inches(4.95), Inches(8.4), Inches(0.8))
    sb.text_frame.word_wrap = True
    sb.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    r = sb.text_frame.paragraphs[0].add_run(); r.text = subtitle
    _set(r, size=15, color=RGBColor(0xC8, 0xC8, 0xC8), italic=True)
    return s


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


# ================================================================ BUILD
s = title_slide(
    "Rust vs C in the Linux Kernel",
    "From the kernel civil war to Rust systems running in production",
    "Glenn West", "June 2026",
    "",  # credits live on the closing Sources & Links slide
    image="title_books.png",
)
notes(s, "Three acts: (I) the C-vs-Rust kernel debate from the article, (II) memory management & the GC tax "
         "on Kubernetes/OpenShift, (III) my own Rust reimplementations — fastetcd and rocketsmbd — measured.")

divider_slide("ACT I", "The Debate", "Memory safety, a kernel civil war, and where Linus landed")

s = two_col(
    "30 Years Built on One Language",
    ["C runs the world — in Linux, Android, phones, servers, the stock market, and spacecraft.",
     "For 30+ years it was built almost entirely on one foundation: the C language.",
     "C gives developers ultimate control over memory — and ultimate responsibility for it.",
     "In 2022 the Rust for Linux project landed in kernel 6.1 — the first real crack in the C-only foundation."],
    "setup_world.png")
notes(s, "Set the stage: C's 30-year dominance, and Rust's 2022 arrival in 6.1.")

s = two_col(
    "A Civil War Erupts",
    ["The kernel mailing list now looks \"less like a collaborative forum, more like a public divorce.\"",
     "Two camps: old-guard C maintainers vs. a new generation of Rust developers.",
     "It has turned toxic: top maintainers are quitting and the dispute spilled into public feuds.",
     "The fight is no longer really about syntax — it's about the future of global IT infrastructure."],
    "civil_war.png")
notes(s, "The conflict framing. 'Public divorce' is a direct paraphrase from the article.")

s = full_bleed("timeline.png", "From the 2022 merge to an open maintainer civil war.")
notes(s, "Timeline anchors the story. Dates per the article's framing (some events are 2024; the Torvalds keynote is dated 2026 in the piece).")

s = two_col(
    "The Catalyst: Non-Technical Nonsense",
    ["Wedson Almeida Filho, a top Rust for Linux maintainer, stepped down in 2024.",
     "Not because the code failed — because of the culture.",
     "He said some senior C maintainers weren't just skeptical; they were actively blocking Rust.",
     "Asahi Linux's Hector Martin hit \"a brick wall\" trying to use Rust for VFS bindings, sparking a public feud."],
    "quote_filho.png")
notes(s, "The human flashpoint: Filho's resignation letter + Martin / Asahi VFS clash.")

s = two_col(
    "C vs Rust: The Core Difference",
    ["C: manual memory control — one mistake becomes a buffer overflow or use-after-free.",
     "Those bugs surface at runtime, often as a security CVE.",
     "Rust: ownership + borrow checker mathematically reject these bugs at compile time.",
     "The unsafe code simply never ships — safety is enforced by the compiler, not by discipline."],
    "safety_concept.png")
notes(s, "The technical 'why' behind the whole fight — memory safety by construction.")

s = full_bleed("memory_safety.png",
               "Sources: Microsoft MSRC; Google Android Security.")
notes(s, "Hard data. ~70% of severe Microsoft CVEs are memory-safety; Android's memory-safety vulns fell 76% -> 35% as Rust was adopted.")

s = two_col(
    "The Government Steps In",
    ["The White House Office of the National Cyber Director (ONCD) published \"Back to the Building Blocks\" (2024).",
     "It explicitly urges industry to move off C / C++ toward memory-safe languages.",
     "Microsoft and Google had already reached the same conclusion with their own data.",
     "When the White House calls your codebase a national-security liability, \"we've always used C\" stops being an engineering argument."],
    "govt_shield.png")
notes(s, "Memory safety reframed as national security. ONCD report is real and citable.")

s = two_col(
    "The Godfather Speaks",
    ["Torvalds historically defended C ruthlessly — and roasted bad code.",
     "At the Open Source Summit he addressed the civil war head-on.",
     "To the C veterans' shock, he defended the Rust push and called out the obstruction.",
     "He likened the resistance to old \"C vs. Assembly\" fights: people feel threatened by change."],
    "quote_linus.png")
notes(s, "The pivot: Linus siding with Rust's direction and naming the 'religious arguments'.")

s = two_col(
    "The Legacy-ification of C",
    ["This is what happened to COBOL in banking — still everywhere, no longer where new work starts.",
     "Billions of lines of C aren't going anywhere soon.",
     "But starting a brand-new systems project in C today is increasingly seen as technical negligence.",
     "Top engineers watch this drama and make career choices accordingly — a hiring signal, not just a tech one."],
    "cobol_legacy.png")
notes(s, "The strategic takeaway for CTOs / engineering managers.")

s = statement_slide("“The civil war is ending. And C has already lost.”",
                    "The tech giants demand memory safety. The government mandates it. Linus cleared the path.")
notes(s, "The article's closing thesis, stated as the deck's punchline. Note: this is the author's editorial conclusion.")

# ================================================================ ACT II — Memory management
divider_slide("ACT II", "Memory Management Is the Real Battleground",
              "Safety is half the story — how you free memory decides whether you scale")

s = full_bleed("mem_models.png", "C: manual & unsafe.  Go: safe but garbage-collected.  Rust: safe and GC-free.")
notes(s, "The article fixates on safety, but the bigger production issue is HOW memory is reclaimed. "
         "C = manual (fast, unsafe). Go = GC (safe, but pauses). Rust = ownership (safe AND no GC).")

s = full_bleed("gc_explosion.png", "Illustrative: GC heap sawtooth and the tail-latency spikes it creates.")
notes(s, "The hidden tax of GC. Heap sawtooths toward the limit; every collection is a latency spike. "
         "Under pressure GC-assist steals CPU from request handlers and p99 explodes. Rust stays flat.")

s = two_col(
    "Task Explosions on Kubernetes / OpenShift",
    ["Under load the Go heap climbs; GC kicks in and STW pauses + GC-assist steal CPU from request handlers.",
     "Latency spikes, work queues and goroutines pile up — a self-feeding \"task explosion.\"",
     "Probes time out; memory crosses the cgroup limit; the pod is OOMKilled and the cascade repeats on its peers.",
     "Realtime and control-plane work can't absorb this — arguably the largest unsolved issue across Go and K8s at scale."],
    "gc_cascade.png", kicker="GC turns a memory blip into a cluster-wide availability event.")
notes(s, "The core argument the user wants front-and-center: GC-driven task explosions are the #1 scaling pain in K8s/OpenShift.")

s = full_bleed("gomaxproc.png",
               "Go defaults GOMAXPROC to every core — so one GC fans out across the whole box and the cache goes cold.")
notes(s, "GOMAXPROC = runtime.NumCPU() by default. On current-gen AMD/Intel (64–192 cores) a single GC spins up GC "
         "workers + mark-assist on nearly every core — hundreds of threads scanning the heap at once, invalidating "
         "L1/L2/L3 and saturating NUMA links. In containers GOMAXPROC sees host cores, not the cgroup limit "
         "(fix: automaxprocs). See the house GoLangMaxProc deck.")

s = statement_slide("Lighting up the whole box for “garbage” is like turning off life support to clean the floor.",
                    "Real-time telco, trading and control systems can't pause — a whole-box GC freeze drops customer calls by the millions.",
                    rule=False)
notes(s, "User's framing, verbatim intent: this is not an abstract heap concern. Real-time means the business stops. "
         "Mission-critical telco systems drop calls in the millions when the machine freezes for GC.")

s = full_bleed("etcd_openshift.png",
               "etcd's heap grows with object count, watches and leases — GC scans grow with it.")
notes(s, "etcd is the #2 memory consumer in the control plane and the single largest factor in scaling OpenShift. "
         "Bigger heap -> longer GC scans -> election timeouts and jitter exactly where you can least afford them.")

# ================================================================ ACT III — Rust systems, measured
divider_slide("ACT III", "Rust Systems, Measured",
              "Two from-scratch reimplementations: fastetcd and rocketsmbd")

s = two_col(
    "Everything Is a Crate",
    ["Rust code is composed from crates via cargo and crates.io — versioned, reproducible builds.",
     "In the kernel it's no_std: just core + alloc + vendored crates, no libstd.",
     "The same model ships userspace systems: rocketsmbd is literally `cargo install rocketsmbd`.",
     "fastetcd is a cargo workspace of focused crates: proto, raft, storage, server, ctl."],
    "crates.png")
notes(s, "Bridge slide: how Rust is actually built, and how it maps to both kernel and the user's projects.")

s = two_col(
    "One Allocator, Made Explicit",
    ["Rust routes allocation through alloc / GlobalAlloc — the same kmalloc / page allocator C uses.",
     "Allocation is fallible: it returns a Result instead of a silent OOM or a hidden retry.",
     "No garbage collector and no hidden frees — memory is released deterministically at end of scope.",
     "Result: predictable RSS. rocketsmbd held a ~1.7 MB RSS flat across a 1,000-round, ~100k-mount soak."],
    "allocator.png")
notes(s, "Why Rust's memory model directly answers Act II: deterministic, GC-free, fallible allocation.")

s = two_col(
    "fastetcd — etcd Without the GC",
    ["A from-scratch Rust implementation of the etcd v3 gRPC wire protocol — drop-in for etcdctl / etcd-client.",
     "Multi-node from day one: Raft via openraft 0.9; MVCC revisions, leases, watches, txn.",
     "Two storage engines: cross-platform redb, and a Linux io_uring engine via tokio-uring.",
     "Goal: smaller idle RSS than etcd and p99 at/below upstream — with no GC jitter on the apply path."],
    "fastetcd_hero.png", kicker="Directly attacks the Act II problem: a no-GC etcd.")
notes(s, "Case study 1. fastetcd is the concrete answer to the etcd-GC scaling problem from Act II.")

s = full_bleed("etcd_compare.png", "~12.6k LOC of Rust vs ~150k+ LOC of Go; 9.7 MB vs ~23 MB; no GC stalls.")
notes(s, "fastetcd vs etcd, measured. Wire-compatible, smaller, GC-free.")

s = two_col(
    "rocketsmbd — a From-Scratch smbd on io_uring",
    ["A complete SMB2/SMB3 file server (the Linux default is Samba's smbd), written in Rust.",
     "io_uring end-to-end — accept, recv, send and file I/O all flow through one ring per worker.",
     "SMB 2.0.2–3.1.1 with NTLMv2, signing, SMB3 multichannel and AES-GCM/CCM encryption.",
     "Already shipping: on Fedora COPR, source on GitHub, and in Fedora package review (Bugzilla)."],
    "rocketsmbd_hero.png", kicker="copr: glennswest/rocketsmbd  ·  github.com/glennswest/rocketsmbd  ·  RHBZ 2488339")
notes(s, "Case study 2. rocketsmbd is real and shipping: COPR build, GitHub repo, Fedora review bug 2488339.")

s = full_bleed("smb_size.png", "~270x less source than Samba; a single 0.55 MB static binary vs smbd + dozens of libs.")
notes(s, "Code and footprint: rocketsmbd 7,294 LOC / 0.55 MB static vs Samba ~2M LOC / ~40 MB of binaries+libs.")

s = full_bleed("uring_path.png", "Zero-copy: kernel splices page-cache pages straight to the socket.")
notes(s, "Why io_uring: batched submission (fewer syscalls) + zero-copy splice read path = ~0.03 s CPU per GiB.")

s = full_bleed("smb_perf.png", "Same host, vs Samba. Multichannel adds linear scale-out across cores.")
notes(s, "rocketsmbd vs Samba throughput: 4.3x faster reads, ~1.6x writes, 21 GB/s (169 Gbps) on 4-channel loopback.")

# ================================================================ Close
s = statement_slide("Safe, small, and GC-free — measured, not theoretical.",
                    "Rust isn't just safer C. It removes the GC tax that limits Go and Kubernetes at scale.")
notes(s, "Tie the three acts together: the kernel debate is about safety; the bigger production win is GC-free systems; "
         "fastetcd and rocketsmbd prove it with real numbers and a shipping package.")

links_slide(
    "Sources & Links",
    [
        "Act I — the kernel debate",
        ("Oz, \"Linus Torvalds Just Picked a Side in the Linux Civil War,\" The Tech Notes (Medium, Jun 2026)",
         "https://medium.com/the-tech-notes/linus-torvalds-just-picked-a-side-in-the-linux-civil-war-and-c-developers-are-furious-b2cc8a3c7ee0"),
        ("Microsoft MSRC — \"A proactive approach to more secure code\" (~70% memory-safety CVEs)",
         "https://msrc.microsoft.com/blog/2019/07/a-proactive-approach-to-more-secure-code/"),
        ("Google Security Blog — \"Memory Safe Languages in Android 13\" (76% → 35%)",
         "https://security.googleblog.com/2022/12/memory-safe-languages-in-android-13.html"),
        ("White House ONCD (2024) — \"Back to the Building Blocks\"",
         "https://www.whitehouse.gov/oncd/briefing-room/2024/02/26/press-release-technical-report/"),
        ("Rust for Linux project  ·  LKML threads (Almeida Filho, Hector Martin)",
         "https://rust-for-linux.com/"),
        "Act II — memory management & the GC tax",
        ("Go runtime — GOMAXPROCS defaults to NumCPU()",
         "https://pkg.go.dev/runtime#GOMAXPROCS"),
        ("uber-go/automaxprocs — make GOMAXPROC respect the cgroup CPU limit",
         "https://github.com/uber-go/automaxprocs"),
        "Act III — projects (Glenn West)",
        ("rocketsmbd — Rust SMB2/SMB3 server on io_uring",
         "https://github.com/glennswest/rocketsmbd"),
        ("rocketsmbd on Fedora COPR",
         "https://copr.fedorainfracloud.org/coprs/glennswest/rocketsmbd/"),
        ("rocketsmbd — Fedora package review (RHBZ 2488339)",
         "https://bugzilla.redhat.com/show_bug.cgi?id=2488339"),
        ("fastetcd — Rust etcd v3 (openraft; redb + io_uring)",
         "https://github.com/glennswest/fastetcd"),
    ],
    footer="Act I narrative is editorial (credit: The Tech Notes, Medium); cited data points are independently "
           "verifiable. Measurements: rocketsmbd 7,294 LOC / 0.55 MB · fastetcd ~12.6k LOC / 9.7 MB. GC charts illustrative.")

prs.save(OUT)
print("saved", OUT, "with", len(prs.slides._sldIdLst), "slides")
