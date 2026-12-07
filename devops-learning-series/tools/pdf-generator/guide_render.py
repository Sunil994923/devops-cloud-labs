"""Document model + ReportLab renderer for the DevOps POC guides.

Based on the renderer of the startup-saas-portfolio local setup guides (same look:
navy cover band, Calibri body, Consolas code blocks with an accent bar, NOTE / CHECK /
WATCH OUT boxes), extended with:
  * FILE(path)  - prints a file from reference-solution/ verbatim (single source of truth)
  * DIAG(...)   - vector architecture / workflow diagrams (boxes, groups, arrows)
  * automatic code-font reduction for wide blocks (no hard failure below 140 columns)
"""
import io
import os
import re

from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.fonts import addMapping
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Frame, KeepTogether, NextPageTemplate,
                                PageBreak, PageTemplate, Paragraph, Preformatted, Spacer, Table, TableStyle)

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
    "h1": ParagraphStyle("h1", fontName="Calibri-Bold", fontSize=16.5, leading=20, textColor=NAVY,
                         spaceBefore=10, spaceAfter=6),
    "h2": ParagraphStyle("h2", fontName="Calibri-Bold", fontSize=12.5, leading=16, textColor=ACCENT,
                         spaceBefore=9, spaceAfter=4),
    "h3": ParagraphStyle("h3", fontName="Calibri-Bold", fontSize=10.8, leading=14, textColor=NAVY,
                         spaceBefore=6, spaceAfter=2),
    "cell": ParagraphStyle("cell", fontName="Calibri", fontSize=9.4, leading=12, textColor=INK),
    "cellh": ParagraphStyle("cellh", fontName="Calibri-Bold", fontSize=9.4, leading=12, textColor=colors.white),
    "code": ParagraphStyle("code", fontName="Consolas", fontSize=7.9, leading=10.2,
                           textColor=colors.HexColor("#1B1F29")),
    "file": ParagraphStyle("file", fontName="Consolas-Bold", fontSize=8.2, leading=10, textColor=MUTED,
                           spaceBefore=6, spaceAfter=3, leftIndent=1),
    "bullet": ParagraphStyle("bullet", fontName="Calibri", fontSize=10.3, leading=14, textColor=INK,
                             leftIndent=14, bulletIndent=3, spaceAfter=2),
    "box": ParagraphStyle("box", fontName="Calibri", fontSize=9.8, leading=13.2, textColor=INK),
    "caption": ParagraphStyle("caption", fontName="Calibri-Italic", fontSize=8.8, leading=11, textColor=MUTED,
                              spaceBefore=2, spaceAfter=8),
}
CODE_PAD = 15          # left + right padding inside code blocks (points)
MAX_CODE_COLS = 140    # hard limit; wider blocks are shrunk down to this
# Monorepo root: tools/pdf-generator -> ../..
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
REF_ROOT = REPO_ROOT   # FILE("01-docker-poc", "app/Dockerfile") reads from the POC folder
GH_REPO = "https://github.com/Sunil994923/devops-cloud-labs"
GH = GH_REPO + "/tree/main/devops-learning-series"   # this series inside the devops-cloud-labs repo
GH_BLOB = GH_REPO + "/blob/main/devops-learning-series"
LINK = "#2F6FDE"        # visible link colour (blue)


def md(text: str) -> str:
    """Escape and convert `code`, **bold**, *italic* and [label](url) to ReportLab markup."""
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    spans = []

    def keep(m):
        spans.append(f'<font face="Consolas" size="9" color="{INLINE}">{m.group(1)}</font>')
        return f"\x00{len(spans) - 1}\x00"

    def keep_link(m):
        label, url = m.group(1), m.group(2)
        spans.append(f'<link href="{url}" color="{LINK}"><u>{label}</u></link>')
        return f"\x00{len(spans) - 1}\x00"

    text = re.sub(r"`([^`]+)`", keep, text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", keep_link, text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: spans[int(m.group(1))], text)


def alink(label: str, href: str) -> str:
    """Markdown-style link that md() will turn into a blue underlined PDF link."""
    return f"[{label}]({href})"


# ---------------- block constructors used by the content files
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


def FILE(poc, rel, label=None):
    """Print a file from <poc>/<rel> with a clickable GitHub path as the label."""
    path = os.path.join(REF_ROOT, poc, rel)
    text = io.open(path, encoding="utf-8").read().rstrip("\n")
    shown = label or f"{poc}/{rel}"
    gh = f"{GH_BLOB}/{poc}/{rel.replace(chr(92), '/')}"
    return ("code", text, f"{shown}  →  {gh}")


def RELATED(related: dict):
    """Cover box listing related PDFs and the code folder (relative + GitHub fallback)."""
    return ("related", related)


def BACK():
    """Back-to-contents marker inserted after each main section."""
    return ("back",)


CAPTURE_ROOT = os.path.join(os.path.dirname(__file__), "captures")


def TERM(name, title=None, max_lines=40, caption=None):
    """Real terminal output from captures/<name>.txt. Missing files become a NOTE placeholder."""
    path = os.path.join(CAPTURE_ROOT, name + ".txt")
    if not os.path.isfile(path):
        return ("box", "NOTE", f"Terminal capture `{name}.txt` not bundled; run the command locally and compare.")
    text = io.open(path, encoding="utf-8").read().rstrip("\n")
    lines = text.splitlines()
    if len(lines) > max_lines:
        keep = max_lines // 2
        lines = lines[:keep] + ["[... output shortened ...]"] + lines[-keep:]
    return ("term", "\n".join(lines), title or "Git Bash", caption)


def SHOT(name, url=None, caption=None, width=1.0, crop=None):
    """A real browser screenshot from _source/captures/<name>.png, shown under an address bar with its URL.
    crop=(top, bottom) in pixels shows only that vertical part of the page."""
    return ("shot", os.path.join(CAPTURE_ROOT, name + ".png"), caption, width, url, crop)


def DIAG(nodes, edges=(), groups=(), cols=6, rows=3, height=60, caption=None):
    """Grid-based diagram. height in mm.
    node  = (id, "label\\nsecond line", col, row, colspan=1, rowspan=1, kind="box")
            kind: box | accent | navy | store | actor | muted | good | bad
    edge  = (from_id, to_id, "label", style)   style: "solid" | "dashed"
    group = ("label", col0, row0, col1, row1)  inclusive cell range, drawn as dashed container
    """
    return ("diagram", nodes, edges, groups, cols, rows, height, caption)


BOX_COLORS = {"NOTE": ("#EAF1FD", "#2F6FDE"), "WATCH OUT": ("#FFF4E0", "#D98A00"), "CHECK": ("#E8F6EE", "#1E8E4E")}
NODE_STYLE = {   # fill, stroke, text
    "box": ("#FFFFFF", "#2F6FDE", "#1F2A44"),
    "accent": ("#2F6FDE", "#2F6FDE", "#FFFFFF"),
    "navy": ("#1F2A44", "#1F2A44", "#FFFFFF"),
    "store": ("#F4F6FA", "#5B6475", "#1F2A44"),
    "actor": ("#FFF4E0", "#D98A00", "#5A3B00"),
    "muted": ("#F7F9FC", "#B7C0D0", "#5B6475"),
    "good": ("#E8F6EE", "#1E8E4E", "#14532D"),
    "bad": ("#FDECEC", "#C0392B", "#7B1D14"),
}


class GuideDoc(BaseDocTemplate):
    def __init__(self, path, title, header_right, footer_left, total_pages=None, **kw):
        super().__init__(path, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                         topMargin=20 * mm, bottomMargin=18 * mm, title=title,
                         author="Sunil Kumar Thadapaneni", subject="Local POC guide", **kw)
        self.guide_title = title
        self.header_right = header_right
        self.footer_left = footer_left
        self.total_pages = total_pages
        self.toc_entries = []  # (level, title, page, bookmark_name)
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="f",
                      leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate(id="cover", frames=[frame], onPage=self._cover),
                               PageTemplate(id="body", frames=[frame], onPage=self._page)])

    def _cover(self, c, d):
        w, h = A4
        c.saveState()
        c.setFillColor(NAVY); c.rect(0, h - 102 * mm, w, 102 * mm, stroke=0, fill=1)
        c.setFillColor(ACCENT); c.rect(0, h - 104 * mm, w, 2 * mm, stroke=0, fill=1)
        c.restoreState()

    def _page(self, c, d):
        w, h = A4
        c.saveState()
        c.setStrokeColor(CODE_BORDER); c.setLineWidth(0.6)
        c.line(18 * mm, h - 13 * mm, w - 18 * mm, h - 13 * mm)
        c.setFont("Calibri", 8.5); c.setFillColor(MUTED)
        c.drawString(18 * mm, h - 11 * mm, self.guide_title[:70])
        c.drawRightString(w - 18 * mm, h - 11 * mm, self.header_right)
        # Footer: series · Contents link · page X of Y
        c.setFillColor(MUTED)
        c.drawString(18 * mm, 10 * mm, self.footer_left)
        c.setFillColor(ACCENT)
        c.setFont("Calibri", 8.5)
        c.drawString(70 * mm, 10 * mm, "Contents")
        try:
            c.linkRect("", "toc", (68 * mm, 7 * mm, 98 * mm, 13 * mm), relative=1)
        except Exception:
            pass
        c.setFillColor(MUTED)
        if self.total_pages:
            c.drawRightString(w - 18 * mm, 10 * mm, f"Page {d.page} of {self.total_pages}")
        else:
            c.drawRightString(w - 18 * mm, 10 * mm, f"Page {d.page}")
        c.restoreState()

    def afterFlowable(self, fl):
        key = getattr(fl, "_bookmark", None)
        if key:
            name, level = key
            bm = getattr(fl, "_bm_name", f"bm{abs(hash((name, level, self.page))) % 10_000_000}")
            self.canv.bookmarkPage(bm)
            # Outline open at level 1 (H1 open, H2 closed under them)
            self.canv.addOutlineEntry(name[:80], bm, level=level, closed=(level > 0))
            self.toc_entries.append((level, name, self.page, bm))
        if getattr(fl, "_toc_anchor", False):
            self.canv.bookmarkPage("toc")


def cover(kicker, title, subtitle, meta, related=None):
    st_title = ParagraphStyle("ct", fontName="Calibri-Bold", fontSize=27, leading=32, textColor=colors.white)
    st_sub = ParagraphStyle("cs", fontName="Calibri", fontSize=13, leading=17, textColor=colors.HexColor("#C9D6F2"))
    st_kicker = ParagraphStyle("ck", fontName="Calibri-Bold", fontSize=10, leading=12,
                               textColor=colors.HexColor("#8FB0F0"))
    out = [Spacer(1, 18 * mm), Paragraph(kicker, st_kicker), Spacer(1, 4 * mm),
           Paragraph(md(title), st_title), Spacer(1, 4 * mm), Paragraph(md(subtitle), st_sub), Spacer(1, 36 * mm)]
    rows = [[Paragraph(f"<b>{md(k)}</b>", S["cell"]), Paragraph(md(v), S["cell"])] for k, v in meta]
    t = Table(rows, colWidths=[42 * mm, None])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.5, CODE_BORDER), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    out += [t]
    if related:
        out += related_box(related, None)  # width filled later via rebuild; use fixed for cover
    return out


def related_box(related, width):
    """Related documents box: relative path (file:) + GitHub https fallback."""
    if width is None:
        width = 174 * mm
    lines = ["**Related documents**"]
    for key in ("pair", "prev", "next", "start_here", "code"):
        item = related.get(key)
        if not item:
            continue
        label, rel, gh = item
        # ReportLab needs a scheme; file: works for local relative PDFs after clone
        file_href = rel if "://" in rel else f"file:{rel}"
        lines.append(f"• **{label}:** [{rel}]({file_href}) — GitHub: {alink(gh, gh)}")
    bg, edge = BOX_COLORS["NOTE"]
    p = Paragraph(md("<br/>".join(lines)), S["box"])
    t = Table([[p]], colWidths=[width])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(bg)),
                           ("LINEBEFORE", (0, 0), (0, -1), 3, colors.HexColor(edge)),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                           ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 8)]))
    return [Spacer(1, 6), t]


def toc_block(entries, width):
    """Clickable TOC with page numbers. entries = [(level, title, page, bookmark)]."""
    st = ParagraphStyle("toc", fontName="Calibri", fontSize=10.2, leading=14, textColor=INK)
    st2 = ParagraphStyle("toc2", fontName="Calibri", fontSize=9.5, leading=13, textColor=MUTED, leftIndent=12)
    rows = []
    for level, title, page, bm in entries:
        style = st if level == 0 else st2
        link = f'<link href="#{bm}" color="{LINK}"><u>{md(title)}</u></link>'
        rows.append([Paragraph(link, style),
                     Paragraph(f'<link href="#{bm}" color="{LINK}">{page}</link>', style)])
    t = Table(rows, colWidths=[width - 18 * mm, 18 * mm])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.4, CODE_BORDER),
                           ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("ALIGN", (1, 0), (1, -1), "RIGHT")]))
    return t


def code_pieces(text, file, width, path):
    lines = text.expandtabs(4).splitlines() or [""]
    longest = max(len(ln) for ln in lines)
    if longest > MAX_CODE_COLS:
        raise ValueError(f"code line too long ({longest}) in {path}, block {file}")
    usable = width - CODE_PAD
    size = min(7.9, usable / (0.55 * max(longest, 1)))
    style = ParagraphStyle("codefit", parent=S["code"], fontSize=size, leading=size * 1.29)
    # One table row per line: ReportLab splits tables between rows, so long files flow across
    # pages without gaps. Short blocks (<= 14 lines) are kept on one page.
    rows = [[Preformatted(ln, style)] for ln in lines]
    lead = style.leading
    heights = [lead] * len(rows)                  # fixed heights keep blank lines visible
    heights[0] += 6
    heights[-1] += 6
    t = Table(rows, colWidths=[width], rowHeights=heights, splitByRow=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CODE_BG),
        ("LINEBEFORE", (0, 0), (0, -1), 2.2, ACCENT),
        ("LINEAFTER", (0, 0), (-1, -1), 0.6, CODE_BORDER),
        ("LINEABOVE", (0, 0), (-1, 0), 0.6, CODE_BORDER),
        ("LINEBELOW", (0, -1), (-1, -1), 0.6, CODE_BORDER),
        ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, 0), 6), ("BOTTOMPADDING", (0, -1), (-1, -1), 6)]))
    label = [Paragraph(md(file), S["file"])] if file else []
    if len(lines) <= 14:
        return [KeepTogether(label + [t]), Spacer(1, 8)]
    # Long block: make sure the label plus a few lines fit, then let the table flow.
    return [CondPageBreak(30 * mm)] + label + [t, Spacer(1, 8)]

# ---------------- terminal windows and screenshots
TERM_BG = colors.HexColor("#1E1F24")
TERM_BAR = colors.HexColor("#3A3D45")


def term_block(text, title, caption, width):
    """Terminal-window look: title bar + dark body; prompt lines ($ ...) highlighted."""
    cols = 118
    size = (width - 16) / (0.55 * cols)
    body_style = ParagraphStyle("termtxt", fontName="Consolas", fontSize=size, leading=size * 1.32,
                                textColor=colors.HexColor("#D7DAE0"))
    cmd_style = ParagraphStyle("termcmd", parent=body_style, textColor=colors.HexColor("#8BE28B"))
    lines = []
    for ln in text.expandtabs(4).splitlines() or [""]:
        while len(ln) > cols:                      # wrap like a terminal does
            lines.append(ln[:cols]); ln = ln[cols:]
        lines.append(ln)
    bar_style = ParagraphStyle("termbar", fontName="Calibri-Bold", fontSize=8, leading=10,
                               textColor=colors.HexColor("#C9CDD6"))
    rows = [[Paragraph('<font color="#FF5F57">●</font> <font color="#FEBC2E">●</font> '
                       f'<font color="#28C840">●</font>&nbsp;&nbsp;&nbsp;{md(title)}', bar_style)]]
    rows += [[Preformatted(ln, cmd_style if ln.startswith("$ ") else body_style)] for ln in lines]
    heights = [16] + [body_style.leading] * len(lines)
    heights[1] += 5
    heights[-1] += 5
    t = Table(rows, colWidths=[width], rowHeights=heights, splitByRow=1, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TERM_BAR), ("BACKGROUND", (0, 1), (-1, -1), TERM_BG),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, 0), 3), ("TOPPADDING", (0, 1), (-1, 1), 5),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 5)]))
    out = [t]
    if caption:
        out.append(Paragraph(md(caption), S["caption"]))
    else:
        out.append(Spacer(1, 8))
    if len(lines) <= 30:
        return [KeepTogether(out)]
    return [CondPageBreak(40 * mm)] + out


def _trimmed(png, crop=None):
    """Crop trailing white space below the page content; returns the path of the cropped copy."""
    from PIL import Image as PILImage, ImageChops
    out = png[:-4] + (f".{crop[0]}-{crop[1]}" if crop else "") + ".trim.png"
    with PILImage.open(png) as im:
        rgb = im.convert("RGB")
        if crop:
            rgb = rgb.crop((0, crop[0], rgb.size[0], min(crop[1], rgb.size[1])))
            rgb.save(out)
            return out
        bg = PILImage.new("RGB", rgb.size, (255, 255, 255))
        box = ImageChops.difference(rgb, bg).getbbox()
        if box:
            bottom = min(rgb.size[1], box[3] + 24)
            rgb = rgb.crop((0, 0, rgb.size[0], max(bottom, 120)))
        rgb.save(out)
    return out


def shot_block(png, caption, max_w, max_h, url=None, crop=None):
    from reportlab.platypus import Image as RLImage
    from PIL import Image as PILImage
    png = _trimmed(png, crop)
    with PILImage.open(png) as im:
        w, h = im.size
    scale = min(max_w / w, max_h / h)
    img = RLImage(png, width=w * scale, height=h * scale)
    bar_style = ParagraphStyle("urlbar", fontName="Calibri", fontSize=8, leading=10, textColor=colors.HexColor("#3C4043"))
    rows = []
    if url:
        rows.append([Paragraph('<font color="#9AA0A6">&#8592;&nbsp;&#8594;&nbsp;&#8635;</font>&nbsp;&nbsp;'
                               f'<font backColor="#FFFFFF">&nbsp;{md(url)}&nbsp;</font>', bar_style)])
    rows.append([img])
    frame = Table(rows, colWidths=[w * scale + 2])
    st = [("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#9AA6BD")),
          ("LEFTPADDING", (0, 0), (-1, -1), 1), ("RIGHTPADDING", (0, 0), (-1, -1), 1),
          ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]
    if url:
        st += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EAED")),
               ("LEFTPADDING", (0, 0), (-1, 0), 6), ("TOPPADDING", (0, 0), (-1, 0), 3),
               ("BOTTOMPADDING", (0, 0), (-1, 0), 3), ("LINEBELOW", (0, 0), (-1, 0), 0.5, colors.HexColor("#C4C7CC"))]
    frame.setStyle(TableStyle(st))
    frame.hAlign = "LEFT"
    items = [frame, Paragraph(md(caption), S["caption"]) if caption else Spacer(1, 8)]
    return [KeepTogether(items)]


# ---------------- diagrams
SKIPPED_LABELS = []


def _wrap(text, font, size, max_w):
    words, lines, cur = text.split(" "), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if pdfmetrics.stringWidth(trial, font, size) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def _layout_label(label, max_w, max_h):
    """Word-wrap each label line (first line bold) at the largest size that fits the box."""
    size = 8.6
    while True:
        laid = []
        for i, part in enumerate(label.split("\n")):
            bold = i == 0
            font = "Calibri-Bold" if bold else "Calibri"
            s = size if bold else max(size - 0.6, 6)
            laid += [(ln, bold) for ln in _wrap(part, font, s, max_w)]
        widest = max(pdfmetrics.stringWidth(ln, "Calibri-Bold" if b else "Calibri", size if b else size - 0.6)
                     for ln, b in laid)
        if (len(laid) * (size + 2) <= max_h and widest <= max_w) or size <= 6.2:
            return laid, size
        size -= 0.2


def _arrow(d, x1, y1, x2, y2, color, dashed=False, label=None):
    ln = Line(x1, y1, x2, y2, strokeColor=color, strokeWidth=1.1)
    if dashed:
        ln.strokeDashArray = [3, 2]
    d.add(ln)
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    L, Wd = 6.5, 3.2
    bx, by = x2 - L * math.cos(ang), y2 - L * math.sin(ang)
    px, py = -math.sin(ang) * Wd, math.cos(ang) * Wd
    d.add(Polygon([x2, y2, bx + px, by + py, bx - px, by - py], fillColor=color, strokeColor=color, strokeWidth=0.5))
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        parts = label.split("\n")
        fs = 7.2
        wmax = max(pdfmetrics.stringWidth(p, "Calibri", fs) for p in parts)
        h = len(parts) * (fs + 1.2)
        seg = math.hypot(x2 - x1, y2 - y1)
        # a label must fit inside the gap between the boxes, otherwise it would cover box text
        need = (wmax if abs(x2 - x1) >= abs(y2 - y1) else h) + 14
        if seg < need:
            SKIPPED_LABELS.append(label.replace("\n", " "))
            return
        d.add(Rect(mx - wmax / 2 - 2, my - h / 2 - 1, wmax + 4, h + 1.5, fillColor=colors.white,
                   strokeColor=None))
        for i, ptxt in enumerate(parts):
            d.add(String(mx, my + h / 2 - (i + 1) * (fs + 1.2) + 2.2, ptxt, fontName="Calibri", fontSize=fs,
                         fillColor=MUTED, textAnchor="middle"))


def build_diagram(width, nodes, edges, groups, cols, rows, height_mm):
    H = height_mm * mm
    d = Drawing(width, H)
    cw, ch = width / cols, H / rows
    padx, pady = max(6, cw * 0.11), max(6, ch * 0.17)          # wide gaps keep arrows between neighbours visible
    rects = {}
    # containers first
    for label, c0, r0, c1, r1 in groups:
        x = c0 * cw + 1.5
        y_top = H - r0 * ch - 1
        w = (c1 - c0 + 1) * cw - 3
        h = (r1 - r0 + 1) * ch - 2
        g = Rect(x, y_top - h, w, h, rx=5, ry=5, fillColor=colors.HexColor("#FAFBFD"),
                 strokeColor=colors.HexColor("#9AA6BD"), strokeWidth=0.8)
        g.strokeDashArray = [4, 2.5]
        d.add(g)
        d.add(String(x + 5, y_top - 9, label, fontName="Calibri-Bold", fontSize=7.6, fillColor=MUTED))
    for nd in nodes:
        nid, label, c, r = nd[:4]
        cs = nd[4] if len(nd) > 4 else 1
        rs = nd[5] if len(nd) > 5 else 1
        kind = nd[6] if len(nd) > 6 else "box"
        x = c * cw + padx
        w = cs * cw - 2 * padx
        top = H - r * ch - pady - (7 if any(g[1] <= c <= g[3] and g[2] <= r <= g[4] for g in groups) else 0)
        h = rs * ch - 2 * pady - (7 if any(g[1] <= c <= g[3] and g[2] <= r <= g[4] for g in groups) else 0)
        y = top - h
        fill, stroke, txt = NODE_STYLE[kind]
        d.add(Rect(x, y, w, h, rx=4, ry=4, fillColor=colors.HexColor(fill), strokeColor=colors.HexColor(stroke),
                   strokeWidth=1.1 if kind != "muted" else 0.8))
        if kind == "store":   # database-ish: double top line
            d.add(Line(x + 3, top - 4, x + w - 3, top - 4, strokeColor=colors.HexColor(stroke), strokeWidth=0.6))
        laid, fs = _layout_label(label, w - 8, h - 6)
        lead = fs + 2
        total = len(laid) * lead
        ytxt = y + h / 2 + total / 2 - fs + 1
        for i, (ln, bold) in enumerate(laid):
            d.add(String(x + w / 2, ytxt - i * lead, ln, fontName="Calibri-Bold" if bold else "Calibri",
                         fontSize=fs if bold else max(fs - 0.6, 6), fillColor=colors.HexColor(txt),
                         textAnchor="middle"))
        rects[nid] = (x, y, w, h)
    for e in edges:
        a, b = e[0], e[1]
        label = e[2] if len(e) > 2 else None
        style = e[3] if len(e) > 3 else "solid"
        ax, ay, aw, ah = rects[a]
        bx, by, bw, bh = rects[b]
        acx, acy, bcx, bcy = ax + aw / 2, ay + ah / 2, bx + bw / 2, by + bh / 2
        dx, dy = bcx - acx, bcy - acy
        horizontal_gap = (bx - (ax + aw)) if dx > 0 else (ax - (bx + bw))
        vertical_gap = (ay - (by + bh)) if dy < 0 else (by - (ay + ah))
        if horizontal_gap > 4 and (vertical_gap < 4 or abs(dx) >= abs(dy)):
            y_shared = (max(ay, by) + min(ay + ah, by + bh)) / 2
            y1 = y2 = y_shared if max(ay, by) < min(ay + ah, by + bh) else None
            if dx > 0:
                x1, x2 = ax + aw, bx
            else:
                x1, x2 = ax, bx + bw
            if y1 is None:
                y1, y2 = acy, bcy
        else:
            x_shared_ok = max(ax, bx) < min(ax + aw, bx + bw)
            xs = (max(ax, bx) + min(ax + aw, bx + bw)) / 2 if x_shared_ok else None
            if dy < 0:
                y1, y2 = ay, by + bh
            else:
                y1, y2 = ay + ah, by
            x1, x2 = (xs, xs) if xs is not None else (acx, bcx)
        color = colors.HexColor("#C0392B") if style == "fail" else colors.HexColor("#3A4A6B")
        _arrow(d, x1, y1, x2, y2, color, dashed=style in ("dashed", "fail"), label=label)
    return d


def _back_link():
    p = Paragraph(f'<link href="#toc" color="{LINK}"><u>↑ Back to contents</u></link>', S["caption"])
    return p


def _build_story(doc, path, kicker, title, subtitle, meta, blocks, related, toc_entries, toc=True):
    story = cover(kicker, title, subtitle, meta, related=None)
    if related:
        story += related_box(related, doc.width)
    # TOC heading is an anchor for footer / back links
    toc_title = Paragraph("<b>Contents</b>", S["h3"])
    toc_title._toc_anchor = True
    if toc:
        story += [Spacer(1, 6 * mm), toc_title, Spacer(1, 2)]
        if toc_entries:
            story.append(toc_block(toc_entries, doc.width))
        else:
            # Pass 1 placeholder: plain titles (no links) so bookmarks can be collected
            st = ParagraphStyle("tocstub", fontName="Calibri", fontSize=10.2, leading=14, textColor=INK)
            stub_rows = [[Paragraph(md(("&nbsp;&nbsp;" if b[0] == "h2" else "") + b[1]), st)]
                         for b in blocks if b[0] in ("h1", "h2")]
            stub_t = Table(stub_rows, colWidths=[doc.width])
            stub_t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.4, CODE_BORDER),
                                        ("TOPPADDING", (0, 0), (-1, -1), 2),
                                        ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
            story.append(stub_t)
    story += [NextPageTemplate("body"), PageBreak()]
    pending = []

    def emit(flowables):
        nonlocal pending
        if not flowables:
            return
        if isinstance(flowables[0], CondPageBreak):
            story.append(CondPageBreak((45 if pending else 30) * mm))
            flowables = flowables[1:]
            if pending and flowables and isinstance(flowables[0], Paragraph):
                story.append(KeepTogether(pending + [flowables[0]]))
                story.extend(flowables[1:])
                pending = []
                return
        if pending:
            first = flowables[0]
            first_items = list(first._content) if isinstance(first, KeepTogether) else [first]
            story.append(KeepTogether(pending + first_items))
            story.extend(flowables[1:])
            pending = []
        else:
            story.extend(flowables)

    h1_count = 0
    bm_seq = 0
    for b in blocks:
        kind = b[0]
        if kind == "h1":
            if h1_count >= 1:
                emit([_back_link(), Spacer(1, 4)])
            h1_count += 1
            if h1_count > 1:
                story.append(CondPageBreak(70 * mm))
            bm_seq += 1
            p = Paragraph(md(b[1]), S["h1"])
            p._bookmark = (b[1], 0)
            p._bm_name = f"h1_{bm_seq}"
            rule = Table([[""]], colWidths=[doc.width], rowHeights=[1.2])
            rule.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), ACCENT)]))
            pending += [p, rule, Spacer(1, 4)]
        elif kind in ("h2", "h3"):
            p = Paragraph(md(b[1]), S[kind])
            if kind == "h2":
                bm_seq += 1
                p._bookmark = (b[1], 1)
                p._bm_name = f"h2_{bm_seq}"
            if not pending:
                story.append(CondPageBreak(35 * mm))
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
        elif kind == "diagram":
            _, nodes, edges, groups, cols, rows, height, caption = b
            dr = build_diagram(doc.width, nodes, edges, groups, cols, rows, height)
            frame = Table([[dr]], colWidths=[doc.width])
            frame.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.5, CODE_BORDER),
                                       ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                                       ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
            items = [frame]
            if caption:
                items.append(Paragraph(md(caption), S["caption"]))
            else:
                items.append(Spacer(1, 8))
            emit([KeepTogether(items)])
        elif kind == "term":
            _, text, title_t, caption = b
            emit(term_block(text, title_t, caption, doc.width))
        elif kind == "shot":
            _, png, caption, frac, url, crop = b
            if not os.path.isfile(png):
                emit([Paragraph(md(f"WATCH OUT: missing screenshot `{os.path.basename(png)}` "
                                   f"({caption or ''})"), S["body"])])
            else:
                emit(shot_block(png, caption, doc.width * frac, doc.height * 0.78, url, crop))
        elif kind == "pagebreak":
            story.append(PageBreak())
        elif kind == "related":
            emit(related_box(b[1], doc.width))
        elif kind == "back":
            emit([_back_link()])
        else:
            raise ValueError(kind)
    if h1_count:
        emit([_back_link()])
    return story


def build(path, kicker, title, subtitle, meta, blocks, header_right, footer_left, toc=True, related=None):
    """Two-pass build: collect TOC page numbers + total pages, then write the final PDF."""
    import tempfile
    # Pass 1
    tmp = path + ".pass1.pdf"
    doc1 = GuideDoc(tmp, title, header_right, footer_left)
    story1 = _build_story(doc1, path, kicker, title, subtitle, meta, blocks, related, toc_entries=None, toc=toc)
    doc1.build(story1)
    entries = list(doc1.toc_entries)
    total = doc1.page
    try:
        os.remove(tmp)
    except OSError:
        pass
    # Pass 2
    doc2 = GuideDoc(path, title, header_right, footer_left, total_pages=total)
    story2 = _build_story(doc2, path, kicker, title, subtitle, meta, blocks, related, toc_entries=entries, toc=toc)
    doc2.build(story2)
    return doc2.page
