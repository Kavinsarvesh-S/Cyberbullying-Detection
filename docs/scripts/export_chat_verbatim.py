import json
import os
import re
import datetime
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


TRANSCRIPT_PATH = (
    r"C:\Users\KAVIN\.gemini\antigravity\brain\6c759327-f467-436e-a129-499818b65f71"
    r"\.system_generated\logs\transcript_full.jsonl"
)
OUTPUT_PATH = os.path.join(
    os.getcwd(), "docs", "Cyberbullying_Detection_Whole_Chat_Verbatim.docx"
)

PRIMARY = RGBColor(30, 58, 138)
SECONDARY = RGBColor(71, 85, 105)
TEXT_DARK = RGBColor(15, 23, 42)
BORDER_COLOR = RGBColor(203, 213, 225)
USER_BG = "EFF6FF"
CODE_BG = "F1F5F9"


def set_cell_background(cell, fill_hex):
    tcPr = cell._element.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)


def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
    tcPr = cell._element.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_formatted_runs(p, text, base_size=10.5, base_color=TEXT_DARK, base_italic=False):
    """Render inline markdown (**bold**, *italic*, `code`, [label](url)) verbatim without dropping characters."""
    # Clean markdown link syntax [text](file:///...) -> text (keep exact visible wording)
    # Actually keep verbatim or clean file:// links nicely:
    pattern = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)")
    pos = 0
    for m in pattern.finditer(text):
        if m.start() > pos:
            r = p.add_run(text[pos:m.start()])
            r.font.name = "Calibri"
            r.font.size = Pt(base_size)
            r.font.color.rgb = base_color
            r.font.italic = base_italic
        tok = m.group(0)
        if tok.startswith("**") and tok.endswith("**"):
            r = p.add_run(tok[2:-2])
            r.font.name = "Calibri"
            r.font.size = Pt(base_size)
            r.font.bold = True
            r.font.color.rgb = base_color
            r.font.italic = base_italic
        elif tok.startswith("`") and tok.endswith("`"):
            r = p.add_run(tok[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(max(9.0, base_size - 0.5))
            r.font.color.rgb = RGBColor(15, 23, 42)
        elif tok.startswith("*") and tok.endswith("*"):
            r = p.add_run(tok[1:-1])
            r.font.name = "Calibri"
            r.font.size = Pt(base_size)
            r.font.italic = True
            r.font.color.rgb = base_color
        pos = m.end()
    if pos < len(text):
        r = p.add_run(text[pos:])
        r.font.name = "Calibri"
        r.font.size = Pt(base_size)
        r.font.color.rgb = base_color
        r.font.italic = base_italic


def render_markdown_block(doc, md_text):
    lines = md_text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Horizontal rule
        if stripped in ("---", "***", "___"):
            p_hr = doc.add_paragraph()
            p_hr.paragraph_format.space_before = Pt(4)
            p_hr.paragraph_format.space_after = Pt(4)
            r_hr = p_hr.add_run("―" * 50)
            r_hr.font.color.rgb = BORDER_COLOR
            r_hr.font.size = Pt(8)
            i += 1
            continue

        # Markdown table
        if stripped.startswith("|") and i + 1 < len(lines) and "|" in lines[i + 1] and set(lines[i + 1].strip()) <= set("|-: "):
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            rows_parsed = []
            for idx_tl, tl in enumerate(table_lines):
                if idx_tl == 1 and set(tl) <= set("|-: "):
                    continue
                cells = [c.strip() for c in tl.strip("|").split("|")]
                rows_parsed.append(cells)
            if rows_parsed:
                num_cols = max(len(r) for r in rows_parsed)
                tbl = doc.add_table(rows=len(rows_parsed), cols=num_cols)
                tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
                tbl.autofit = True
                for r_idx, row_vals in enumerate(rows_parsed):
                    for c_idx in range(num_cols):
                        val = row_vals[c_idx] if c_idx < len(row_vals) else ""
                        cell = tbl.cell(r_idx, c_idx)
                        set_cell_margins(cell, top=70, bottom=70, left=100, right=100)
                        cp = cell.paragraphs[0]
                        cp.paragraph_format.space_before = Pt(0)
                        cp.paragraph_format.space_after = Pt(0)
                        if r_idx == 0:
                            set_cell_background(cell, "1E3A8A")
                            add_formatted_runs(cp, val, base_size=9.5, base_color=RGBColor(255, 255, 255))
                            for run in cp.runs:
                                run.font.bold = True
                        else:
                            set_cell_background(cell, "F8FAFC" if r_idx % 2 == 1 else "FFFFFF")
                            add_formatted_runs(cp, val, base_size=9.5, base_color=TEXT_DARK)
                doc.add_paragraph()
            continue

        # Display math block $$...$$
        if stripped.startswith("$$"):
            math_lines = [stripped]
            if not (stripped.endswith("$$") and len(stripped) > 2):
                i += 1
                while i < len(lines):
                    math_lines.append(lines[i].strip())
                    if lines[i].strip().endswith("$$"):
                        break
                    i += 1
            p_m = doc.add_paragraph()
            p_m.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_m.paragraph_format.space_before = Pt(4)
            p_m.paragraph_format.space_after = Pt(4)
            r_m = p_m.add_run("\n".join(math_lines))
            r_m.font.name = "Consolas"
            r_m.font.size = Pt(10)
            r_m.font.color.rgb = PRIMARY
            i += 1
            continue

        # Headings
        hm = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if hm:
            level = len(hm.group(1))
            htext = hm.group(2)
            p_h = doc.add_paragraph()
            p_h.paragraph_format.space_before = Pt(8 if level <= 2 else 6)
            p_h.paragraph_format.space_after = Pt(3)
            p_h.paragraph_format.keep_with_next = True
            size = {1: 14, 2: 13, 3: 11.5, 4: 11}.get(level, 11)
            add_formatted_runs(p_h, htext, base_size=size, base_color=PRIMARY)
            for run in p_h.runs:
                run.font.bold = True
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            qtext = stripped.lstrip(">").strip()
            p_q = doc.add_paragraph()
            p_q.paragraph_format.left_indent = Inches(0.25)
            p_q.paragraph_format.space_after = Pt(4)
            add_formatted_runs(p_q, qtext, base_size=10.5, base_color=SECONDARY, base_italic=True)
            i += 1
            continue

        # Bullet / numbered list
        bm = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", line)
        if bm:
            indent_spaces = len(bm.group(1))
            marker = bm.group(2)
            btext = bm.group(3)
            p_b = doc.add_paragraph(style="List Bullet" if marker in ("-", "*") else "List Number")
            if indent_spaces >= 2:
                p_b.paragraph_format.left_indent = Inches(0.5)
            p_b.paragraph_format.space_after = Pt(2)
            p_b.paragraph_format.line_spacing = 1.15
            add_formatted_runs(p_b, btext, base_size=10.5, base_color=TEXT_DARK)
            i += 1
            continue

        # Normal paragraph
        p_n = doc.add_paragraph()
        p_n.paragraph_format.space_after = Pt(4)
        p_n.paragraph_format.line_spacing = 1.15
        add_formatted_runs(p_n, stripped, base_size=10.5, base_color=TEXT_DARK)
        i += 1


def extract_user_text(raw_content):
    m = re.search(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", raw_content, re.DOTALL)
    text = m.group(1).strip() if m else raw_content.strip()
    if "==Start of PDF==" in raw_content:
        text += "\n[Attached PDF: Talpur & O'Sullivan (2020) - Cyberbullying severity detection: A machine learning approach (PLOS ONE)]"
    return text


def main():
    with open(TRANSCRIPT_PATH, "r", encoding="utf-8") as f:
        entries = [json.loads(line) for line in f if line.strip()]

    # Filter to verbatim USER_INPUT and PLANNER_RESPONSE (excluding the current "export whole chat no editing" request)
    messages = []
    for entry in entries:
        etype = entry.get("type")
        content = entry.get("content", "")
        if not content:
            continue
        if etype == "USER_INPUT":
            user_txt = extract_user_text(content)
            messages.append(("user", user_txt))
        elif etype == "PLANNER_RESPONSE":
            messages.append(("assistant", content))

    # Drop the trailing user prompt ("export whole chat no editing") if it's the very last item
    if messages and messages[-1][0] == "user" and "export whole chat" in messages[-1][1].lower():
        messages.pop()

    doc = docx.Document()
    for section in doc.sections:
        section.top_margin = Inches(0.9)
        section.bottom_margin = Inches(0.9)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = p_title.add_run("Cyberbullying Detection — Complete Verbatim Chat Export")
    r_title.font.name = "Calibri"
    r_title.font.size = Pt(20)
    r_title.font.bold = True
    r_title.font.color.rgb = PRIMARY

    p_date = doc.add_paragraph()
    p_date.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_date = p_date.add_run(f"Exported unedited on {datetime.datetime.now().strftime('%B %d, %Y at %I:%M %p')}")
    r_date.font.name = "Calibri"
    r_date.font.size = Pt(10)
    r_date.font.italic = True
    r_date.font.color.rgb = SECONDARY

    doc.add_paragraph()

    prompt_num = 0
    for role, text in messages:
        if role == "user":
            prompt_num += 1
            tbl = doc.add_table(rows=1, cols=1)
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            tbl.autofit = False
            cell = tbl.cell(0, 0)
            cell.width = Inches(6.7)
            set_cell_background(cell, USER_BG)
            set_cell_margins(cell, top=120, bottom=120, left=160, right=160)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            r_lbl = p.add_run(f"User #{prompt_num}: ")
            r_lbl.font.name = "Calibri"
            r_lbl.font.bold = True
            r_lbl.font.size = Pt(11)
            r_lbl.font.color.rgb = PRIMARY

            r_u = p.add_run(text)
            r_u.font.name = "Calibri"
            r_u.font.size = Pt(11)
            r_u.font.color.rgb = TEXT_DARK
            doc.add_paragraph()
        else:
            p_lbl = doc.add_paragraph()
            p_lbl.paragraph_format.space_before = Pt(2)
            p_lbl.paragraph_format.space_after = Pt(4)
            p_lbl.paragraph_format.keep_with_next = True
            r_a = p_lbl.add_run("Assistant:")
            r_a.font.name = "Calibri"
            r_a.font.bold = True
            r_a.font.size = Pt(11)
            r_a.font.color.rgb = SECONDARY

            render_markdown_block(doc, text)

            p_sep = doc.add_paragraph()
            p_sep.paragraph_format.space_before = Pt(4)
            p_sep.paragraph_format.space_after = Pt(8)
            r_sep = p_sep.add_run("―" * 58)
            r_sep.font.color.rgb = BORDER_COLOR
            r_sep.font.size = Pt(9)

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    doc.save(OUTPUT_PATH)
    print(f"Exported {len(messages)} messages verbatim to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
