"""Assert what tests/run.sh exported from tests/out/pass.html (assets/starter.html filled in).

Run through run.sh (uv run --with python-pptx --with pypdf). Exits non-zero on the first failure.
"""

import re
import sys
import zipfile
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pypdf import PdfReader

out = Path(sys.argv[1])
EMU_PER_IN = 914400
N = 10
CLAIM = "The deck's claim, in two lines."

# --- PDF: an A4 landscape handout page (842x595 pt) per slide, reveals open, text selectable
pdf = PdfReader(out / "pass.pdf")
sizes = [(round(float(p.mediabox.width)), round(float(p.mediabox.height))) for p in pdf.pages]
assert sizes == [(842, 595)] * N, f"pdf pages {sizes}"
first = " ".join(pdf.pages[0].extract_text().split())
assert CLAIM in first, f"pdf text not selectable: {first[:120]!r}"
assert "Three decisions, today." in pdf.pages[-1].extract_text(), "last page is not the close"
print(f"pdf: {N} pages at 842x595 pt, text selectable")

# --- PPTX
prs = Presentation(out / "pass.pptx")
slides = list(prs.slides)
assert len(slides) == N, f"{len(slides)} slides"
w, h = prs.slide_width / EMU_PER_IN, prs.slide_height / EMU_PER_IN
assert abs(w - 13.333) < 0.01 and h == 7.5, f"slide size {w}x{h} in"


def texts(slide):
    return [" ".join(s.text_frame.text.split()) for s in slide.shapes if s.has_text_frame and s.text_frame.text.strip()]


def run_pt(slide, startswith):
    for s in slide.shapes:
        if s.has_text_frame:
            for p in s.text_frame.paragraphs:
                for r in p.runs:
                    if r.text.startswith(startswith):
                        return r.font.size.pt
    raise AssertionError(f"no run starting {startswith!r}")


def notes(slide):
    return slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ""


# editable text on every slide, not one picture per slide
for i, s in enumerate(slides, 1):
    assert texts(s), f"slide {i}: no text frames"
    assert notes(s).startswith("Notes."), f"slide {i}: notes missing: {notes(s)[:40]!r}"
cover, evidence, picture = slides[0], slides[2], slides[8]
assert CLAIM in " ".join(texts(cover)), texts(cover)
# chrome (data-export="skip") never reaches the slide: no key hints
everything = " ".join(t for s in slides for t in texts(s))
assert "fullscreen" not in everything, "presenter chrome exported"
# the photo is a sibling file, exported as one picture inside the evidence band, not the slide
photos = [s for s in picture.shapes if s.shape_type == MSO_SHAPE_TYPE.PICTURE]
assert len(photos) == 1 and photos[0].width / EMU_PER_IN < 13, "slide 9 should hold one framed photo"
assert sum(s.shape_type == MSO_SHAPE_TYPE.PICTURE for sl in slides for s in sl.shapes) == 1, "rules exported as pictures"


def run_rgb(slide, text):
    for s in slide.shapes:
        if s.has_text_frame:
            for p in s.text_frame.paragraphs:
                for r in p.runs:
                    if r.text.strip() == text:
                        return str(r.font.color.rgb)
    raise AssertionError(f"no run {text!r}")


# the two-tone claim stays editable text: setup in ink, consequence in the accent
tones = (run_rgb(evidence, "People try it once,"), run_rgb(evidence, "and few come back."))
assert tones == ("000000", "2740EA"), tones

# px -> pt at a 13.333in slide: 1px = 0.5pt
pts = {136: run_pt(cover, "The deck"), 40: run_pt(cover, "What the audience"), 24: run_pt(cover, "Presenter")}
assert all(pt == px / 2 for px, pt in pts.items()), pts
print(f"pptx: {N} slides {w:.3f}x{h} in, {sum(len(texts(s)) for s in slides)} text frames, notes on all, "
      f"photo on 9, two-tone claim {tones}, px->pt {pts}")

# the deck's faces travel inside the file: each family's regular and bold in embeddedFontLst,
# each pointing at a non-empty ppt/fonts/*.fntdata, and the runs name those typefaces
sizes = {}
with zipfile.ZipFile(out / "pass.pptx") as z:
    xml = z.read("ppt/presentation.xml").decode()
    rels = dict(re.findall(r'Id="(rId\d+)"[^>]*Target="(fonts/[^"]+)"', z.read("ppt/_rels/presentation.xml.rels").decode()))
    for family in ("Onest", "JetBrains Mono"):
        block = re.search(rf'<p:embeddedFont><p:font typeface="{family}"/>(.*?)</p:embeddedFont>', xml)
        assert block, f"{family} is not in embeddedFontLst"
        slots = dict(re.findall(r'<p:(\w+) r:id="(rId\d+)"', block.group(1)))
        assert set(slots) == {"regular", "bold"}, (family, slots)
        sizes[family] = {k: z.getinfo("ppt/" + rels[v]).file_size for k, v in slots.items()}
        assert all(sizes[family].values()), sizes
faces = {r.font.name for s in slides for sh in s.shapes if sh.has_text_frame
         for p in sh.text_frame.paragraphs for r in p.runs if r.text.strip()}
assert {"Onest", "JetBrains Mono"} <= faces, faces
print(f"pptx fonts embedded {sizes} bytes; run typefaces {sorted(f for f in faces if f)}")
