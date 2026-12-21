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


def proof(folder):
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
    print("Validated PDF syntax, raster output, text bounds, pagination, escaping and rejected input")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        proof(Path(tmp))
