import json
import re
from collections import defaultdict
from pathlib import Path


def source_counts(source):
    terms = {}
    counts = defaultdict(dict)
    page = 4
    for line, text in enumerate(source.read_text().splitlines(), 1):
        if text.startswith("@term "):
            name, *aliases = map(str.strip, text[6:].split("|"))
            for key in [name, *aliases]:
                terms[key.lower()] = name
        if text == "---" or text.startswith("@chapter "):
            page += 1
        if text.startswith("@chapter "):
            text = text[9:]
        if text.startswith(("@", "|")):
            continue
        for word in re.sub(r"\[\^\w+\]", "", text).split():
            key = word.strip(".,?!:;\"").lower()
            if key in terms:
                found = counts[terms[key]].setdefault(page, [line, 0])
                found[1] += 1
    assert page == 12 and len(counts) == 36
    return counts


def verify_subjects(records, counts):
    assert [r["name"] for r in records] == sorted(counts, key=str.lower)
    for record in records:
        pages = counts[record["name"]]
        assert [p["page"] for p in record["pages"]] == list(pages)
        assert record["count"] == sum(c for line, c in pages.values())
        for item in record["pages"]:
            assert [item["source"], item["count"]] == pages[item["page"]]


def indexproof(folder, font, run, inspect, boxes):
    source = Path("examples/archive.gal")
    pdf = folder / "archive.pdf"
    cmd = ["transfusion", "run", "--"]
    params = [font] if font else []
    run(*cmd, "preflight", source, "--strict", *params)
    run(*cmd, *(["embed", font] if font else ["build"]), source, pdf)
    assert inspect(pdf) == 15
    records = json.loads(run(*cmd, "subjects", source, *params))
    verify_subjects(records, source_counts(source))
    doc = json.loads(run("qpdf", "--json", pdf))
    assert len(doc["acroform"]["fields"]) == 19
    ids = [p["object"] for p in doc["pages"]]
    last = doc["qpdf"][1]["obj:" + ids[-1]]["value"]
    targets = [(r["name"], p["page"], p["top"]) for r in records for p in r["pages"]]
    assert len(targets) == 88
    labels = boxes(pdf)[-1]
    for (name, page, top), link in zip(targets, last["/Annots"], strict=True):
        assert link["/Contents"] == f"u:{name}, {page}"
        assert link["/Dest"] == [ids[page - 1], "/XYZ", None, 619 - top, None]
        x, y, right, high = link["/Rect"]
        matching = [w.text for w in labels if x <= float(w.attrib["xMin"]) < float(w.attrib["xMax"]) <= right
                    and y <= 595 - (float(w.attrib["yMin"]) + float(w.attrib["yMax"])) / 2 < high]
        assert matching == [str(page)], (name, page, matching)
    print("Matched the archive to independent subject counts and all 88 printed index links")
