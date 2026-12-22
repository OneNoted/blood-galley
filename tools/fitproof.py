import json
from pathlib import Path


def fitproof(folder, font, run, inspect):
    cmd = ["transfusion", "run", "--"]
    source = Path("examples/broadside.gal")
    params = [font] if font else []
    report = json.loads(run(*cmd, "preflight", source, "--strict", "--json", *params))
    assert report["pages"] == 2 and report["fields"] == 3
    preview = json.loads(run(*cmd, "fit", source, "7", *params))
    assert preview["source"] == 7 and preview["requested"] == 2 and preview["balanced"]
    assert preview["automatic"]["lines"] == 2
    assert [c["lines"] for c in preview["choices"]] == [1, 2, 3, 4]
    lines = source.read_text().splitlines()
    for c in preview["choices"]:
        count = c["lines"]
        assert lines[4].startswith("@lines ")
        lines[4] = f"@lines {count}"
        candidate = folder / f"handbill-{count}.gal"
        candidate.write_text("\n".join(lines))
        pdf = candidate.with_suffix(".pdf")
        build = [*cmd, *(["embed", font] if font else ["build"]), candidate, pdf]
        if count == 1:
            assert c["review"]["errors"] and not c["rows"]
            run(*build, expected=2)
            assert not pdf.exists()
            continue
        run(*build)
        assert inspect(pdf) == c["review"]["pages"]
        assert c["review"] == json.loads(run(*cmd, "preflight", candidate, "--json", *params))
        pages = [json.loads(row) for row in run(*cmd, "map", candidate, *params).splitlines()]
        expected = [{"page": page["page"], "run": item} for page in pages
                    for item in page["runs"] if item["source"] == 7]
        assert c["rows"] == expected and len(expected) == count
        for row in expected:
            item = row["run"]
            assert 0 <= 420000 - 2 * item["x"] - item["width"] < 2000
    print("Rebuilt all headline previews and verified the centered text and full page counts")
