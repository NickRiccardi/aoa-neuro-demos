# Workshop example data — the *only* files you need live

Curated, drag-and-drop-ready copies of the files used in each demo segment.
Originals are untouched in `../data/` (nothing here is the source of truth — these are copies).
Order matches the deck's pipeline (Convert → Preprocess → Visualize → Analyze).

| Folder | Deck step / slides | What it's for |
|---|---|---|
| `1_preprocess_syncro_INPUT/`  | Step 2 · Preprocess (14–18) | Drop these into NeuroDesk's `data` dir; run SYNcro on them |
| `2_preprocess_syncro_OUTPUT/` | Step 2 · Preprocess (19)    | The "after" — healed + MNI-normalized result to show |
| `3_visualize_niivue/`         | Step 4 · Visualize (23–28) | Drag into niivue.com/demos, in this number order |
| `4_analyze_vlsm/`             | Step 5 · Analyze (33–34)   | Pre-computed before/after maps + the script |

---

## Getting data into NeuroDesk Play
The VNC desktop's drag-drop is **disabled** (Guacamole limitation). Two ways that work:
- **Upload:** in the JupyterLab **file browser** (left panel), open a folder → click the **Upload (↑)** button, or drag files **into that panel** (not the VNC window). Files then exist in the terminal, notebooks, and the VNC desktop alike.
- **Fetch inside NeuroDesk (most reproducible — attendees copy the same lines):** open a **Terminal** and pull the demo subject straight from OpenNeuro, then run SYNcro:
  ```bash
  curl -L -o anat.nii.gz   "https://s3.amazonaws.com/openneuro.org/ds004884/sub-M2304/ses-262/anat/sub-M2304_ses-262_acq-spc3p2_run-5_T2w.nii.gz"
  curl -L -o lesion.nii.gz "https://s3.amazonaws.com/openneuro.org/ds004884/derivatives/lesion_masks/sub-M2304/ses-262/anat/sub-M2304_ses-262_acq-spc3p2_run-5_T2w_desc-lesion_mask.nii.gz"
  SYNcro.py anat.nii.gz lesion.nii.gz
  ```

---

## ▸ Interactive share-links  (the clean way to show NiiVue — open these)
Three self-contained pages, each making ONE point. This is NiiVue's real strength: an
interactive brain you hand someone as a link — no install, nothing uploaded.

| Page | Shows | Deck step |
|---|---|---|
| `before_after.html` | raw native scan → SYNcro-healed MNI, side by side, lesion carried along | Step 2 Preprocess |
| `lesion_atlas.html` | the lesion on a standard brain; **click → JHU tract + arterial territory at the crosshair** | Step 4 Visualize |
| `vlsm.html` | lesion–deficit map, raw vs volume-controlled (toggle); the confound, shown | Step 5 Analyze |

**Open them:**
```bash
python3 -m http.server 8000 --directory /Users/nick/Desktop/AoA/examples
# then open http://localhost:8000/lesion_atlas.html   (Chrome/Edge/Firefox, not Safari)
```

**Edit them** — each page has one `THE ONLY PART YOU EDIT` block at the top: a list of layers
(file + colour) plus thresholds. Recolour = change one word (`"red"` → `"hot"`); add an overlay
= add a line. That block *is* the whole "how do I make one of these" answer to show the room.

**Actually send a link** — the pages need their data served, so to hand out a URL, push `examples/`
to a GitHub repo and enable **Pages** (Settings → Pages → deploy from branch). Links then read
`https://<you>.github.io/<repo>/lesion_atlas.html` — opens anywhere, no install. Until then,
recipients run the `http.server` line above.

> Region names on click come from the `*_labels.txt` files. Click-test once in a browser — if a
> click shows `#<number>` instead of a name, the atlas value index in `atVal()` needs a nudge.

---

## 1 · SYNcro input  (native, unpreprocessed)
Feed to SYNcro: `SYNcro.py <anat> [lesion]` — anat is a **T1 *or* T2**, native space, skull on.

- `sub-M2304_T2w_native.nii.gz` — **primary input** (this is the ARC demo subject; SYNcro EDU uses the T2w).
- `sub-M2304_T1w_native.nii.gz` — alternative anat input (either modality works; SynthSR synthesizes a clean T1 from whichever you give it).
- `sub-M2304_lesion_native.nii.gz` — **native lesion tracing** (binary, 56 cc), drawn on the T2w; verified to share its exact grid. From OpenNeuro ds004884 `derivatives/lesion_masks/` (CC0).

**The run (lesion-aware):**
```
SYNcro.py sub-M2304_T2w_native.nii.gz sub-M2304_lesion_native.nii.gz
```
The lesion arg keeps the stroke from being "healed over" and carries it into MNI. Drop all three files
into NeuroDesk's `data` dir. (Volume note: 56 cc here is the *native* lesion; the 77.8 cc on the NiiVue
slides is the same lesion after warping to the larger MNI template — both correct for their space.)

## 2 · SYNcro output  (the "after" — lesion-aware run)
From `SYNcro.py <T2w> <lesion>`. All three share one MNI grid (182×218×182) and an
identical affine, so the lesion overlays on its own healed brain.
- `sub-M2304_T1_healed_MNI.nii.gz` — skull-stripped T1 in MNI, **synthesized from the T2w** above.
- `sub-M2304_T2_MNI.nii.gz` — the T2w warped to MNI.
- `sub-M2304_lesion_MNI.nii.gz` — **the lesion carried into MNI** (binary, 73.6 cc; centroid −43,−28,30,
  left perisylvian). This is the SYNcro payoff for an aphasia lab: native tracing in → MNI lesion out,
  ready to stack into a VLSM/incidence map. (56 cc native → 73.6 cc is warp inflation to the larger template.)
  NB: this is SYNcro's MNI box (182×218×182) — a *different* grid from the NiiVue stack in folder 3
  (ARC/SPM, 157×189×156), so don't mix the two sets.

## 3 · NiiVue overlays  (load in this order)
Easiest: just open `lesion_atlas.html` (above) — it loads this stack for you. To drag them in by
hand instead, all share one MNI grid (157×189×156), so they register on top of each other.
1. `1_background_T1_MNI.nii.gz` — load first (the standard brain).
2. `2_lesion_sub-M2304.nii.gz` — drag on top; set opacity, pick a colormap (red).
3. `3_lesion_incidence_228.nii.gz` — group overlap map (228 patients); threshold + "hot" colormap + colorbar.
4. `4_atlas_JHU.nii.gz` (+ `4_atlas_JHU_labels.txt`) — anatomical atlas; click → region name at crosshair.
5. `5_atlas_arterial.nii.gz` (+ `5_atlas_arterial_labels.txt`) — arterial-territory atlas (MCA/ACA/PCA…).

## 4 · VLSM  (pre-computed — for showing, not live)
- `vlsm_uncontrolled.nii.gz` — BEFORE (damage anywhere looks bad; volume-driven). Signed t (all negative).
- `vlsm_volume_controlled.nii.gz` — AFTER controlling for lesion volume. Signed t.
- `vlsm_*_mag.nii.gz` — |t| magnitude versions; what `vlsm.html` displays so the colorbar is a single
  unambiguous "warmer = stronger" scale (the signed maps are all-negative, which forces two colorbars).
- `vlsm_barebones.py` — the ~100-line script (shareable). Full 226-lesion inputs + `participants.tsv`
  live in `../data/sample_pack/` (not copied here — too bulky).

---

### Also available, not copied here (kept in `../data/`)
- `data/raw_clinical/varied/` — raw T2w for the 4 "no two strokes alike" patients (slide 4); already
  baked into the deck as renders, so only needed if you want to show them live.
- `data/sample_pack/` — the full sample pack (group-mean T1, all 226 lesions, atlas label `.txt`s).
- `data/syncro_mni/` — the SYNcro MNI outputs (source of folder 2).
