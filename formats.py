from pathlib import Path
from writer import chapters,stamp,write
from html import escape
import re,os

def source(path):
    f=Path(path)
    if f.suffix.lower()=='.pdf':
        from pypdf import PdfReader
        with f.open('rb') as stream:
            s='\n'.join(page.extract_text() or '' for page in PdfReader(stream).pages)
    elif f.suffix.lower()=='.docx':
        import docx
        d=docx.Document(f)
        s='\n'.join(p.text for p in d.paragraphs)+'\n'+'\n'.join(' | '.join(c.text for c in r.cells) for t in d.tables for r in t.rows)
    else:s=f.read_text(encoding='utf-8-sig')
    if len(s.strip())<15:raise ValueError('No readable text. Scan-only PDFs require OCR first.')
    return s.strip()

def export(p,b):
    import docx
    from docx.shared import Pt
    from reportlab.pdfbase import pdfmetrics as fm
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate,Paragraph,PageBreak,Spacer
    root=p/'Exports'/stamp()
    root.mkdir()
    doc=docx.Document()
    doc.styles['Normal'].font.name='Georgia'
    doc.styles['Normal'].font.size=Pt(11.5)
    doc.add_heading(b['title'],0)
    doc.add_paragraph(b['author'])
    doc.add_paragraph('Working draft')
    for font,file in [('Body3','georgia'),('Head3','georgiab')]:
        if font not in fm.getRegisteredFontNames():fm.registerFont(TTFont(font,'C:/Windows/Fonts/'+file+'.ttf'))
    title=ParagraphStyle('title',fontName='Head3',fontSize=23,leading=30,spaceAfter=18,textColor='#47278a')
    body=ParagraphStyle('body',fontName='Body3',fontSize=11.5,leading=17,spaceAfter=8,allowOrphans=0,allowWidows=0)
    items=[Spacer(1,95),Paragraph(escape(b['title']),title),Paragraph(escape(b['author']),body),Paragraph('Working draft',body)]
    for i,t,v in chapters(b):
        h=f'{i}. {t}'
        doc.add_page_break();doc.add_heading(h,1)
        items.extend([PageBreak(),Paragraph(escape(h),title)])
        for a in re.split(r'\n\s*\n',v):
            a=re.sub(r'[\x00-\x08\x0b-\x1f]','',a)
            doc.add_paragraph(a);items.append(Paragraph(escape(a).replace('\n','<br/>'),body))
    doc.save(root/'Draft.docx')
    def page(c,d):
        c.setTitle(b['title']);c.setAuthor(b['author'])
        c.setFont('Body3',9);c.drawCentredString(216,23,str(d.page))
    SimpleDocTemplate(str(root/'Draft.pdf'),pagesize=(432,648),leftMargin=44,rightMargin=44,topMargin=44,bottomMargin=46).build(items,onLaterPages=page)
    write(root/'Review.md',(p/'Review.md').read_text(encoding='utf8'))
    return root
