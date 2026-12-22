import json
from layerproof import layerproof


def filled_copy(folder, pdf, tree, run):
    raw = json.loads(run("qpdf", "--json-output", "--json-stream-data=none", pdf))
    objects = raw["qpdf"][1]
    root = "obj:" + objects["trailer"]["value"]["/Root"]
    changed = {root: objects[root]}
    changed[root]["value"]["/AcroForm"]["/NeedAppearances"] = True
    values = {"date": "June 6 - Mira", "route": "Bay Walk", "gate": "4", "bend": "3", "reeds": "7", "sum": "14"}
    for field in tree["acroform"]["fields"]:
        name = field["fullname"]
        key = "obj:" + field["object"]
        if name == "complete":
            changed[key] = objects[key]
            changed[key]["value"].update({"/V": "/Yes", "/AS": "/Yes"})
        if name in values:
            changed[key] = objects[key]
            changed[key]["value"]["/V"] = "u:" + values[name]
    raw["qpdf"][1] = changed
    update = folder / "update.json"
    update.write_text(json.dumps(raw))
    stale = folder / "pending.pdf"
    filled = folder / "filled.pdf"
    run("qpdf", "--update-from-json=" + str(update), pdf, stale)
    run("qpdf", "--generate-appearances", stale, filled)
    return filled


def fieldproof(folder, font, run, inspect, raster, region):
    cmd = ["transfusion", "run", "--"]
    source = "examples/dawn.gal"
    params = [font] if font else []
    pdf = folder / "workbook.pdf"
    if font:
        run(*cmd, "embed", font, source, pdf)
    else:
        run(*cmd, "build", source, pdf)
    assert inspect(pdf) == 12
    tree = json.loads(run("qpdf", "--json", pdf))
    schema = json.loads(run(*cmd, "fields", source, *params))
    report = json.loads(run(*cmd, "preflight", source, "--json", *params))
    assert report["errors"] == 0 and report["notes"] == 3 and report["links"] == 26
    assert len(schema) == report["fields"] == 14
    boxes = {}
    for entry, field in zip(schema, tree["acroform"]["fields"], strict=True):
        assert entry["page"] == field["pageposfrom1"] and entry["page"] in (11, 12)
        assert entry["name"] == field["fullname"]
        assert entry["label"] == field["alternativename"]
        assert (entry["type"] == "text") == field["istext"]
        default = entry["default"]
        expected = "u:" + default if field["istext"] else ("/Yes" if default else "/Off")
        assert expected == field["value"] == field["defaultvalue"]
        data = tree["qpdf"][1]["obj:" + field["object"]]["value"]
        assert data["/Rect"] == entry["rect"] and data["/F"] == 4
        boxes[entry["name"]] = entry["rect"]
    original = raster(pdf, folder / "workbook")
    layerproof(folder, source, params, run, inspect, raster, pdf, original)
    filled = filled_copy(folder, pdf, tree, run)
    assert inspect(filled) == 12
    text = run("pdftotext", "-f", "11", "-l", "11", filled, "-")
    assert b"Reed Walk" not in text and text.count(b"Bay Walk") == text.count(b"June 6 - Mira") == 1
    updated = raster(filled, folder / "completed")
    x, y, right, top = boxes["complete"]
    rect = (x + 1, 596 - top, right - x - 2, top - y - 2)
    assert sum(region(updated[10], *rect)) < sum(region(original[10], *rect))
    static = folder / "cards.pdf"
    run(*cmd, "extract", source, "11-12", static, *params)
    assert inspect(static) == 2
    assert not json.loads(run("qpdf", "--json", static))["acroform"]["hasacroform"]
    text = run("pdftotext", static, "-")
    assert text.count(b"Reed Walk") == 1
    cards = raster(static, folder / "cards")
    for name in ("route", "minutes"):
        left, low, high, upper = boxes[name]
        rect = (left, 595 - upper, high - left, upper - low)
        i = 0 if name == "route" else 1
        assert region(cards[i], *rect) == region(original[i + 10], *rect)
    print("Filled and regenerated the workbook, checked 14 widget rectangles and compared paper defaults")
