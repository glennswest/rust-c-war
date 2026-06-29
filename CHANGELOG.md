# Changelog

## [Unreleased]

### 2026-06-28
- **fix:** setup_world image (slide 3) — lowered the label arc so the "Cars"/"Cloud" chips no longer overlap the "30 years. One language." title.

## [v0.1.0] — 2026-06-28

### Added
- **feat:** Programmatic deck generator (`src/build_deck.py`) producing the
  28-slide "Rust vs C in the Linux Kernel" presentation in the house Red Hat
  style (red title band; gray header + red accent line; two-column and
  full-bleed layouts; Red Hat Display/Text fonts; speaker notes).
- **feat:** Act I visuals (`src/make_images.py`) — memory-safety data chart,
  saga timeline, C/Rust concept cards, and quote cards (Filho, Torvalds).
- **feat:** Act II visuals (`src/make_mem_images.py`) — C/Go/Rust memory
  models, the illustrative GC heap-sawtooth + tail-latency chart, the GC
  "task explosion" cascade, and the etcd control-plane memory ranking.
- **feat:** Act III visuals (`src/make_tech_images.py`, `src/make_hero_images.py`)
  — rocketsmbd vs Samba size/throughput charts, the io_uring zero-copy path
  diagram, the fastetcd-vs-etcd scorecard, and case-study hero diagrams.
- **docs:** Captured the Act I source article in `source/article-source.md`.
- **chore:** Project scaffolding — README, CHANGELOG, CLAUDE.md, .gitignore.

### Notes
- Measurements are real: rocketsmbd 7,294 LOC / 0.55 MB static binary;
  fastetcd ~12,561 LOC / 9.7 MB. GC charts are explicitly labelled illustrative.
- Act I narrative framing is from an opinion piece; the cited data points
  (Microsoft MSRC, Google Android, White House ONCD) are independently verifiable.
