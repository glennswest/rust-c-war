# Changelog

## [Unreleased]

### 2026-06-28
- **feat:** Expanded to 30 slides across three acts; added Act II/III dividers.
- **feat:** Act II — GOMAXPROC many-core GC visual (one GC fans out across every
  core; cold cache; container cgroup caveat) and a real-time statement slide
  (telco call drops; "life support / clean the floor").
- **feat:** Title-slide illustration — K&R "The C Programming Language" beside
  "The Rust Programming Language" (Ferris). Removed Act labels from the title.
- **feat:** Clickable "Sources & Links" closing slide; credits the Medium article.
- **feat:** Unified typography on the Red Hat fonts (slides + chart images).
- **fix:** setup_world image (slide 3) label arc no longer overlaps the title.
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
