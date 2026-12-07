"""Small document model + ReportLab renderer for the local-setup guides."""
import re
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table,
                                TableStyle, Preformatted, PageBreak, KeepTogether, CondPageBreak)

F = r"C:\Windows\Fonts"
pdfmetrics.registerFont(TTFont("Calibri", F + r"\calibri.ttf"))
pdfmetrics.registerFont(TTFont("Calibri-Bold", F + r"\calibrib.ttf"))
pdfmetrics.registerFont(TTFont("Calibri-Italic", F + r"\calibrii.ttf"))
pdfmetrics.registerFont(TTFont("Calibri-BoldItalic", F + r"\calibriz.ttf"))
pdfmetrics.registerFont(TTFont("Consolas", F + r"\consola.ttf"))
pdfmetrics.registerFont(TTFont("Consolas-Bold", F + r"\consolab.ttf"))
addMapping("Calibri", 0, 0, "Calibri"); addMapping("Calibri", 1, 0, "Calibri-Bold")
addMapping("Calibri", 0, 1, "Calibri-Italic"); addMapping("Calibri", 1, 1, "Calibri-BoldItalic")
addMapping("Consolas", 0, 0, "Consolas"); addMapping("Consolas", 1, 0, "Consolas-Bold")
addMapping("Consolas", 0, 1, "Consolas"); addMapping("Consolas", 1, 1, "Consolas-Bold")

NAVY = colors.HexColor("#1F2A44")
ACCENT = colors.HexColor("#2F6FDE")
INK = colors.HexColor("#222222")
MUTED = colors.HexColor("#5B6475")
CODE_BG = colors.HexColor("#F4F6FA")
CODE_BORDER = colors.HexColor("#D9DEE8")
INLINE = "#9C2B4E"

S = {
    "body": ParagraphStyle("body", fontName="Calibri", fontSize=10.3, leading=14.2, textColor=INK, spaceAfter=5),
    "h1": ParagraphStyle("h1", fontName="Calibri-Bold", fontSize=16.5, leading=20, textColor=NAVY, spaceBefore=10, spaceAfter=6),
    "h2": ParagraphStyle("h2", fontName="Calibri-Bold", fontSize=12.5, leading=16, textColor=ACCENT, spaceBefore=9, spaceAfter=4),
    "h3": ParagraphStyle("h3", fontName="Calibri-Bold", fontSize=10.8, leading=14, textColor=NAVY, spaceBefore=6, spaceAfter=2),
    "cell": ParagraphStyle("cell", fontName="Calibri", fontSize=9.4, leading=12, textColor=INK),
    "cellh": ParagraphStyle("cellh", fontName="Calibri-Bold", fontSize=9.4, leading=12, textColor=colors.white),
    "code": ParagraphStyle("code", fontName="Consolas", fontSize=7.9, leading=10.2, textColor=colors.HexColor("#1B1F29")),
    "file": ParagraphStyle("file", fontName="Consolas-Bold", fontSize=8.2, leading=10, textColor=MUTED, spaceBefore=6, spaceAfter=3, leftIndent=1),
    "bullet": ParagraphStyle("bullet", fontName="Calibri", fontSize=10.3, leading=14, textColor=INK, leftIndent=14, bulletIndent=3, spaceAfter=2),
    "box": ParagraphStyle("box", fontName="Calibri", fontSize=9.8, leading=13.2, textColor=INK),
}
MAX_CODE_COLS = 102


def md(text: str) -> str:
    """Escape and convert `code` and **bold** to ReportLab markup."""
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"`([^`]+)`", rf'<font face="Consolas" size="9" color="{INLINE}">\1</font>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    return text


# ---------------- block constructors used by content files
def H1(t): return ("h1", t)
def H2(t): return ("h2", t)
def H3(t): return ("h3", t)
def P(t): return ("p", t)
def B(items): return ("bullets", items)
def N(items): return ("numbers", items)
def CODE(text, file=None): return ("code", text.strip("\n"), file)
def T(header, rows, widths=None): return ("table", header, rows, widths)
def NOTE(t): return ("box", "NOTE", t)
def WARN(t): return ("box", "WATCH OUT", t)
def CHECK(t): return ("box", "CHECK", t)
def PB(): return ("pagebreak",)


BOX_COLORS = {"NOTE": ("#EAF1FD", "#2F6FDE"), "WATCH OUT": ("#FFF4E0", "#D98A00"), "CHECK": ("#E8F6EE", "#1E8E4E")}


class GuideDoc(BaseDocTemplate):
    def __init__(self, path, title, **kw):
        super().__init__(path, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                         topMargin=20 * mm, bottomMargin=18 * mm, title=title,
                         author="Sunil Kumar Thadapaneni", subject="Local setup guide", **kw)
        self.guide_title = title
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="f",
                      leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate(id="cover", frames=[frame], onPage=self._cover),
                               PageTemplate(id="body", frames=[frame], onPage=self._page)])

    def _cover(self, c, d):
        w, h = A4
        c.saveState()
        c.setFillColor(NAVY); c.rect(0, h - 95 * mm, w, 95 * mm, stroke=0, fill=1)
        c.setFillColor(ACCENT); c.rect(0, h - 97 * mm, w, 2 * mm, stroke=0, fill=1)
        c.restoreState()

    def _page(self, c, d):
        w, h = A4
        c.saveState()
        c.setStrokeColor(CODE_BORDER); c.setLineWidth(0.6)
        c.line(18 * mm, h - 13 * mm, w - 18 * mm, h - 13 * mm)
        c.setFont("Calibri", 8.5); c.setFillColor(MUTED)
        c.drawString(18 * mm, h - 11 * mm, self.guide_title)
        c.drawRightString(w - 18 * mm, h - 11 * mm, "Local setup guide · Mode A")
        c.drawRightString(w - 18 * mm, 10 * mm, f"Page {d.page}")
        c.drawString(18 * mm, 10 * mm, "startup-saas-portfolio")
        c.restoreState()

    def afterFlowable(self, fl):
        key = getattr(fl, "_bookmark", None)
        if key:
            name, level = key
            bm = f"bm{id(fl)}"
            self.canv.bookmarkPage(bm)
            self.canv.addOutlineEntry(name, bm, level=level, closed=level > 0)


def cover(title, subtitle, meta):
    from reportlab.platypus import NextPageTemplate
    st_title = ParagraphStyle("ct", fontName="Calibri-Bold", fontSize=27, leading=32, textColor=colors.white)
    st_sub = ParagraphStyle("cs", fontName="Calibri", fontSize=13, leading=17, textColor=colors.HexColor("#C9D6F2"))
    st_kicker = ParagraphStyle("ck", fontName="Calibri-Bold", fontSize=10, leading=12, textColor=colors.HexColor("#8FB0F0"))
    out = [Spacer(1, 18 * mm), Paragraph("STARTUP-SAAS-PORTFOLIO · LOCAL SETUP GUIDE", st_kicker), Spacer(1, 4 * mm),
           Paragraph(md(title), st_title), Spacer(1, 4 * mm), Paragraph(md(subtitle), st_sub), Spacer(1, 42 * mm)]
    rows = [[Paragraph(f"<b>{md(k)}</b>", S["cell"]), Paragraph(md(v), S["cell"])] for k, v in meta]
    t = Table(rows, colWidths=[42 * mm, None])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.5, CODE_BORDER), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    out += [t, NextPageTemplate("body"), PageBreak()]
    return out


def code_pieces(text, file, width, path):
    long_lines = [ln for ln in text.splitlines() if len(ln) > MAX_CODE_COLS]
    if long_lines:
        raise ValueError(f"{len(long_lines)} code line(s) too long in {path}:\n" + "\n".join(long_lines))
    lines = text.splitlines()
    size = 20 if len(lines) <= 20 else 16          # short blocks stay in one piece
    chunks = ["\n".join(lines[i:i + size]) for i in range(0, len(lines), size)]
    pieces = []
    for n, chunk in enumerate(chunks):
        first, last = n == 0, n == len(chunks) - 1
        t = Table([[Preformatted(chunk, S["code"])]], colWidths=[width])
        style = [("BACKGROUND", (0, 0), (-1, -1), CODE_BG),
                 ("LINEBEFORE", (0, 0), (0, -1), 2.2, ACCENT),
                 ("LINEAFTER", (0, 0), (-1, -1), 0.6, CODE_BORDER),
                 ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                 ("TOPPADDING", (0, 0), (-1, -1), 6 if first else 0),
                 ("BOTTOMPADDING", (0, 0), (-1, -1), 6 if last else 0)]
        if first:
            style.append(("LINEABOVE", (0, 0), (-1, 0), 0.6, CODE_BORDER))
        if last:
            style.append(("LINEBELOW", (0, 0), (-1, -1), 0.6, CODE_BORDER))
        t.setStyle(TableStyle(style))
        pieces.append(t)
    label = [Paragraph(md(file), S["file"])] if file else []
    return [KeepTogether(label + pieces[:1])] + pieces[1:] + [Spacer(1, 8)]


def build(path, title, subtitle, meta, blocks):
    doc = GuideDoc(path, title)
    story = cover(title, subtitle, meta)
    pending = []          # headings waiting to be glued to the first piece of the next block

    def emit(flowables):
        nonlocal pending
        if pending:
            first = flowables[0]
            # Never nest KeepTogether: an inner one reports infinite height and forces a page break.
            first_items = list(first._content) if isinstance(first, KeepTogether) else [first]
            story.append(KeepTogether(pending + first_items))
            story.extend(flowables[1:])
            pending = []
        else:
            story.extend(flowables)

    h1_count = 0
    for b in blocks:
        kind = b[0]
        if kind == "h1":
            h1_count += 1
            if h1_count > 1:
                story.append(CondPageBreak(60 * mm))
            p = Paragraph(md(b[1]), S["h1"]); p._bookmark = (b[1], 0)
            rule = Table([[""]], colWidths=[doc.width], rowHeights=[1.2])
            rule.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), ACCENT)]))
            pending += [p, rule, Spacer(1, 4)]
        elif kind in ("h2", "h3"):
            p = Paragraph(md(b[1]), S[kind])
            if kind == "h2":
                p._bookmark = (b[1], 1)
            if not pending:
                story.append(CondPageBreak(30 * mm))
            pending.append(p)
        elif kind == "p":
            emit([Paragraph(md(b[1]), S["body"])])
        elif kind in ("bullets", "numbers"):
            items = [Paragraph(md(it), S["bullet"], bulletText="•" if kind == "bullets" else f"{i}.")
                     for i, it in enumerate(b[1], 1)]
            emit(items + [Spacer(1, 4)])
        elif kind == "code":
            emit(code_pieces(b[1], b[2], doc.width, path))
        elif kind == "table":
            _, header, rows, widths = b
            data = [[Paragraph(md(h), S["cellh"]) for h in header]]
            data += [[Paragraph(md(str(c)), S["cell"]) for c in r] for r in rows]
            cw = [doc.width * w for w in widths] if widths else None
            t = Table(data, colWidths=cw, repeatRows=1)
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7F9FC")]),
                ("GRID", (0, 0), (-1, -1), 0.4, CODE_BORDER), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]))
            emit([t, Spacer(1, 8)])
        elif kind == "box":
            _, label, text = b
            bg, edge = BOX_COLORS[label]
            p = Paragraph(f'<font name="Calibri-Bold" color="{edge}">{label}</font>&nbsp;&nbsp;{md(text)}', S["box"])
            t = Table([[p]], colWidths=[doc.width])
            t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(bg)),
                                   ("LINEBEFORE", (0, 0), (0, -1), 3, colors.HexColor(edge)),
                                   ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                                   ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 8)]))
            emit([Spacer(1, 3), t, Spacer(1, 7)])
        elif kind == "pagebreak":
            story.append(PageBreak())
        else:
            raise ValueError(kind)
    doc.build(story)
