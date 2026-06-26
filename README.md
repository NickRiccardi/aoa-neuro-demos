# 🧠 Interactive brain demos — stroke & aphasia neuroimaging in your browser

A small set of interactive brain viewers built for an **Academy of Aphasia** workshop on free,
open-source neuroimaging tools. Real chronic-stroke data, rendered with [NiiVue](https://niivue.com)
right in your browser — nothing to install, and your data never leaves your machine.

### ▶ Try them live → **https://nickriccardi.github.io/aoa-neuro-demos/**

No download, no setup. Just click and explore.

---

## The demos

- **Before → after preprocessing** — a raw clinical scan beside the same brain after SYNcro:
  synthesized into a clean image, skull-stripped, and warped onto a standard template, with the
  lesion carried along.
- **Lesion + atlas explorer** — one patient's stroke on a standard brain. Click anywhere and it
  tells you the white-matter tract and the arterial territory at that spot.
- **Lesion–symptom mapping** — where damage predicts worse aphasia, shown before and after
  accounting for lesion size.

## The data

Everything here is real data from the **Aphasia Recovery Cohort (ARC)**, openly shared on
[OpenNeuro (ds004884)](https://openneuro.org/datasets/ds004884) under a CC0 public-domain license —
one example subject plus group maps from the cohort. If you're building a pipeline and don't have
data of your own yet, ARC makes a great free starter set.

The files are grouped by pipeline step:

| Folder | What's inside |
|---|---|
| `1_preprocess_syncro_INPUT/` | the raw scan and traced lesion you'd feed into preprocessing |
| `2_preprocess_syncro_OUTPUT/` | the same brain after SYNcro, normalized to a standard template |
| `3_visualize_niivue/` | the overlays the lesion + atlas demo loads |
| `4_analyze_vlsm/` | the lesion–symptom maps, plus a short, readable analysis script |

## Make your own

Each demo is a single self-contained HTML file — about 40 lines. The whole "how do I build one of
these" lives in one block at the top of each file: a list of brain images and the colors to draw
them in. Change a color, add an overlay, swap in your own scan — that's the edit.

To run locally, serve the folder over http (browsers won't load data files from a double-clicked
page for security, so you need a tiny local server):

```bash
python3 -m http.server 8000
# then open http://localhost:8000/   (Chrome, Edge, or Firefox — not Safari)
```

To put your own version online, push this folder to a GitHub repo and turn on **Pages** — you'll get
a link anyone can open, no install required. That's exactly how the live demos above are hosted.

## Credits

- **NiiVue** for the in-browser rendering — [niivue.com](https://niivue.com)
- **ARC** data — *Scientific Data* (2024), [OpenNeuro ds004884](https://openneuro.org/datasets/ds004884), CC0
- Built for an Academy of Aphasia methods workshop by Nicholas Riccardi and Chris Rorden.
