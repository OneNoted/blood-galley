from itertools import product
from pathlib import Path
from random import Random


def loss(row, measure, final, justify):
    spaces = row.count(" ") * 3000
    letters = len(row.replace(" ", "").rstrip("-"))
    advance = letters * 6000 + spaces + (3996 if row.endswith("-") else 0)
    slack = measure * 1000 - advance
    if slack < 0 and (final or not justify or -slack * 5 > spaces):
        return None
    if final:
        return 160000 if not spaces and slack * 1000 // (measure * 1000) > 600 else 0
    if justify and slack * 5 <= spaces * 4:
        if not slack:
            return 0
        stretch = abs(slack) * 1000 // spaces
        return (stretch * (3 if slack < 0 else 1)) ** 3 // 1000
    return (600000 if justify else 0) + (slack // measure) ** 2


def optimum(text, first, rest, justify, count=None, balanced=False):
    cuts = [(i, i + 1, "") for i, c in enumerate(text) if c == " " and text[:i].split()[-1] != "77"]
    if "nnnnnnnn" in text:
        start = text.index("nnnnnnnn")
        cuts.extend((start + n, start + n, "-") for n in (3, 5))
    cuts.sort()
    candidates = []
    for mask in product((False, True), repeat=len(cuts)):
        edges = [edge for edge, on in zip(cuts, mask) if on]
        edges.append((len(text), len(text), ""))
        if count is not None and count != len(edges):
            continue
        rows = []
        total = 0
        previous = 0
        for end, after, suffix in edges:
            row = text[previous:end] + suffix
            bad = loss(row, rest if rows else first, end == len(text) and not balanced, justify)
            if bad is None:
                break
            total += bad
            if suffix:
                total += 170000 if rows and rows[-1].endswith("-") else 30000
            rows.append(row)
            previous = after
        else:
            candidates.append((len(rows) if balanced else 0, total, [-end for end, _, _ in edges], rows))
    return min(candidates)[-1] if candidates else []


def paragraphs(folder, build, boxes):
    rng = Random(2701)
    source = ["@paper a5", "@hyphen nnn-nn-nnn", "@tie 77"]
    wanted = []
    while len(wanted) < 96:
        index = len(wanted)
        parts = [str(i + 1) * rng.randint(1, 5) for i in range(7)]
        parts[2] = "nnnnnnnn"
        if index % 3 == 0:
            parts[4] = "77"
        text = " ".join(parts)
        first = rng.randint(36, 90)
        rest = rng.randint(36, 90)
        balanced = index >= 48 and index % 3 != 0
        count = rng.randint(2, 7) if index >= 48 and index % 3 != 1 else None
        justify = index % 2 == 0 and not balanced
        rows = optimum(text, first, rest, justify, count, balanced)
        if not rows:
            continue
        width = max(first, rest)
        source.extend(["---", f"@inset 90 {234 - width}"])
        if first != rest:
            source.append(("@indent " if first < rest else "@hang ") + str(abs(first - rest)))
        if balanced:
            source.append("@balance")
        if count is not None:
            source.append(f"@lines {count}")
        if justify:
            source.append("@align justify")
        source.append(text)
        wanted.append((rows, first, rest))
    manuscript = Path(folder) / "lines.gal"
    manuscript.write_text("\n".join(source))
    pdf = Path(folder) / "lines.pdf"
    build(manuscript, pdf)
    actual = boxes(pdf)
    assert len(actual) == len(wanted)
    for words, (expected, first, rest) in zip(actual, wanted):
        rows = {}
        for word in words:
            if float(word.attrib["yMin"]) < 531:
                rows.setdefault(word.attrib["yMin"], []).append(word)
        composed = []
        for i, y in enumerate(sorted(rows, key=float)):
            items = sorted(rows[y], key=lambda w: float(w.attrib["xMin"]))
            composed.append(" ".join(w.text for w in items))
            x = 138 + max(first, rest) - (rest if i else first)
            assert abs(float(items[0].attrib["xMin"]) - x) < .02
            assert float(items[-1].attrib["xMax"]) <= 138 + max(first, rest) + .02
        assert composed == expected, (composed, expected)
    print("Matched 96 paragraph layouts to exhaustive partitions with line counts, balance, ties and discretionary breaks")
