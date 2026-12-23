import ctypes
import ctypes.util
import json
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GALLEY = Path(sys.argv[1]).resolve()
FACE = os.environ.get("GALLEY_FONT") or subprocess.run(
    ["fc-match", "-f", "%{file}", "Liberation Serif:style=Regular"], capture_output=True, text=True).stdout


def run(*args):
    done = subprocess.run([str(a) for a in args], capture_output=True)
    if done.returncode:
        raise AssertionError((args, done.returncode, done.stdout[-500:], done.stderr[-500:]))
    return done.stdout


def galley(*args):
    return run(GALLEY, *args)


def raster(pdf, folder):
    folder.mkdir()
    run("pdftoppm", "-r", "72", "-gray", pdf, folder / "p")
    pages = []
    for path in sorted(folder.iterdir()):
        _, size, _, data = path.read_bytes().split(b"\n", 3)
        pages.append((*map(int, size.split()), data))
    return pages


def words_match(pages, pdf):
    tree = ET.fromstring(run("pdftotext", "-bbox", pdf, "-"))
    count = 0
    for page, printed in zip(pages, tree.iterfind(".//{*}page"), strict=True):
        pool = [(w.text, float(w.attrib["xMin"]), float(w.attrib["xMax"]), float(w.attrib["yMin"]), float(w.attrib["yMax"]))
                for w in printed.iterfind(".//{*}word")]
        for line in page["runs"]:
            baseline = line["baseline"] / 1000
            for word in line["words"]:
                left, right = word["x"] / 1000, (word["x"] + word["width"]) / 1000
                hit = next((w for w in pool if w[0] == word["text"] and abs(w[1] - left) < .01
                            and abs(w[2] - right) < .01 and w[3] < baseline < w[4]), None)
                assert hit, (pdf.name, page["page"], word)
                pool.remove(hit)
                count += 1
    return count


def targets_match(pages, pdf):
    document = json.loads(run("qpdf", "--json", pdf))
    objects = document["qpdf"][1]
    ids = [page["object"] for page in document["pages"]]
    for page, address in zip(pages, ids, strict=True):
        annotations = objects["obj:" + address]["value"].get("/Annots", [])
        for area, entry in zip(page["links"] + page["fields"], annotations, strict=True):
            entry = objects["obj:" + entry]["value"] if isinstance(entry, str) else entry
            x, y, width, height = area["rect"]
            top = page["height"] - y
            assert [edge * 1000 for edge in entry["/Rect"]] == [x, top - height, x + width, top]
            if "name" in area:
                assert entry["/T"] == "u:" + area["name"]
            else:
                assert ids.index(entry["/Dest"][0]) + 1 == area["target"]


def sheets_match(pages, sheets):
    count = len(sheets) * 2
    assert len(sheets) == 2 * ((len(pages) + 3) // 4)
    width, height, _ = pages[0]
    for i, (stock, tall, ink) in enumerate(sheets):
        inset = (tall - height) // 2
        for left, number in enumerate((count - i, i + 1) if i % 2 == 0 else (i + 1, count - i)):
            start = inset + left * width
            panel = b"".join(ink[row * stock + start:row * stock + start + width] for row in range(inset, inset + height))
            page = pages[number - 1][2] if number <= len(pages) else b"\xff" * len(panel)
            assert sum(abs(a - b) > 64 for a, b in zip(panel, page, strict=True)) < 40, (i, number)


def advances(path, text):
    library = ctypes.CDLL(ctypes.util.find_library("freetype"))
    handle, face, advance = ctypes.c_void_p(), ctypes.c_void_p(), ctypes.c_long()
    assert library.FT_Init_FreeType(ctypes.byref(handle)) == 0
    assert library.FT_New_Face(handle, os.fsencode(path), 0, ctypes.byref(face)) == 0
    found = {}
    for char in text:
        glyph = library.FT_Get_Char_Index(face, ctypes.c_ulong(ord(char)))
        assert glyph and library.FT_Load_Glyph(face, glyph, 1) == 0
        assert library.FT_Get_Advance(face, glyph, 1, ctypes.byref(advance)) == 0
        found[char] = advance.value
    return found


def main(folder):
    words = 0
    for source in sorted((ROOT / "examples").glob("*.gal")):
        for name, face in (("base", []), ("face", ["--font", FACE])):
            if name == "base" and not source.read_text().isascii():
                continue
            work = folder / f"{source.stem}-{name}"
            work.mkdir()
            galley("build", source, work / "read.pdf", *face)
            galley("build", source, work / "proof.pdf", "--proof", *face)
            galley("build", source, work / "paper.pdf", "--pages", "all", *face)
            galley("impose", source, work / "sheets.pdf", "--signature", "64", *face)
            for pdf in work.glob("*.pdf"):
                run("qpdf", "--check", pdf)
            pages = [json.loads(line) for line in galley("show", "map", source, *face).splitlines()]
            words += words_match(pages, work / "read.pdf")
            targets_match(pages, work / "read.pdf")
            targets_match(pages, work / "proof.pdf")
            sheets_match(raster(work / "paper.pdf", work / "paper"), raster(work / "sheets.pdf", work / "sheets"))
    print(f"Poppler finds {words} words where the page map puts them, qpdf accepts every edition, sheets match the pages")
    sample = ROOT / "examples" / "repertoire.txt"
    galley("subset", FACE, sample, folder / "small.ttf")
    text = sorted(set(sample.read_text()) - {"\n"})
    assert advances(folder / "small.ttf", text) == advances(FACE, text)
    print(f"FreeType loads the subset with unchanged advances for {len(text)} characters")


with tempfile.TemporaryDirectory() as scratch:
    main(Path(scratch))
