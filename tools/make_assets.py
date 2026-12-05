"""Build the page's images from the paper's figure files and data.

  assets/thumbs/*.webp      slide thumbnails for the two example queries (white-balanced)
  assets/pipeline.webp      the pipeline panel of the paper's Figure 1
  assets/severity-matrices.webp  Virchow2 class-similarity matrices (the compact version made for the poster)
  assets/social-preview.jpg link preview, 1200 x 630

Run:  python tools/make_assets.py --poster ~/Downloads/ml4h_poster --figs ~/Downloads/ml4h_cam_ready_figures
Needs numpy, pillow, and macOS (PDFs are rasterised with tools/pdf2png.swift).
It also prints the HTML for the example strips, to paste into index.html if the examples change.
"""
import argparse, json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
ASSETS = SITE / "assets"

FULL = {"N": "normal", "PB": "pathological benign", "UDH": "usual ductal hyperplasia",
        "FEA": "flat epithelial atypia", "ADH": "atypical ductal hyperplasia",
        "DCIS": "ductal carcinoma in situ", "IC": "invasive carcinoma"}


def pdf_to_image(pdf, width):
    with tempfile.TemporaryDirectory() as d:
        im0 = None
        subprocess.run(["swift", str(HERE / "pdf2png.swift"), str(pdf), f"{d}/p", "6000"],
                       check=True, capture_output=True)
        im0 = Image.open(f"{d}/p_p1.png").convert("RGB")
        im0.load()
    h = round(im0.height * width / im0.width)
    return im0.resize((width, h), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--poster", type=Path, default=Path.home() / "Downloads/ml4h_poster")
    ap.add_argument("--figs", type=Path, default=Path.home() / "Downloads/ml4h_cam_ready_figures")
    args = ap.parse_args()
    mk = args.poster / "make_figs"
    sys.path.insert(0, str(mk))
    import fig_overview as fo                      # white_balance, same as the paper figure

    # ---- thumbnails and the example strips
    data = json.loads((mk / "data/neighbours_virchow2_samedx3.json").read_text())
    rows = [q for q in data["queries"] if q["row_label"] in ("atypical", "malignant")]
    (ASSETS / "thumbs").mkdir(parents=True, exist_ok=True)

    def thumb(sid):
        a = np.asarray(Image.open(mk / "data/thumbs" / f"{sid}.png").convert("RGB"))
        a = (fo.white_balance(a) * 255).round().astype(np.uint8)
        Image.fromarray(a).resize((320, 320), Image.LANCZOS).save(
            ASSETS / "thumbs" / f"{sid}.webp", quality=84, method=6)
        return f"assets/thumbs/{sid}.webp"

    for q in rows:
        print(f"\n<!-- {q['row_label']}: query {q['slide_id']} ({q['grade']}), patient with {q['n_slides_patient']} slides -->")
        print(f'query: <img src="{thumb(q["slide_id"])}" width="320" height="320" alt="Thumbnail of the query slide, {FULL[q["grade"]]}.">')
        for proto, name in (("loo", "slide left out"), ("excl_patient", "patient left out")):
            print(f"  <!-- {name} -->")
            for r in q[proto]:
                cls = "same" if r["same_diagnosis"] else "diff"
                own = '<span class="own">same patient</span>' if r["same_patient"] else ""
                alt = f'Rank {r["rank"]}: {FULL[r["grade"]]}' + (", from the query's own patient." if r["same_patient"] else ".")
                print(f'      <li class="{cls}"><img src="{thumb(r["slide_id"])}" width="320" height="320" loading="lazy" alt="{alt}">'
                      f'<span class="lbl"><b>{r["grade"]}</b>{own}</span></li>')

    # ---- figures
    pipe = pdf_to_image(args.poster / "older_v1/figs/pipeline.pdf", 2000)
    pipe.save(ASSETS / "pipeline.webp", quality=88, method=6)
    print("\npipeline.webp", pipe.size)
    # the compact version made for the poster: three panels, rho and p above each
    sev = pdf_to_image(args.poster / "figs/severity.pdf", 2000)
    sev.save(ASSETS / "severity-matrices.webp", quality=90, method=6)
    print("severity-matrices.webp", sev.size)

    # ---- social preview: title over the overview figure
    ov = pdf_to_image(args.poster / "figs/overview.pdf", 1120)
    card = Image.new("RGB", (1200, 630), "white")
    d = ImageDraw.Draw(card)
    try:
        f1 = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 46)
        f2 = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 25)
    except OSError:
        f1 = f2 = ImageFont.load_default()
    d.text((40, 30), "The Anatomy of a Match", font=f1, fill=(11, 60, 111))
    d.text((40, 90), "What Foundation Model Whole Slide Retrieval Actually Compares", font=f2, fill=(22, 22, 22))
    card.paste(ov, (40, 140))
    card.save(ASSETS / "social-preview.jpg", quality=88)
    print("social-preview.jpg", card.size, "overview height", ov.height)


if __name__ == "__main__":
    main()
