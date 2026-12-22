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


def chinese_text(book, pages, samples):
    """Ensure the CJK text is searchable even without Poppler's fallback CMaps."""
    fonts = set()
    for page in book.pages:
        for ref in page["/Resources"]["/Font"].values():
            font = ref.get_object()
            if "Fandol" in font["/BaseFont"]:
                fonts.add(ref.idnum)
                assert "/ToUnicode" in font, font["/BaseFont"]
    assert fonts
    for sample in samples:
        i = next(i for i, t in enumerate(pages) if sample in t)
        assert sample in re.sub(r"\s+", "", book.pages[i].extract_text()), (i + 1, sample)
    return len(fonts)


def check():
    path = ROOT / "proof-geometry.pdf"
    pages = text_pages(path)
    book = PdfReader(path)
    assert "/PageLabels" in book.root_object
    assert book.page_labels == [str(i) for i in range(1, len(pages)+1)]
    samples = {
        "一": ["从参数矩形到上半平面", "同一组五个候选", "四层融合图。四层依次为", "能少问一次吗", "四个邻点", "让细边穿过接缝", "同走三条边"],
        "二": ["两行中的", "多出的七条从哪里来", "展开总量相对降幅",
              "一枚Z省去了哪几步", "动手核对一笔总账", "2falsed"],
        "三": ["同一座见证塔", "从乘积到交集", "三卷双轴地图", "决定能忘掉什么的",
              "先在每列圈一个点", "一行能合并", "亲手造出状态链",
              "三点轮换，亲手写完所有答法", "反向也至少需要这么多"],
    }
    matched = chinese_text(book, pages, ["证明的几何", "四小时研讨班", *sum(samples.values(), [])])
    print(f"Chinese extraction: {matched} bound Fandol subsets with ToUnicode")
    links = list(destinations(book))
    repo = "https://github.com/mountain/proof-geometry-tutorials"
    uris = [a.get_object()["/A"]["/URI"] for page in book.pages for a in page.get("/Annots", [])
            if a.get_object().get("/A", {}).get("/S") == "/URI"]
    pins = re.findall(re.escape(repo) + r"/archive/([a-f0-9]{40})\.zip", "\n".join(uris))
    assert len(pins) == 2 and len(set(pins)) == 1
    assert uris.count(repo) == 2 and uris.count(f"{repo}/tree/{pins[0]}") == 2
    assert f"{repo}/archive/{pins[0]}.zip" in (ROOT / "README.md").read_text(encoding="utf-8")
    assert len(pages) == len(links)
    printed = [int(x) for x in re.findall(r"〔(\d+)〕", pages[0])]
    assert printed and printed == links[0], (printed, links[0])
    offset = 1
    for volume, name in zip("一二三", VOLUMES, strict=True):
        single = text_pages(ROOT / (name + ".pdf"))
        separate = PdfReader(ROOT / (name + ".pdf"))
        chinese_text(separate, single, samples[volume])
        if volume == "一":
            # A correct page number can still lead to the paragraph before a diagram.
            grid = separate.get_destination_page_number(separate.named_destinations["marked-grids"])
            assert "实心圆标出同一世界" in single[grid]
            bound_grid = offset + grid + 1
            assert "实心圆标出同一世界" in pages[bound_grid-1]
            assert bound_grid in links[0]
            sources = [i for i, t in enumerate(single) if
                       "五世界的两幅图" in t or "§9的两幅图" in t]
            assert len(sources) == 2
            assert all(bound_grid in links[offset+i] for i in sources)
            flag = separate.get_destination_page_number(separate.named_destinations["flag-stack"])
            assert "同走三条边" in single[flag] and "chain.mm" in single[flag]
            bridge, = (i for i, t in enumerate(pages) if "交换第二份假设的两端" in t)
            assert offset + flag + 1 in links[bridge]
            assert bridge + 1 in links[offset+flag]
        for edition in (single, pages[offset:offset + len(single)]):
            if volume == "一":
                assert any("12.2四层融合图从上往下看" in t and "四层融合图。四层依次为" in t
                           for t in edition)
                assert any("资源非单调性" in t and "同统计量而不同周期" in t for t in edition)
            if volume == "二":
                assert any("首次下降所需的极小改写集" in t and t.count("48,621") >= 3
                           for t in edition)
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
            assert any("绝对差与相对降幅" in t and sentence in t for t in single)
            assert sentence in "".join(pages[offset:offset + len(single)])
        print(f"{name}: exercises {question} -> answers {solution}, dual folios OK")
        offset += len(single)
    assert len(pages) == offset
    print(f"Reader: {offset} pages, {len(printed)} guide entries, {sum(map(len, links))} internal links OK")


if __name__ == "__main__":
    check()
