import json
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path


def run(*args, expected=0):
    p = subprocess.run(args, capture_output=True)
    if p.returncode != expected:
        raise AssertionError((args, p.returncode, p.stdout, p.stderr))
    return p.stdout


def build(src, dest, expected=0):
    return run("transfusion", "run", "--", "build", src, dest, expected=expected)


def inspect(pdf):
    run("qpdf", "--check", pdf)
    info = run("pdfinfo", pdf)
    pages = int(re.search(rb"Pages:\s+(\d+)", info)[1])
    tree = ET.fromstring(run("pdftotext", "-bbox", pdf, "-"))
    elements = list(tree.iterfind(".//{*}page"))
    assert len(elements) == pages
    for page in elements:
        for word in page.iterfind(".//{*}word"):
            assert 0 < float(word.attrib["xMin"]) < float(word.attrib["xMax"]) < float(page.attrib["width"])
            assert 0 < float(word.attrib["yMin"]) < float(word.attrib["yMax"]) < float(page.attrib["height"])
    return pages


def bookproof(folder, font=None):
    source = Path("examples/keeper.gal")
    pdf = folder / "keeper.pdf"
    args = ["transfusion", "run", "--"]
    if font:
        run(*args, "embed", font, source, pdf)
    else:
        build(source, pdf)
    pages = inspect(pdf)
    plan = run(*args, "plan", source, *([font] if font else [])).decode()
    assert plan.startswith(f"pages={pages} leaves={(pages + 1) // 2} trim=420x595pt")
    assert font or pages == 8
    data = json.loads(run("qpdf", "--json", pdf))
    chapters = data["outlines"]
    assert len(chapters) == 2 and all(len(c["kids"]) == 2 for c in chapters)
    assert all(c["destpageposfrom1"] % 2 for c in chapters)
    page = data["pages"][2]["object"]
    links = data["qpdf"][1]["obj:" + page]["value"]["/Annots"]
    entries = [item for chapter in chapters for item in [chapter, *chapter["kids"]]]
    assert [link["/Dest"] for link in links] == [entry["dest"] for entry in entries]
    assert all(link["/Rect"][::2] == [56, 380] for link in links)
    leaves = run("pdftotext", "-layout", pdf, "-").decode().split("\f")
    assert leaves[0].strip() == "The Last Crossing" and not leaves[1].strip() and not leaves[3].strip()
    words = []
    for i, leaf in enumerate(leaves[4:pages], 5):
        row = leaf.strip().splitlines()
        if not row:
            assert f"{i} verso blank" in plan
            continue
        assert row.pop().strip() == str(i)
        if i not in [c["destpageposfrom1"] for c in chapters]:
            assert row.pop(0).strip() in {"The Last Crossing", *[c["title"] for c in chapters]}
        words.extend(" ".join(row).split())
    expected = []
    for line in source.read_text().splitlines():
        if line.startswith("@") and not line.startswith("@chapter "):
            continue
        expected.extend(line.removeprefix("@chapter ").removeprefix("## ").removeprefix("> ").split())
    assert words == expected
    run("pdftoppm", "-scale-to", "300", pdf, folder / "leaf")
    for i in (2, 4):
        pixels = (folder / f"leaf-{i:0{len(str(pages))}d}.ppm").read_bytes()
        assert set(pixels.split(b"\n", 3)[-1]) == {255}
    print(f"Verified every word, chapter destinations and blank versos over {pages} pages")


def proof(folder):
    bookproof(folder)
    source = "examples/estuary.gal"
    pdf = folder / "river.pdf"
    build(source, pdf)
    assert inspect(pdf) == 2
    text = run("pdftotext", pdf, "-").decode()
    assert "The river at low water" in text and "second dry bag" in text
    raster = folder / "render"
    run("pdftoppm", "-scale-to", "400", pdf, raster)
    for page in (1, 2):
        data = (folder / f"render-{page}.ppm").read_bytes()
        assert data.startswith(b"P6") and data.count(255) < len(data) * .99
    saved = pdf.read_bytes()
    build(source, pdf, expected=3)
    assert pdf.read_bytes() == saved
    path = folder / "flow.gal"
    path.write_text("\n\n".join(f"Item{i:04d} (proof) \\ backslash" for i in range(120)))
    flow = folder / "flow.pdf"
    build(path, flow)
    assert inspect(flow) >= 4
    words = run("pdftotext", flow, "-")
    assert re.findall(rb"Item\d+", words) == [f"Item{i:04d}".encode() for i in range(120)]
    path.write_text("W" * 300)
    failed = folder / "failed.pdf"
    build(path, failed, expected=2)
    assert not failed.exists()
    census = folder / "census.pdf"
    build("examples/census.gal", census)
    assert inspect(census) == 3
    data = json.loads(run("qpdf", "--json", census))
    pages = data["pages"]
    links = data["qpdf"][1]["obj:" + pages[0]["object"]]["value"]["/Annots"]
    targets = [section["dest"] for page in pages for section in page["outlines"]]
    assert len(links) == len(targets) == 5
    assert [link["/Dest"] for link in links] == targets
    assert all(link["/Subtype"] == "/Link" for link in links)
    assert not any(page["images"] for page in pages)
    path.write_text("| Place | Count |\n" + "".join(f"| Bank | {i} |\n" for i in range(50)))
    table = folder / "table.pdf"
    build(path, table)
    assert inspect(table) == 3
    text = run("pdftotext", table, "-")
    assert text.count(b"Place") == 3 and text.count(b"Bank") == 50
    print("Validated five destinations and a fifty-row table")
    print("Validated PDF syntax, raster output, text bounds, pagination, escaping and rejected input")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        proof(Path(tmp))
