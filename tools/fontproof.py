import ctypes as c
import ctypes.util
import json
import re
import os
import struct
import tempfile
from pathlib import Path

from proof import bookproof, inspect, run


def checksum(data):
    padded = data + bytes(-len(data) % 4)
    return sum(x[0] for x in struct.iter_unpack(">I", padded)) % (1 << 32)


def directory(raw):
    count = struct.unpack_from(">H", raw, 4)[0]
    return {tag: (total, start, size) for tag, total, start, size in
            struct.iter_unpack(">4sIII", raw[12:12 + 16 * count])}


def verify_tables(raw):
    assert checksum(raw) == 0xB1B0AFBA
    records = directory(raw)
    for name, (expected, offset, size) in records.items():
        assert offset % 4 == 0
        data = raw[offset:offset + size]
        if name == b"head":
            data = data[:8] + bytes(4) + data[12:]
        assert len(data) == size and checksum(data) == expected
    loca, glyf = records[b"loca"], records[b"glyf"]
    starts = [x[0] for x in struct.iter_unpack(">I", raw[loca[1]:loca[1] + loca[2]])]
    assert starts == sorted(starts) and starts[0] == 0 and starts[-1] == glyf[2]


def metrics(path, chars):
    ft = c.CDLL(ctypes.util.find_library("freetype"))
    library = c.c_void_p()
    face = c.c_void_p()
    if ft.FT_Init_FreeType(c.byref(library)) or ft.FT_New_Face(library, os.fsencode(path), 0, c.byref(face)):
        raise ValueError(f"FreeType could not open {path}")
    advances = {}
    try:
        for char in chars:
            gid = ft.FT_Get_Char_Index(face, c.c_ulong(ord(char)))
            if not gid:
                continue
            advance = c.c_long()
            assert ft.FT_Load_Glyph(face, gid, 1) == 0
            assert ft.FT_Get_Advance(face, gid, 1, c.byref(advance)) == 0
            advances[char] = advance.value
    finally:
        ft.FT_Done_Face(face)
        ft.FT_Done_FreeType(library)
    return advances


def fontproof(font, tmp):
    output = tmp / "subset.ttf"
    text = Path("examples/repertoire.txt")
    run("transfusion", "run", "--", "subset", font, text, output)
    data = output.read_bytes()
    verify_tables(data)
    chars = set(text.read_text().rstrip())
    expected = metrics(font, chars)
    assert len(expected) == len(chars)
    assert metrics(output, chars | {"X"}) == expected
    run("fc-scan", "--format", "%{charset}", output)
    locked = bytearray(font.read_bytes())
    offset = directory(locked)[b"OS/2"][1]
    struct.pack_into(">H", locked, offset + 8, 256)
    refused = tmp / "locked.ttf"
    refused.write_bytes(locked)
    run("transfusion", "run", "--", "font", refused, expected=2)
    print(f"{len(chars)} glyphs loaded with matching advances, table sums and embedding checks passed")


def embedded(font, tmp):
    output = tmp / "archipelago.pdf"
    run("transfusion", "run", "--", "embed", font, "examples/archipelago.gal", output)
    assert inspect(output) == 2
    text = run("pdftotext", output, "-").decode()
    for word in ("Över sundet", "Åland", "Ελληνικά", "θάλασσα", "Русский", "море"):
        assert word in text
    assert re.search(rb"CID TrueType\s+Identity-H\s+yes\s+yes\s+yes", run("pdffonts", output))
    assert "En resa genom skärgården" in run("pdfinfo", output).decode()
    objects = json.loads(run("qpdf", "--json", output))["qpdf"][1]
    descriptor = next(o["value"] for o in objects.values() if "/FontFile2" in o.get("value", {}))
    number = descriptor["/FontFile2"].split()[0]
    raw = run("qpdf", "--show-object=" + number, "--filtered-stream-data", output)
    verify_tables(raw)
    extracted = tmp / "embedded.ttf"
    extracted.write_bytes(raw)
    chars = set("ÖÅåöΕλληνικάморе")
    assert metrics(font, chars) == metrics(extracted, chars)
    run("pdftoppm", "-scale-to", "400", output, tmp / "render")
    print("Embedded CID subset verified by text extraction, font metrics and rasterization")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        font = Path(os.environ["GALLEY_FONT"])
        fontproof(font, Path(tmp))
        embedded(font, Path(tmp))
        bookproof(Path(tmp), font)
