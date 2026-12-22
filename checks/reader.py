#!/usr/bin/env python3
"""Optional PDF regression checks. Requires pypdf 6 and Poppler's pdftotext."""
from pathlib import Path
import re
import subprocess

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
VOLUMES = ["finite-logic-to-aeg", "metamath-and-practice", "proof-width"]
if not __debug__:
    raise RuntimeError("Please run without -O. The checks use assert.")


def text_pages(path):
    raw = subprocess.check_output(["pdftotext", "-layout", "-enc", "UTF-8", str(path), "-"])
    return [re.sub(r"\s+", "", page) for page in raw.decode().rstrip("\f").split("\f")]


def destinations(doc):
    """Map each link in reading order to its one-based PDF page number."""
    numbers = {page.indirect_reference.idnum: n for n, page in enumerate(doc.pages, 1)}
    for page in doc.pages:
        links = []
        for annot in page.get("/Annots", []):
            obj = annot.get_object()
            if obj["/Subtype"] != "/Link":
                continue
            action = obj["/A"]
            if action["/S"] == "/URI":
                continue
            assert action["/S"] == "/GoTo", action["/S"]
            links.append(numbers[action["/D"][0].idnum])
        yield links


def check():
    path = ROOT / "proof-geometry.pdf"
    pages = text_pages(path)
    links = list(destinations(PdfReader(path)))
    assert len(pages) == len(links)
    printed = [int(x) for x in re.findall(r"〔(\d+)〕", pages[0])]
    assert printed and printed == links[0], (printed, links[0])
    offset = 1
    for volume, name in zip("一二三", VOLUMES, strict=True):
        single = text_pages(ROOT / (name + ".pdf"))
        exercises, = (i for i, t in enumerate(single, 1) if "做完一组后" in t)
        answers, = (i for i, t in enumerate(single, 1) if "自检参考解答返回题目" in t)
        question, solution = offset + exercises, offset + answers
        for local in range(1, len(single) + 1):
            n = offset + local
            footer = f"卷{volume}第{local}页回到阅读路线合订本第{n}页"
            assert pages[n-1].endswith(footer), (n, footer)
            assert 1 in links[n-1], (n, "missing link to guide")
        ref = f"卷{volume}第{answers}页"
        assert ref in single[exercises-1]
        assert f"合订本第{solution}页（{ref}）" in pages[question-1]
        assert "自检参考解答返回题目" in pages[solution-1]
        assert solution in links[question-1] and question in links[solution-1]
        if volume == "二":
            sentence = "5.62%。这说明“最深路径更浅”不意味着“总工作量大幅减少”"
            assert sentence in "".join(single)
            assert sentence in "".join(pages[offset:offset + len(single)])
        print(f"{name}: exercises {question} -> answers {solution}, dual folios OK")
        offset += len(single)
    assert len(pages) == offset
    print(f"Reader: {offset} pages, {len(printed)} guide entries, {sum(map(len, links))} internal links OK")


if __name__ == "__main__":
    check()
