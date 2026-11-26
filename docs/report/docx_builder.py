"""Small python-docx helper that renders the report block list into a Word
document formatted to the SWE7303 brief: Arial 12, double spacing, numbered
pages, title page, table of contents, list of figures and list of tables.

Fields (TOC, lists, SEQ numbers, PAGE) are refreshed by Word on opening
(updateFields is set), or manually with Ctrl+A then F9.
"""
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = "Arial"
ACCENT = RGBColor(0x1F, 0x3A, 0x5F)


# ------------------------------------------------------------------ helpers --
def _set_font(run_or_style, name=FONT, size=None, bold=None, italic=None, color=None):
    font = run_or_style.font
    font.name = name
    rpr = run_or_style.element.get_or_add_rPr() if hasattr(run_or_style, "element") else None
    if rpr is not None:
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.append(rfonts)
        for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rfonts.set(qn(attr), name)
    if size:
        font.size = Pt(size)
    if bold is not None:
        font.bold = bold
    if italic is not None:
        font.italic = italic
    if color is not None:
        font.color.rgb = color


def _field(paragraph, instr, placeholder=""):
    """Insert a complex field (TOC, SEQ, PAGE ...) into a paragraph."""
    def fld(kind):
        el = OxmlElement("w:fldChar")
        el.set(qn("w:fldCharType"), kind)
        if kind == "begin":
            el.set(qn("w:dirty"), "true")
        return el

    r1 = paragraph.add_run()
    r1._r.append(fld("begin"))
    r2 = paragraph.add_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = f" {instr} "
    r2._r.append(it)
    r3 = paragraph.add_run()
    r3._r.append(fld("separate"))
    r4 = paragraph.add_run(placeholder)
    r5 = paragraph.add_run()
    r5._r.append(fld("end"))
    return r4


def _shade(cell_or_par, hex_fill):
    if hasattr(cell_or_par, "_tc"):
        pr = cell_or_par._tc.get_or_add_tcPr()
    else:
        pr = cell_or_par._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    pr.append(shd)


def _border(paragraph, color="C9A227"):
    ppr = paragraph._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    for side in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "8")
        el.set(qn("w:space"), "4")
        el.set(qn("w:color"), color)
        bdr.append(el)
    ppr.append(bdr)


def _single(paragraph, after=2):
    pf = paragraph.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.space_after = Pt(after)
    pf.space_before = Pt(0)


INLINE = re.compile(r"(\*\*.+?\*\*|`.+?`|\*.+?\*)")


def _rich(paragraph, text, size=None):
    """Very small inline markup: **bold**, *italic*, `code`."""
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**"):
            r = paragraph.add_run(part[2:-2])
            _set_font(r, size=size, bold=True)
        elif part.startswith("`"):
            r = paragraph.add_run(part[1:-1])
            _set_font(r, name="Consolas", size=(size or 12) - 1)
        elif part.startswith("*"):
            r = paragraph.add_run(part[1:-1])
            _set_font(r, size=size, italic=True)
        else:
            r = paragraph.add_run(part)
            _set_font(r, size=size)


# ------------------------------------------------------------------ builder --
class ReportBuilder:
    def __init__(self):
        self.doc = Document()
        self._setup_styles()
        sec = self.doc.sections[0]
        sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
        for side in ("left_margin", "right_margin"):
            setattr(sec, side, Cm(2.5))
        sec.top_margin = sec.bottom_margin = Cm(2.5)
        sec.different_first_page_header_footer = True  # no number on title page
        fp = sec.footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _set_font(fp.add_run("Page "), size=10)
        _set_font(_field(fp, "PAGE", "1"), size=10)
        # Ask Word to refresh all fields (TOC, lists, numbering) on open.
        upd = OxmlElement("w:updateFields")
        upd.set(qn("w:val"), "true")
        self.doc.settings.element.append(upd)

    def _setup_styles(self):
        st = self.doc.styles
        normal = st["Normal"]
        _set_font(normal, size=12)
        normal.element.get_or_add_rPr()
        rpr = normal.element.rPr
        rf = OxmlElement("w:rFonts")
        for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rf.set(qn(a), FONT)
        rpr.append(rf)
        pf = normal.paragraph_format
        pf.line_spacing_rule = WD_LINE_SPACING.DOUBLE
        pf.space_after = Pt(6)
        for name, size in (("Heading 1", 15), ("Heading 2", 13), ("Heading 3", 12)):
            s = st[name]
            _set_font(s, size=size, bold=True, color=ACCENT)
            s.element.get_or_add_rPr()
            rf = OxmlElement("w:rFonts")
            for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
                rf.set(qn(a), FONT)
            s.element.rPr.append(rf)
            s.paragraph_format.space_before = Pt(12 if name != "Heading 1" else 18)
            s.paragraph_format.space_after = Pt(6)
            s.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            s.paragraph_format.keep_with_next = True

    # ---- blocks
    def page_break(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def heading(self, text, level=1):
        return self.doc.add_heading(text, level=level)

    def para(self, text, align=None, size=None, single=False):
        p = self.doc.add_paragraph()
        _rich(p, text, size=size)
        if align == "center":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif align == "justify":
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if single:
            _single(p, 4)
        return p

    def bullets(self, items, numbered=False):
        style = "List Number" if numbered else "List Bullet"
        for it in items:
            p = self.doc.add_paragraph(style=style)
            _rich(p, it)

    def placeholder(self, text):
        p = self.doc.add_paragraph()
        _single(p, 8)
        _shade(p, "FFF4CC")
        _border(p)
        _rich(p, text, size=10)
        return p

    def caption(self, kind, title):
        p = self.doc.add_paragraph()
        _single(p, 10)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if kind == "Figure" else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.keep_with_next = kind == "Table"
        r = p.add_run(f"{kind} ")
        _set_font(r, size=10, bold=True)
        _set_font(_field(p, f"SEQ {kind} \\* ARABIC", str(self._next(kind))), size=10, bold=True)
        r = p.add_run(f": {title}")
        _set_font(r, size=10, bold=True)

    _counters = {}

    def _next(self, kind):
        self._counters[kind] = self._counters.get(kind, 0) + 1
        return self._counters[kind]

    def figure(self, path, title, width_cm=16):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _single(p, 2)
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(path, width=Cm(width_cm))
        self.caption("Figure", title)

    def figure_placeholder(self, title, instruction):
        p = self.placeholder(instruction)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        self.caption("Figure", title)

    def table(self, title, headers, rows, widths=None, size=9):
        self.caption("Table", title)
        t = self.doc.add_table(rows=1, cols=len(headers))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        hdr = t.rows[0]
        trpr = hdr._tr.get_or_add_trPr()
        th = OxmlElement("w:tblHeader")
        th.set(qn("w:val"), "true")
        trpr.append(th)
        for i, h in enumerate(headers):
            c = hdr.cells[i]
            c.text = ""
            _shade(c, "1F3A5F")
            par = c.paragraphs[0]
            _single(par, 0)
            r = par.add_run(h)
            _set_font(r, size=size, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
        for ri, row in enumerate(rows):
            cells = t.add_row().cells
            for i, val in enumerate(row):
                cells[i].text = ""
                par = cells[i].paragraphs[0]
                _single(par, 0)
                _rich(par, str(val), size=size)
                if ri % 2 == 1:
                    _shade(cells[i], "EEF2F7")
        if widths:
            for row in t.rows:
                for i, w in enumerate(widths):
                    row.cells[i].width = Cm(w)
        spacer = self.doc.add_paragraph()
        _single(spacer, 4)
        return t

    def code(self, text, title=None, size=8):
        if title:
            p = self.doc.add_paragraph()
            _single(p, 2)
            p.paragraph_format.keep_with_next = True
            _set_font(p.add_run(title), size=10, bold=True)
        for line in text.rstrip("\n").split("\n"):
            p = self.doc.add_paragraph()
            pf = p.paragraph_format
            pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
            pf.space_after = Pt(0)
            pf.space_before = Pt(0)
            pf.left_indent = Cm(0.3)
            _shade(p, "F4F6F8")
            r = p.add_run(line if line else " ")
            _set_font(r, name="Consolas", size=size)
        sp = self.doc.add_paragraph()
        _single(sp, 4)

    def toc(self, title, instr, hint):
        h = self.doc.add_paragraph()
        _single(h, 8)
        _set_font(h.add_run(title), size=15, bold=True, color=ACCENT)
        p = self.doc.add_paragraph()
        _single(p, 4)
        _set_font(_field(p, instr, hint), size=11)

    def save(self, path):
        self.doc.save(path)
