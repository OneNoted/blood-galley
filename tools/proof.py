import json
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from formproof import fieldproof
from fitproof import fitproof
from indexproof import indexproof
from paragraphproof import paragraphs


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


def raster(pdf, prefix):
    run("pdftoppm", "-r", "72", "-gray", pdf, prefix)
    result = []
    for path in sorted(prefix.parent.glob(prefix.name + "-*.pgm")):
        tag, size, maximum, data = path.read_bytes().split(b"\n", 3)
        w, h = map(int, size.split())
        assert tag == b"P5" and maximum == b"255" and w * h == len(data)
        result.append((w, h, data))
    return result


def region(image, x, y, width, height):
    w, h, data = image
    assert x + width <= w and y + height <= h
    return b"".join(data[row * w + x:row * w + x + width] for row in range(y, y + height))


def boxes(pdf):
    tree = ET.fromstring(run("pdftotext", "-bbox", pdf, "-"))
    return [list(page.iterfind(".//{*}word")) for page in tree.iterfind(".//{*}page")]


def words_in_panel(words, x):
    result = []
    for item in words:
        left = float(item.attrib["xMin"])
        if x <= left < x + 420:
            right = float(item.attrib["xMax"])
            result.append((item.text, round(left - x, 3), round(right - x, 3), item.attrib["yMin"], item.attrib["yMax"]))
    return sorted(result)


def pressproof(folder, source, book, font=None):
    cmd = ["transfusion", "run", "--"]
    options = [font] if font else []
    press = folder / "imposed.pdf"
    run(*cmd, "impose", source, "16", press, *options)
    original = raster(book, folder / "reader")
    n = len(original)
    assert n <= 16
    sheets = (n + 3) // 4
    assert inspect(press) == 2 * sheets
    sides = raster(press, folder / "press")
    assert len(sides) == sheets * 2
    words, imposed = boxes(book), boxes(press)
    for i, side in enumerate(sides):
        assert side[:2] == (840, 595)
        pair = [sheets * 4 - i, i + 1]
        if i % 2:
            pair.reverse()
        for x, logical in zip((0, 420), pair):
            expected = original[logical - 1][2] if logical <= n else b"\xff" * (420 * 595)
            logical_words = words[logical - 1] if logical <= n else []
            assert words_in_panel(imposed[i], x) == words_in_panel(logical_words, 0)
            actual = region(side, x, 0, 420, 595)
            if actual != expected:
                ink_error = sum(abs(a - b) for a, b in zip(actual, expected))
                assert logical_words and ink_error < 24 * 255
    cut = folder / "proof.pdf"
    run(*cmd, "extract", source, "5-6,last", cut, *options)
    assert inspect(cut) == 3
    assert raster(cut, folder / "proof") == [original[4], original[5], original[-1]]
    single = folder / "single.pdf"
    run(*cmd, "reprint", source, "16", "2", single, *options)
    assert inspect(single) == 2
    assert raster(single, folder / "single") == sides[2:4]
    print(f"Matched every imposed panel, extracted page and reprinted side at 72 dpi on {sheets} sheets")


def marked_sheets(folder):
    cmd = ["transfusion", "run", "--"]
    src = folder / "marks.gal"
    src.write_text("@paper a5\n@marks crop\n@creep 160\n" + "\n---\n".join(f"Item{i}" for i in range(1, 18)))
    pdf = folder / "marks.pdf"
    run(*cmd, "impose", src, "16", pdf)
    assert inspect(pdf) == 10
    tree = json.loads(run("qpdf", "--json", pdf))
    assert not tree["outlines"]
    order = [[12, 1], [2, 11], [10, 3], [4, 9], [8, 5], [6, 7], [13], [14], [15], [16, 17]]
    for i, page in enumerate(tree["pages"], 1):
        obj = tree["qpdf"][1]["obj:" + page["object"]]["value"]
        assert obj["/MediaBox"] == [0, 0, 876, 631] and obj["/TrimBox"] == [18, 18, 858, 613]
        flat = run("pdftotext", "-f", str(i), "-l", str(i), "-layout", pdf, "-")
        assert list(map(int, re.findall(rb"Item(\d+)", flat))) == order[i - 1]
    faces = raster(pdf, folder / "marked")
    for face in faces:
        assert min(region(face, 436, 2, 4, 13)) < 255
        assert min(region(face, 2, 16, 14, 4)) < 255
        assert min(region(face, 20, 20, 836, 12)) == 255
    bad = folder / "absent.pdf"
    run(*cmd, "reprint", src, "16", "6", bad, expected=2)
    assert not bad.exists()
    print("Validated two balanced signatures, trim and crop marks, side order and range rejection")


def citationproof(folder, font=None):
    cmd = ["transfusion", "run", "--"]
    source = "examples/pressroom.gal"
    pdf = folder / "pressroom.pdf"
    options = [font] if font else []
    if font:
        run(*cmd, "embed", font, source, pdf)
    else:
        build(source, pdf)
    assert inspect(pdf) == 8
    refs = run(*cmd, "refs", source, *options)
    assert refs.startswith(b"labels=5 citations=6 unused=0 passes=2")
    names = run("pdfinfo", "-dests", pdf).decode()
    expected = {"start": 5, "pairs": 6, "turn": 7, "compare": 7, "record": 8}
    for label, page in expected.items():
        assert re.search(fr'^\s*{page}\s+\[.*\]\s+"{label}"$', names, re.MULTILINE)
    tree = json.loads(run("qpdf", "--json", pdf))
    words = boxes(pdf)
    targets = {p["object"]: i for i, p in enumerate(tree["pages"], 1)}
    calls = []
    for i, page in enumerate(tree["pages"], 1):
        obj = tree["qpdf"][1]["obj:" + page["object"]]["value"]
        if i <= 4:
            continue
        for link in obj.get("/Annots", []):
            left, bottom, right, top = link["/Rect"]
            assert link["/BS"]["/S"] == "/U"
            target = targets[link["/Dest"][0]]
            calls.append((i, target))
            assert link["/Contents"].endswith(f", {target}")
            x, y = (left + right) / 2, 595 - (top + bottom) / 2
            hits = [w.text for w in words[i - 1]
                    if float(w.attrib["xMin"]) < x < float(w.attrib["xMax"])
                    and float(w.attrib["yMin"]) < y < float(w.attrib["yMax"])]
            assert len(hits) == 1 and hits[0].strip(".") == str(target)
    assert calls == [(5, 6), (5, 7), (6, 7), (7, 8), (7, 6), (7, 5)]
    print("Validated five named destinations and six clickable page numbers against extracted text")


def notesproof(folder, font=None):
    cmd = ["transfusion", "run", "--"]
    original = Path("examples/lantern.gal")
    for foot in (True, False):
        name = "foot" if foot else "end"
        pdf = folder / f"{name}.pdf"
        source = folder / f"{name}.gal"
        text = original.read_text()
        if not foot:
            text = text.replace("@notes foot", "@notes end Marginalia\n@contents Index")
        source.write_text(text)
        if font:
            run(*cmd, "embed", font, source, pdf)
        else:
            build(source, pdf)
        assert inspect(pdf) == (3 if foot else 5)
        tree = json.loads(run("qpdf", "--json", pdf))
        words = boxes(pdf)
        pairs = {}
        for page, data in zip(words, tree["pages"]):
            address = data["object"]
            obj = tree["qpdf"][1]["obj:" + address]["value"]
            for link in obj.get("/Annots", []):
                tag = re.fullmatch(r"u:(Note|Return to) \[(\d+)\], \d+", link["/Contents"])
                if not tag:
                    continue
                kind, index = tag.groups()
                assert (kind, index) not in pairs
                left, bottom, right, top = link["/Rect"]
                x, y = (left + right) / 2, 595 - (top + bottom) / 2
                assert any(f"[{index}]" in word.text and float(word.attrib["xMin"]) < x < float(word.attrib["xMax"])
                           and float(word.attrib["yMin"]) < y < float(word.attrib["yMax"]) for word in page)
                pairs[kind, index] = (address, top, link["/Dest"])
        assert len(pairs) == 12
        for n in range(1, 7):
            body, call_y, forward = pairs["Note", str(n)]
            tail, marker_y, back = pairs["Return to", str(n)]
            assert forward == [tail, "/XYZ", None, marker_y + 24, None]
            assert back == [body, "/XYZ", None, call_y + 24, None]
            if foot:
                assert body == tail and marker_y + 24 < call_y
            else:
                assert body != tail and tail == tree["pages"][-1]["object"]
    print("Matched six calls to footnotes and endnotes in both directions")


def bookproof(folder, font=None):
    notesproof(folder, font)
    fieldproof(folder, font, run, inspect, raster, region)
    indexproof(folder, font, run, inspect, boxes)
    fitproof(folder, font, run, inspect)
    citationproof(folder, font)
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
    pressproof(folder, source, pdf, font)
    print(f"Verified every word, chapter destinations and blank versos over {pages} pages")


def referenceproof(folder):
    guide = Path("docs/reference.md").read_text()
    examples = re.findall(r"```text\n(.*?)```", guide, re.S)
    assert len(examples) >= 2
    for i, example in enumerate(examples):
        manuscript = folder / f"reference-{i}.gal"
        pdf = manuscript.with_suffix(".pdf")
        manuscript.write_text(example)
        data = run("transfusion", "run", "--", "preflight", manuscript, "--strict", "--json")
        build(manuscript, pdf)
        assert inspect(pdf) == json.loads(data)["pages"]
    print(f"Built and checked {len(examples)} examples from the reference")


def preflightproof(folder):
    cmd = ["transfusion", "run", "--", "preflight"]
    for name in ("auction", "census", "dawn", "estuary", "keeper", "lantern", "pressroom"):
        source = f"examples/{name}.gal"
        report = json.loads(run(*cmd, source, "--strict", "--json"))
        assert report["pages"] > 0 and report["runs"] > 0 and report["issues"] == []
    warning = folder / "warning.gal"
    warning.write_text("# Report\n---\n## Stranded")
    ordinary = json.loads(run(*cmd, warning, "--json"))
    strict = json.loads(run(*cmd, warning, "--json", "--strict", expected=4))
    assert ordinary == strict and ordinary["warnings"] == 1 and ordinary["errors"] == 0
    issue = strict["issues"][0]
    assert issue["code"] == "stranded" and issue["page"] == 2 and issue["line"] == 3
    invalid = folder / "invalid.gal"
    token = 'W"\\' * 70
    invalid.write_text("# Text\n" + token)
    failure = json.loads(run(*cmd, invalid, "--json", expected=2))
    error = failure["issues"][0]
    assert failure["errors"] == 1 and error["line"] == 2 and token in error["message"]
    badfont = json.loads(run(*cmd, warning, invalid, "--json", expected=2))
    assert badfont["issues"][0]["code"] == "font"
    print("Validated clean example manuscripts, warning gates and structured diagnostics")


def proof(folder):
    referenceproof(folder)
    preflightproof(folder)
    paragraphs(folder, build, boxes)
    bookproof(folder)
    marked_sheets(folder)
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
