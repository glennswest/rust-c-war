# rust-c-war

A team-sharing presentation: **Rust vs C in the Linux Kernel — from the kernel
civil war to Rust systems running in production.**

The deck is generated programmatically (python-pptx + matplotlib) in the house
Red Hat style, so it can be rebuilt and tweaked deterministically.

## Output

- `dist/Rust-vs-C-Linux-Kernel.pptx` — the deck (28 slides)
- `dist/Rust-vs-C-Linux-Kernel.pdf` — rendered PDF

## Structure

Three acts:

1. **The Debate** — the Rust-vs-C kernel argument, memory safety, and where
   Linus landed. Framed from a Medium opinion piece; data points (MSRC, Android,
   White House ONCD) are independently citable. Source text in `source/`.
2. **Memory Management Is the Real Battleground** — C (manual) vs Go (GC) vs
   Rust (ownership); the GC "task explosion" cascade on Kubernetes/OpenShift;
   etcd as the #2 control-plane memory consumer.
3. **Rust Systems, Measured** — crates & the allocator model, then two
   from-scratch reimplementations with real numbers:
   - **fastetcd** — Rust etcd v3 (openraft; redb + io_uring); ~12.6k LOC, 9.7 MB, no GC.
   - **rocketsmbd** — Rust SMB2/SMB3 server on io_uring; 7,294 LOC, 0.55 MB static
     binary; 4.3× faster reads than Samba. Shipping on
     [Fedora COPR](https://copr.fedorainfracloud.org/coprs/glennswest/rocketsmbd/),
     [GitHub](https://github.com/glennswest/rocketsmbd/), Fedora review
     [RHBZ 2488339](https://bugzilla.redhat.com/show_bug.cgi?id=2488339).

## Build

```sh
# 1. generate the visuals (needs Red Hat fonts installed; matplotlib, Pillow)
python3 src/make_images.py        # Act I conceptual + data charts
python3 src/make_mem_images.py    # Act II memory-management charts
python3 src/make_tech_images.py   # Act III comparison charts
python3 src/make_hero_images.py   # case-study hero diagrams

# 2. assemble the deck
python3 src/build_deck.py         # -> dist/Rust-vs-C-Linux-Kernel.pptx

# 3. (optional) render a PDF
soffice --headless --convert-to pdf --outdir dist dist/Rust-vs-C-Linux-Kernel.pptx
```

Fonts: `brew install --cask font-red-hat-display font-red-hat-text`.

## Style

Derived from the existing house decks: 10×7.5 (4:3); red `#EE0000` title band;
content slides use a gray `#F3F3F3` header band + red accent line; two-column
(bullets left / image right) and full-bleed image slides; Red Hat Display
headings, Red Hat Text body.

## Layout

```
src/      generator scripts (images + deck)
assets/   generated chart/diagram PNGs
source/   the Act I article text (reference)
dist/     the built .pptx / .pdf
```
