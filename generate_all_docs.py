from docx import Document
from pptx import Presentation
from fpdf import FPDF
import course_content as cc

# 1. Build PowerPoint (.pptx)
prs = Presentation()
s0 = prs.slides.add_slide(prs.slide_layouts[0])
s0.shapes.title.text = cc.TITLE
s0.placeholders[1].text = cc.SUBTITLE

for m in cc.MODULES:
    s = prs.slides.add_slide(prs.slide_layouts[1])
    s.shapes.title.text = m["name"]
    tf = s.placeholders[1].text_frame
    tf.text = "\n".join(f"- {b}" for b in m["bullets"])
    tf.add_paragraph().text = f"\nCode:\n{m['code']}"
    tf.add_paragraph().text = f"\n{m['exercise']}\n{m['answer']}"
prs.save("Bare_Metal_AI_Course_Deck.pptx")

# 2. Build Word Manual (.docx)
doc = Document()
doc.add_heading(cc.TITLE, 0)
doc.add_paragraph(cc.SUBTITLE)
for m in cc.MODULES:
    doc.add_heading(m["name"], 1)
    for b in m["bullets"]:
        doc.add_paragraph(b, style="List Bullet")
    doc.add_paragraph(m["code"], style="Intense Quote")
    doc.add_paragraph(m["exercise"]).bold = True
    doc.add_paragraph(m["answer"])
doc.save("Bare_Metal_AI_Training_Manual.docx")

# 3. Build PDF Manual (.pdf)
pdf = FPDF()
pdf.set_auto_page_break(auto=True, margin=15)
pdf.add_page()
pdf.set_font("Helvetica", "B", 15)
pdf.multi_cell(0, 8, cc.TITLE)
pdf.set_font("Helvetica", "I", 10)
pdf.multi_cell(0, 6, cc.SUBTITLE + "\n")

for m in cc.MODULES:
    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 12)
    pdf.multi_cell(0, 7, m["name"])
    pdf.set_font("Helvetica", "", 10)
    for b in m["bullets"]:
        pdf.multi_cell(0, 5, f"  * {b}")
    pdf.set_font("Courier", "", 9)
    pdf.multi_cell(0, 5, m["code"])
    pdf.set_font("Helvetica", "B", 10)
    pdf.multi_cell(0, 5, m["exercise"])
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 5, m["answer"])
pdf.output("Bare_Metal_AI_Training_Manual.pdf")

print("SUCCESS! Created .pptx, .docx, and .pdf in C:\\bare-metal-ai")
