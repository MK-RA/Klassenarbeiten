import re, sys
from odf.opendocument import OpenDocumentText
from odf.style import (Style, TextProperties, ParagraphProperties,
                       PageLayout, PageLayoutProperties, MasterPage, Header, Footer,
                       TableCellProperties)
from odf.text import H, P, Span
from odf.table import Table, TableColumn, TableRow, TableCell
from odf.draw import Frame, Image

LOGO = "/workspace/logo_vorlage.png"
FONT = "Calibri"

BOLD_RE = re.compile(r'\*\*(.+?)\*\*')
ITALIC_RE = re.compile(r'(?<!\*)\*([^*]+)\*(?!\*)')
CODE_RE = re.compile(r'`([^`]+)`')

def make_doc():
    doc = OpenDocumentText()
    # Seitenlayout gemäß Vorlage: A4, oben/links/rechts 2,5 cm, unten 2,0 cm
    pl = PageLayout(name="CIPageLayout")
    pl.addElement(PageLayoutProperties(pagewidth="21cm", pageheight="29.7cm",
                                       margintop="2.5cm", marginbottom="2.0cm",
                                       marginleft="2.5cm", marginright="2.5cm"))
    doc.automaticstyles.addElement(pl)
    mp = MasterPage(name="Standard", pagelayoutname=pl)
    hdr = Header()
    fr = Frame(width="5.67cm", height="2.89cm", anchortype="paragraph",
               x="0cm", y="0cm", zindex="0")
    href = doc.addPicture(LOGO)
    fr.addElement(Image(href=href))
    hp = P()
    hp.addElement(fr)
    hdr.addElement(hp)
    mp.addElement(hdr)
    mp.addElement(Footer())
    doc.masterstyles.addElement(mp)

    def add_style(name, family="paragraph", **kw):
        s = Style(name=name, family=family)
        if "textprops" in kw: s.addElement(kw["textprops"])
        if "paraprops" in kw: s.addElement(kw["paraprops"])
        doc.styles.addElement(s)
        return s

    h1 = add_style("KAH1", textprops=TextProperties(fontfamily=FONT, fontsize="16pt", fontweight="bold", color="000000"),
                   paraprops=ParagraphProperties(margintop="0.2cm", marginbottom="0.3cm", lineheight="150%"))
    h2 = add_style("KAH2", textprops=TextProperties(fontfamily=FONT, fontsize="12pt", fontweight="bold", color="000000"),
                   paraprops=ParagraphProperties(margintop="0.4cm", marginbottom="0.2cm", lineheight="150%"))
    h3 = add_style("KAH3", textprops=TextProperties(fontfamily=FONT, fontsize="11pt", fontweight="bold", color="000000"),
                   paraprops=ParagraphProperties(margintop="0.3cm", marginbottom="0.15cm", lineheight="150%"))
    para = add_style("KAPara", textprops=TextProperties(fontfamily=FONT, fontsize="11pt"),
                     paraprops=ParagraphProperties(lineheight="150%"))
    quote = add_style("KAQuote", textprops=TextProperties(fontfamily=FONT, fontsize="11pt", fontstyle="italic"),
                      paraprops=ParagraphProperties(marginleft="0.8cm", marginright="0.4cm", lineheight="150%",
                                                    borderleft="0.05cm solid #666666", paddingleft="0.3cm"))
    quoteb = add_style("KAQuoteBold", textprops=TextProperties(fontfamily=FONT, fontsize="11pt", fontweight="bold"),
                       paraprops=ParagraphProperties(marginleft="0.8cm", marginright="0.4cm", lineheight="150%",
                                                     borderleft="0.05cm solid #666666", paddingleft="0.3cm"))
    listp = add_style("KAList", textprops=TextProperties(fontfamily=FONT, fontsize="11pt"),
                      paraprops=ParagraphProperties(marginleft="0.8cm", lineheight="150%"))
    listnum = add_style("KAListNum", textprops=TextProperties(fontfamily=FONT, fontsize="11pt"),
                        paraprops=ParagraphProperties(marginleft="1.0cm", lineheight="150%"))
    cellb = Style(name="KACellBold", family="table-cell")
    cellb.addElement(TableCellProperties(border="0.02cm solid #333333", padding="0.08cm",
                                         backgroundcolor="#e6e6e6"))
    doc.automaticstyles.addElement(cellb)
    cell = Style(name="KACell", family="table-cell")
    cell.addElement(TableCellProperties(border="0.02cm solid #333333", padding="0.08cm"))
    doc.automaticstyles.addElement(cell)
    bspan = Style(name="KABold", family="text")
    bspan.addElement(TextProperties(fontfamily=FONT, fontweight="bold"))
    doc.styles.addElement(bspan)
    ispan = Style(name="KAItalic", family="text")
    ispan.addElement(TextProperties(fontfamily=FONT, fontstyle="italic"))
    doc.styles.addElement(ispan)
    return doc, dict(h1=h1, h2=h2, h3=h3, para=para, quote=quote, quoteb=quoteb,
                     listp=listp, listnum=listnum, cellb=cellb, cell=cell)

def emit_text(doc, stylename, parent, text):
    text = CODE_RE.sub(r'\1', text)
    parts = []
    idx = 0
    pattern = re.compile(r'\*\*(.+?)\*\*|(?<!\*)\*([^*]+)\*(?!\*)')
    for m in pattern.finditer(text):
        if m.start() > idx:
            parts.append(("n", text[idx:m.start()]))
        if m.group(1) is not None:
            parts.append(("b", m.group(1)))
        else:
            parts.append(("i", m.group(2)))
        idx = m.end()
    if idx < len(text):
        parts.append(("n", text[idx:]))
    if not parts:
        parts = [("n", "")]
    for kind, chunk in parts:
        if kind == "n":
            parent.addElement(P(stylename=stylename, text=chunk))
        else:
            p = P(stylename=stylename)
            p.addElement(Span(stylename="KABold" if kind == "b" else "KAItalic", text=chunk))
            parent.addElement(p)

def convert(md_path, out_path):
    doc, st = make_doc()
    lines = open(md_path, encoding="utf-8").read().splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1; continue
        if stripped == "---":
            i += 1; continue
        if stripped.startswith("### "):
            doc.text.addElement(H(outlinelevel=3, stylename=st["h3"], text=CODE_RE.sub(r'\1', stripped[4:])))
            i += 1; continue
        if stripped.startswith("## "):
            doc.text.addElement(H(outlinelevel=2, stylename=st["h2"], text=CODE_RE.sub(r'\1', stripped[3:])))
            i += 1; continue
        if stripped.startswith("# "):
            doc.text.addElement(H(outlinelevel=1, stylename=st["h1"], text=CODE_RE.sub(r'\1', stripped[2:])))
            i += 1; continue
        if stripped.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                row = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r':?-{2,}:?', c) for c in row):
                    rows.append(row)
                i += 1
            ncols = max(len(r) for r in rows)
            table = Table(name=f"Tabelle{i}")
            for _ in range(ncols):
                table.addElement(TableColumn())
            for ri, row in enumerate(rows):
                tr = TableRow()
                table.addElement(tr)
                for ci in range(ncols):
                    txt = row[ci] if ci < len(row) else ""
                    tc = TableCell(stylename=st["cellb"] if ri == 0 else st["cell"], valuetype="string")
                    emit_text(doc, "KAPara", tc, txt)
                    tr.addElement(tc)
            doc.text.addElement(table)
            doc.text.addElement(P(stylename=st["para"], text=""))
            continue
        if stripped.startswith(">"):
            block = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                block.append(lines[i].strip().lstrip(">").strip())
                i += 1
            for bl in block:
                if not bl:
                    continue
                emit_text(doc, st["quoteb"] if bl.startswith("**") else st["quote"], doc.text, bl)
            continue
        if stripped.startswith("- "):
            emit_text(doc, st["listp"], doc.text, "•  " + stripped[2:])
            i += 1; continue
        m = re.match(r'^(\d+)\.\s+(.*)$', stripped)
        if m:
            emit_text(doc, st["listnum"], doc.text, f"{m.group(1)}.  {m.group(2)}")
            i += 1; continue
        emit_text(doc, st["para"], doc.text, stripped)
        i += 1
    doc.save(out_path)
    print("saved", out_path)

if __name__ == "__main__":
    convert(sys.argv[1], sys.argv[2])
