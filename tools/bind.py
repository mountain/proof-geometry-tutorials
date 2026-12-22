#!/usr/bin/env python3
"""Build the one-file reading edition from the three XeLaTeX PDFs (pypdf 6)."""
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from io import BytesIO
from pathlib import Path
import shutil
import re
import subprocess
from tempfile import TemporaryDirectory

from fontTools.cffLib import CFFFontSet
from fontTools.ttLib import TTFont
from pypdf.generic import DecodedStreamObject
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, DictionaryObject, Fit, NameObject, NullObject

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
VOLUMES = {
    "finite-logic-to-aeg": "卷一　真假、路径与曲面",
    "metamath-and-practice": "卷二　从证明路径到证明库",
    "proof-width": "卷三　证明宽度与等变记忆",
}


@cache
def unicode_by_glyph(name):
    """Use the same Fandol font installation as XeLaTeX, not a guessed CID offset."""
    path = subprocess.check_output(["kpsewhich", name + ".otf"], text=True).strip()
    with TTFont(path) as otf:
        mapping = {}
        for code, glyph in sorted(otf.getBestCmap().items()):
            # Some Han glyphs double as Kangxi radicals. Prefer the ordinary
            # ideograph. Prefer U+2026 to the math alias U+22EF in CJK text.
            if not 0x2F00 <= code <= 0x2FDF:
                mapping.setdefault(glyph, chr(code).encode("utf-16-be").hex().upper())
        return mapping


def add_unicode(writer):
    """Complete missing ToUnicode maps for the CID-keyed Fandol subsets only."""
    count = 0
    for page in writer.pages:
        for ref in page["/Resources"]["/Font"].values():
            font = ref.get_object()
            base = str(font["/BaseFont"]).split("+")[-1].lstrip("/")
            if not base.startswith("Fandol") or "/ToUnicode" in font:
                continue
            if font["/Encoding"] != "/Identity-H":
                raise ValueError(f"Unexpected encoding in {base}")
            desc = font["/DescendantFonts"][0].get_object()["/FontDescriptor"]
            cff = CFFFontSet()
            cff.decompile(BytesIO(desc["/FontFile3"].get_data()), None)
            mapping = unicode_by_glyph(base.removesuffix("-Identity-H"))
            entries = []
            for glyph in cff[0].charset:
                if glyph != ".notdef":
                    cid = int(glyph.removeprefix("cid"))
                    entries.append(f"<{cid:04X}> <{mapping[glyph]}>")
            lines = ["/CIDInit /ProcSet findresource begin", "12 dict begin", "begincmap",
                     "/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def",
                     f"/CMapName /{base}-UCS def", "/CMapType 2 def",
                     "1 begincodespacerange", "<0000> <FFFF>", "endcodespacerange"]
            for start in range(0, len(entries), 100):
                chunk = entries[start:start + 100]
                lines.extend([f"{len(chunk)} beginbfchar", *chunk, "endbfchar"])
            lines.extend(["endcmap", "CMapName currentdict /CMap defineresource pop", "end", "end", ""])
            stream = DecodedStreamObject()
            stream.set_data("\n".join(lines).encode("ascii"))
            font[NameObject("/ToUnicode")] = writer._add_object(stream.flate_encode())
            count += 1
    return count


def map_standalone(path):
    writer = PdfWriter(clone_from=PdfReader(path))
    if add_unicode(writer):
        with TemporaryDirectory(dir=path.parent) as folder:
            result = Path(folder) / path.name
            writer.write(result)
            result.replace(path)
    return len(writer.pages)


def guide(books, offsets):
    """Print actual one-based bound page numbers beside the links on page one."""
    commands = []
    for i, (name, book) in enumerate(books.items(), 1):
        commands.append(r"\expandafter\def\csname file%d\endcsname{%s}" % (i, name))
        for key, dest in book.named_destinations.items():
            if re.fullmatch(r"[a-zA-Z0-9.-]+", key):
                number = offsets[name] + book.get_destination_page_number(dest) + 1
                commands.append(r"\expandafter\def\csname pg%d:%s\endcsname{%d}" % (i, key, number))
    with TemporaryDirectory() as folder:
        work = Path(folder)
        (work / "targets.tex").write_text("\n".join(commands), encoding="utf-8")
        subprocess.run(["xelatex", "-no-shell-escape", "-halt-on-error",
                        "-interaction=nonstopmode", str(TOOLS / "reader.tex")],
                       cwd=work, check=True)
        log = (work / "reader.log").read_text(encoding="utf-8")
        if "Overfull" in log or "Missing character" in log:
            raise ValueError("Check reading guide typography")
        cover = PdfReader(work / "reader.pdf")
    if len(cover.pages) != 1:
        raise ValueError("Reading guide must fit on one page")
    return cover


def copy_outline(writer, book, offset, items, parent):
    """Preserve heading levels and in-page positions, including subsections."""
    for item in items:
        if isinstance(item, list):
            copy_outline(writer, book, offset, item, last)
        else:
            index = offset + book.get_destination_page_number(item)
            coords = [None if isinstance(x, NullObject) else x for x in item.dest_array[2:]]
            fit = Fit.xyz(*coords) if item.typ == "/XYZ" else Fit.fit()
            last = writer.add_outline_item(item.title, index, parent=parent, fit=fit)


def typeset(name, offset, work):
    """Keep bound-only footers and references out of the standalone PDFs."""
    folder = work / name
    (folder / "tools").mkdir(parents=True)
    shutil.copyfile(TOOLS / "bound.tex", folder / "tools" / "bound.tex")
    filename = name + ".tex"
    source = (ROOT / filename).read_text(encoding="utf-8")
    (folder / filename).write_text(r"\def\BookOffset{%d}" % offset + "\n" + source,
                                   encoding="utf-8")
    subprocess.run(["latexmk", "-norc", "-xelatex", "-interaction=nonstopmode",
                    "-halt-on-error", "-file-line-error", "-latexoption=-no-shell-escape",
                    filename], cwd=folder, check=True)
    log = (folder / (name + ".log")).read_text(encoding="utf-8")
    if any(x in log for x in ("undefined references", "Overfull", "Missing character")):
        raise ValueError(f"Check references and typography in {name}")
    return PdfReader(folder / (name + ".pdf"))


def bind():
    offsets, counts = {}, {}
    size = 1
    for name in VOLUMES:
        offsets[name] = size
        counts[name] = map_standalone(ROOT / (name + ".pdf"))
        size += counts[name]
    with TemporaryDirectory() as folder, ThreadPoolExecutor(max_workers=3) as pool:
        builds = {name: pool.submit(typeset, name, offset, Path(folder))
                  for name, offset in offsets.items()}
        books = {name: job.result() for name, job in builds.items()}
    for name, book in books.items():
        if len(book.pages) != counts[name]:
            raise ValueError(f"Page count mismatch for {name}. Recompile the standalone PDFs.")
    index = guide(books, offsets)
    writer = PdfWriter()
    writer.add_metadata({"/Title": "证明的几何：真假、路径与宽度（三卷合订本）",
                         "/Author": "据苑明理的论文与研究札记整理"})
    writer.add_page(index.pages[0])
    writer.add_outline_item("阅读路线", 0, bold=True)
    sources = ["reader"]
    for name, book in books.items():
        for page in book.pages:
            writer.add_page(page)
            sources.append(name)
        top = writer.add_outline_item(VOLUMES[name], offsets[name], bold=True, is_open=False)
        copy_outline(writer, book, offsets[name], book.outline, top)

    # Each volume has its own 'section.1', 'page.1', etc. Resolve names in the
    # source or target volume before replacing links by explicit destinations.
    offsets["reader"] = 0
    books["reader"] = index
    targets = {name: book.named_destinations for name, book in books.items()}
    links = 0
    for name, page in zip(sources, writer.pages, strict=True):
        for ref in page.get("/Annots", []):
            annot = ref.get_object()
            if annot.get("/Subtype") != "/Link":
                continue
            action = annot["/A"]
            kind = action["/S"]
            if kind == "/URI":
                continue
            if kind == "/GoToR":
                dest_book = Path(action["/F"]).stem
            elif kind == "/GoTo":
                dest_book = name
            else:
                raise ValueError(f"Unsupported PDF action {kind}")
            dest = action["/D"]
            # Normalize whole-volume links to the same XYZ view as the guide.
            if kind == "/GoToR" and dest == [0, "/Fit"]:
                dest = "Doc-Start"
            if isinstance(dest, str):
                item = targets[dest_book][dest]
                number = books[dest_book].get_destination_page_number(item)
                view = item.dest_array[1:]
            elif kind == "/GoToR":
                number, *view = dest
            else:
                raise ValueError("Expected a named XeLaTeX destination")
            if not 0 <= number < len(books[dest_book].pages):
                raise ValueError(f"Missing page in {dest_book}")
            target = writer.pages[offsets[dest_book] + number].indirect_reference
            annot[NameObject("/A")] = DictionaryObject({
                NameObject("/S"): NameObject("/GoTo"),
                NameObject("/D"): ArrayObject([target, *view]),
            })
            links += 1
    writer.set_page_label(0, size - 1, style="/D", start=1)
    add_unicode(writer)
    writer.compress_identical_objects()
    writer.write(ROOT / "proof-geometry.pdf")
    print(f"proof-geometry.pdf: {size} pages, {links} internal links")


if __name__ == "__main__":
    bind()
