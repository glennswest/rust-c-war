# CLAUDE.md — rust-c-war

A generated team-sharing presentation. Inherits the cross-project rules in
`../CLAUDE.md` and the global `~/.claude/CLAUDE.md`.

## What this is

`Rust vs C in the Linux Kernel` — a 28-slide talk in three acts (the kernel
debate → memory management & the GC tax on Kubernetes/OpenShift → two measured
Rust reimplementations, fastetcd and rocketsmbd). The deck is built
programmatically so it stays editable and reproducible.

## Version

`0.1.0`. Version locations: `CHANGELOG.md` heading and `VERSION`.

## House style (do not drift)

- 10×7.5 (4:3), Blank layouts only.
- Title slide: full-width red `#EE0000` band on top, big red title, dark subtitle.
- Content slide: gray `#F3F3F3` header band + thin red accent line; 32pt
  Red Hat Display title; 18pt Red Hat Text body.
- Slide types: **two-column** (bullets left / image right) and **full-bleed**
  image; plus dark **divider** and **statement** slides for act breaks.
- Fonts: Red Hat Display (headings), Red Hat Text (body) — also used in charts.

## Build pipeline

`src/make_*.py` generate PNGs into `assets/images/`; `src/build_deck.py`
assembles `dist/Rust-vs-C-Linux-Kernel.pptx`. See README for commands.

## Content provenance

- Act I framing: Medium opinion piece (captured in `source/article-source.md`).
  Treat dramatized claims as editorial; the MSRC / Android / ONCD data points
  are real and citable.
- Acts II–III: original work. Numbers pulled from the live repos:
  `~/project/rocketsmbd` and `~/projects/fastetcd`. Re-measure (LOC, binary
  size) if those projects change before re-presenting.

## Work plan

- [x] Pull the source article (authenticated Medium via decrypted cookies).
- [x] Build Act I (the debate) from the article + verifiable data.
- [x] Add Act II (memory management / GC task explosions / etcd scaling).
- [x] Add Act III (crates, allocator, fastetcd, rocketsmbd) with real numbers.
- [x] Unify typography on Red Hat fonts (slides + charts).
- [ ] Add a git remote and push (no remote configured yet).
