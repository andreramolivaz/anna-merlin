"""Walk a .docx body in order and emit paragraphs and images as they appear.

The captions in Anna's documents sit between the pictures they describe, so
reading the body in document order is what recovers the intended layout —
far more reliable than matching caption words to file names by hand.
"""
import sys, zipfile, os, shutil
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

def parse(path, outdir):
    z = zipfile.ZipFile(path)
    rels = {}
    rx = ET.fromstring(z.read("word/_rels/document.xml.rels"))
    for rel in rx:
        rels[rel.get("Id")] = rel.get("Target")

    doc = ET.fromstring(z.read("word/document.xml"))
    body = doc.find(f"{W}body")
    seq = []
    os.makedirs(outdir, exist_ok=True)
    n = 0
    for para in body.iter(f"{W}p"):
        text = "".join(t.text or "" for t in para.iter(f"{W}t")).strip()
        imgs = []
        for blip in para.iter(f"{A}blip"):
            rid = blip.get(f"{R}embed")
            if not rid:
                continue
            target = rels.get(rid)
            if not target:
                continue
            src = "word/" + target.replace("../", "")
            n += 1
            ext = os.path.splitext(src)[1]
            dst = os.path.join(outdir, f"{n:02d}{ext}")
            with z.open(src) as s, open(dst, "wb") as d:
                shutil.copyfileobj(s, d)
            imgs.append(os.path.basename(dst))
        if text:
            seq.append(("text", text))
        for i in imgs:
            seq.append(("img", i))
    return seq

if __name__ == "__main__":
    seq = parse(sys.argv[1], sys.argv[2])
    for kind, val in seq:
        print(f"{kind:4s} | {val[:150]}")
