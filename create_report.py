from pathlib import Path
import re
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, KeepTogether

ROOT = Path(__file__).parent
source = (ROOT / 'RAPPORT.md').read_text(encoding='utf-8')
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='ReportTitle', parent=styles['Title'], fontName='Helvetica-Bold', fontSize=25, leading=31, textColor=colors.HexColor('#173a57'), alignment=TA_CENTER, spaceAfter=13))
styles.add(ParagraphStyle(name='SubTitle', parent=styles['Normal'], fontSize=12, leading=17, textColor=colors.HexColor('#59697a'), alignment=TA_CENTER, spaceAfter=8))
styles.add(ParagraphStyle(name='H1x', parent=styles['Heading1'], fontSize=17, leading=21, textColor=colors.HexColor('#173a57'), spaceBefore=13, spaceAfter=8, keepWithNext=True))
styles.add(ParagraphStyle(name='H2x', parent=styles['Heading2'], fontSize=12.5, leading=16, textColor=colors.HexColor('#245b8a'), spaceBefore=9, spaceAfter=5, keepWithNext=True))
styles.add(ParagraphStyle(name='Bodyx', parent=styles['BodyText'], fontSize=9.1, leading=13.3, textColor=colors.HexColor('#263442'), spaceAfter=6))
styles.add(ParagraphStyle(name='Smallx', parent=styles['BodyText'], fontSize=7.6, leading=10, textColor=colors.HexColor('#263442'), spaceAfter=3))
styles.add(ParagraphStyle(name='CodeBlock', parent=styles['Code'], fontName='Courier', fontSize=7.4, leading=10, backColor=colors.HexColor('#f1f4f7'), borderColor=colors.HexColor('#d9dee5'), borderWidth=.5, borderPadding=7, spaceBefore=5, spaceAfter=9))
styles.add(ParagraphStyle(name='CoverMeta', parent=styles['BodyText'], fontSize=10, leading=16, textColor=colors.HexColor('#37485a'), alignment=TA_CENTER))

def inline(s):
    s = escape(s)
    s = re.sub(r'`([^`]+)`', r'<font name="Courier" color="#245b8a">\1</font>', s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'(?<!\*)\*([^*]+)\*', r'<i>\1</i>', s)
    return s

def footer(canvas, doc):
    canvas.saveState(); w,h=A4
    canvas.setStrokeColor(colors.HexColor('#d9dee5')); canvas.line(19*mm, 15*mm, w-19*mm, 15*mm)
    canvas.setFont('Helvetica', 7.5); canvas.setFillColor(colors.HexColor('#68717e'))
    canvas.drawString(19*mm, 10.5*mm, 'Vérification de lots de données par preuves de Merkle · Rapport universitaire')
    canvas.drawRightString(w-19*mm, 10.5*mm, str(doc.page)); canvas.restoreState()

flow=[]
lines=source.splitlines(); i=0; first_heading=True
while i < len(lines):
    line=lines[i].rstrip()
    if not line: i+=1; continue
    if line.startswith('```'):
        code=[]; i+=1
        while i<len(lines) and not lines[i].startswith('```'):
            code.append(lines[i]); i+=1
        i+=1
        safe=escape('\n'.join(code)).replace(' ', '&nbsp;').replace('\n','<br/>')
        flow.append(Paragraph(safe, styles['CodeBlock'])); continue
    if line.startswith('|'):
        table_lines=[]
        while i<len(lines) and lines[i].startswith('|'):
            table_lines.append(lines[i]); i+=1
        parsed=[]
        for row in table_lines:
            cells=[c.strip() for c in row.strip('|').split('|')]
            if all(re.fullmatch(r':?-{2,}:?',c) for c in cells): continue
            parsed.append([Paragraph(inline(c), styles['Smallx']) for c in cells])
        if parsed:
            cols=max(map(len,parsed)); parsed=[r+[Paragraph('',styles['Smallx'])]*(cols-len(r)) for r in parsed]
            usable=A4[0]-38*mm
            if cols==2: widths=[usable*.31,usable*.69]
            elif cols==3: widths=[usable*.25,usable*.37,usable*.38]
            else: widths=[usable/cols]*cols
            t=Table(parsed,colWidths=widths,repeatRows=1,hAlign='LEFT')
            t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e8eef4')),('TEXTCOLOR',(0,0),(-1,0),colors.HexColor('#173a57')),('GRID',(0,0),(-1,-1),.35,colors.HexColor('#d9dee5')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#fafbfd')])]))
            flow.extend([t,Spacer(1,7)])
        continue
    if line.startswith('# '):
        if first_heading:
            flow.extend([Spacer(1,27*mm),Paragraph('RAPPORT DE PROJET',styles['SubTitle']),Paragraph(inline(line[2:]),styles['ReportTitle']),Spacer(1,5*mm),Paragraph('Blockchain · Intégrité des données · Projet universitaire',styles['SubTitle']),Spacer(1,11*mm),Paragraph('Titre officiel : Vérification de lots de données par preuves de Merkle',styles['CoverMeta']),Spacer(1,4*mm),Paragraph('Explication du code, des fonctions, des choix techniques et préparation aux questions du professeur',styles['CoverMeta']),Spacer(1,15*mm),Paragraph('Prototype React / TypeScript / Solidity<br/>Ethereum compatible local · Hardhat · SHA-256 · Preuves d’inclusion',styles['CoverMeta']),Spacer(1,35*mm),Paragraph('Document de soutenance · Version française',styles['CoverMeta']),PageBreak()]); first_heading=False
        else: flow.append(Paragraph(inline(line[2:]),styles['H1x']))
        i+=1; continue
    if line.startswith('## '): flow.append(Paragraph(inline(line[3:]),styles['H1x'])); i+=1; continue
    if line.startswith('### '): flow.append(Paragraph(inline(line[4:]),styles['H2x'])); i+=1; continue
    if line.startswith('- '):
        flow.append(Paragraph('•&nbsp;&nbsp;'+inline(line[2:]),styles['Bodyx'])); i+=1; continue
    if re.match(r'\d+\. ',line):
        flow.append(Paragraph(inline(line),styles['Bodyx'])); i+=1; continue
    flow.append(Paragraph(inline(line),styles['Bodyx'])); i+=1

out=ROOT/'Rapport_Merkle_Batch_Data_Verification.pdf'
doc=SimpleDocTemplate(str(out),pagesize=A4,rightMargin=19*mm,leftMargin=19*mm,topMargin=19*mm,bottomMargin=21*mm,title='Rapport — Vérification de lots de données par preuves de Merkle',author='Projet universitaire',subject='Architecture, algorithme, code et préparation à la soutenance')
doc.build(flow,onFirstPage=footer,onLaterPages=footer)
print(out)
