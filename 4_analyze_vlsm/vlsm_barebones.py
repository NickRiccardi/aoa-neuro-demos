#!/usr/bin/env python3
"""
Barebones voxel-based lesion-symptom mapping (VLSM) — teaching script.

At every brain voxel, split patients into "lesioned here" vs "spared here" and
compare their behavioral score (WAB aphasia quotient). Voxels where the lesioned
group is much more impaired light up: lesion location -> deficit.

This is the simplest defensible VLSM (Bates et al. 2003). For production use see
Chris Rorden's NiiStat (MATLAB) or NPM (bundled with MRIcron), which add
Brunner-Munzel tests and permutation-based family-wise correction.

Run (from this folder):  python3 vlsm_barebones.py
Needs:  numpy, nibabel, scipy   (pip install numpy nibabel scipy)
Inputs shipped alongside this script:  lesions/  +  participants.tsv
"""
import csv, glob, os, re
import numpy as np
import nibabel as nib
from scipy import stats

# ---------------- CONFIG (edit these) ----------------
HERE        = os.path.dirname(os.path.abspath(__file__))
LESION_DIR  = os.path.join(HERE, "lesions")        # binary MNI lesion masks, one per patient
BEHAV_TSV   = os.path.join(HERE, "participants.tsv")
ID_COL, SCORE_COL = "participant_id", "wab_aq"     # lower score = worse aphasia
MIN_OVERLAP = 0.10        # only test voxels lesioned in >= 10% of patients
FDR_Q       = 0.05        # Benjamini-Hochberg false-discovery rate
# -----------------------------------------------------

def load_behavior():
    beh = {}
    with open(BEHAV_TSV) as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            try: beh[row[ID_COL]] = float(row[SCORE_COL])
            except (ValueError, KeyError): pass   # skip blanks / non-numeric
    return beh

def load_lesions(beh):
    """Return (lesion matrix [n_subj x n_vox], score vector, reference image)."""
    files = sorted(glob.glob(os.path.join(LESION_DIR, "*.nii.gz")))
    ref, vols, scores, L = None, [], [], []
    for f in files:
        pid = re.search(r"(sub-M\d+)", os.path.basename(f)).group(1)
        if pid not in beh:                       # no behavioral score -> drop
            continue
        img = nib.load(f)
        if ref is None:
            ref = img
            print("orientation:", nib.aff2axcodes(img.affine))   # expect RAS-ish
        assert img.shape == ref.shape and np.allclose(img.affine, ref.affine, atol=1e-3), \
            f"{pid}: lesion not on the reference grid — normalize first"
        d = (np.asanyarray(img.dataobj) > 0).ravel().astype(np.uint8)
        L.append(d); scores.append(beh[pid]); vols.append(int(d.sum()))
    L = np.array(L)                              # n_subj x n_vox (uint8)
    print(f"N patients (lesion + score): {L.shape[0]}")
    return L, np.array(scores), np.array(vols, float), ref

def voxelwise_t(L, score, tested):
    """Welch t-test (lesioned vs spared) at every tested voxel. Vectorized."""
    N = L.shape[0]
    Lt = L[:, tested].astype(np.float64)         # n_subj x n_tested
    n1 = Lt.sum(0);  n0 = N - n1                  # lesioned / spared counts
    s1 = Lt.T @ score;        m1 = s1 / n1
    sq1 = Lt.T @ (score**2);  v1 = (sq1 - n1 * m1**2) / (n1 - 1)
    s0 = score.sum() - s1;        m0 = s0 / n0
    sq0 = (score**2).sum() - sq1; v0 = (sq0 - n0 * m0**2) / (n0 - 1)
    se = np.sqrt(v1 / n1 + v0 / n0)
    t = (m1 - m0) / se                            # negative = lesion -> lower score
    df = se**4 / ((v1/n1)**2/(n1-1) + (v0/n0)**2/(n0-1))
    p = 2 * stats.t.sf(np.abs(t), df)
    return t, p

def fdr_bh(p, q):
    order = np.argsort(p); ranked = p[order]
    m = len(p); thresh = q * (np.arange(1, m+1) / m)
    passed = ranked <= thresh
    cut = np.max(np.where(passed)[0]) if passed.any() else -1
    sig = np.zeros(m, bool)
    if cut >= 0: sig[order[:cut+1]] = True
    return sig

def run(control_volume):
    beh = load_behavior()
    L, score, vol, ref = load_lesions(beh)
    rho, pv = stats.spearmanr(vol, score)
    print(f"lesion-volume vs {SCORE_COL}: Spearman rho={rho:.3f} (p={pv:.1e}) "
          f"-> {'CONTROLLING for it' if control_volume else 'NOT controlled (confound!)'}")
    if control_volume:                            # regress score on lesion volume, keep residuals
        X = np.column_stack([np.ones_like(vol), vol])
        score = score - X @ np.linalg.lstsq(X, score, rcond=None)[0]

    coverage = L.sum(0)                            # patients lesioned per voxel
    tested = coverage >= int(round(MIN_OVERLAP * L.shape[0]))
    print(f"voxels tested (>= {int(MIN_OVERLAP*100)}% overlap): {tested.sum():,}")

    t, p = voxelwise_t(L, score, tested)
    sig = fdr_bh(p, FDR_Q)
    print(f"voxels surviving FDR q<{FDR_Q}: {int(sig.sum()):,}")

    # write full t-map and FDR-thresholded t-map
    full = np.zeros(np.prod(ref.shape)); full[tested] = t
    thr  = np.zeros(np.prod(ref.shape)); idx = np.where(tested)[0][sig]; thr[idx] = t[sig]
    tag  = "volctrl" if control_volume else "uncontrolled"
    for arr, name in [(full, f"vlsm_{SCORE_COL}_t_{tag}.nii.gz"),
                      (thr,  f"vlsm_{SCORE_COL}_t_{tag}_fdr.nii.gz")]:
        out = nib.Nifti1Image(arr.reshape(ref.shape).astype(np.float32), ref.affine)
        out.set_data_dtype(np.float32)
        nib.save(out, os.path.join(HERE, name))
        print("  wrote", name)

if __name__ == "__main__":
    for cv in (False, True):
        print(f"\n=== VLSM ({'volume-controlled' if cv else 'uncontrolled'}) ===")
        run(cv)
