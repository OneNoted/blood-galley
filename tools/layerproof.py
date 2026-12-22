import json
import xml.etree.ElementTree as ET


def mapped_words(run, pdf, pages):
    tree = ET.fromstring(run("pdftotext", "-bbox", pdf, "-"))
    count = 0
    for page, actual in zip(pages, tree.iterfind(".//{*}page"), strict=True):
        assert page["width"] == int(float(actual.attrib["width"]) * 1000)
        assert page["height"] == int(float(actual.attrib["height"]) * 1000)
        pool = list(actual.iterfind(".//{*}word"))
        for row in page["runs"]:
            baseline = row["baseline"] / 1000
            assert row["words"][0]["x"] == row["x"]
            assert row["words"][-1]["x"] + row["words"][-1]["width"] == row["x"] + row["width"]
            for word in row["words"]:
                match = next((w for w in pool if w.text == word["text"]
                              and abs(float(w.attrib["xMin"]) * 1000 - word["x"]) < 0.1
                              and abs(float(w.attrib["xMax"]) * 1000 - word["x"] - word["width"]) < 0.1
                              and float(w.attrib["yMin"]) < baseline < float(w.attrib["yMax"])), None)
                assert match is not None, (page["page"], row, word)
                pool.remove(match)
                count += 1
    return count


def mapped_links(pages, doc):
    objects = doc["qpdf"][1]
    ids = [p["object"] for p in doc["pages"]]
    for page, ref in zip(pages, ids, strict=True):
        obj = objects["obj:" + ref]["value"]
        targets = page["links"] + page["fields"]
        for target, annot in zip(targets, obj.get("/Annots", []), strict=True):
            if isinstance(annot, str):
                annot = objects["obj:" + annot]["value"]
            x, y, w, h = target["rect"]
            top = page["height"] - y
            assert [v * 1000 for v in annot["/Rect"]] == [x, top - h, x + w, top]
            if "name" in target:
                assert annot["/T"] == "u:" + target["name"]
            else:
                point = (page["height"] - target["top"]) / 1000 + 24
                assert annot["/Dest"] == [ids[target["target"] - 1], "/XYZ", None, point, None]


def layerproof(folder, source, params, run, inspect, raster, pdf, original):
    cmd = ["transfusion", "run", "--"]
    pages = [json.loads(row) for row in run(*cmd, "map", source, *params).splitlines()]
    words = mapped_words(run, pdf, pages)
    proof = folder / "layered.pdf"
    run(*cmd, "proof", source, proof, *params)
    assert inspect(proof) == len(pages)
    doc = json.loads(run("qpdf", "--json-output", "--json-stream-data=none", proof))
    objects = doc["qpdf"][1]
    root = "obj:" + objects["trailer"]["value"]["/Root"]
    oc = objects[root]["value"]["/OCProperties"]
    refs = oc["/OCGs"]
    assert len(refs) == 3 and refs == oc["/D"]["/Order"]
    assert all(objects["obj:" + ref]["value"]["/Type"] == "/OCG" for ref in refs)
    mapped_links(pages, json.loads(run("qpdf", "--json", proof)))
    doc["qpdf"][1] = {root: objects[root]}
    for i, enabled in enumerate([[], *[[ref] for ref in refs]]):
        oc["/D"].update({"/BaseState": "/OFF", "/ON": enabled})
        update = folder / "layers.json"
        update.write_text(json.dumps(doc))
        changed = folder / f"layer{i}.pdf"
        run("qpdf", "--update-from-json=" + str(update), proof, changed)
        images = raster(changed, folder / f"layer{i}")
        differences = [n for n, (a, b) in enumerate(zip(images, original, strict=True), 1) if a != b]
        expected = [[], [p["page"] for p in pages if p["role"] != "blank"],
                    list(range(1, len(pages) + 1)), [p["page"] for p in pages if p["links"] or p["fields"]]]
        assert differences == expected[i], (i, differences, expected[i])
    print(f"Matched {words} word positions and annotation geometry, toggled all three proof layers")
