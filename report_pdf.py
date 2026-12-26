from io import BytesIO
from skill_guidance import guidance, priority_label
from datetime import date
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4

def make_pdf(name,x,ranked,skills,profiles,priority,k,weighted,known=None,sources=None):
    b=BytesIO(); doc=SimpleDocTemplate(b,pagesize=A4,rightMargin=42,leftMargin=42,topMargin=45,bottomMargin=45)
    styles=getSampleStyleSheet(); story=[]
    def p(t,style='BodyText'): story.append(Paragraph(t,styles[style])); story.append(Spacer(1,8))
    def table(rows,widths):
        t=Table(rows,colWidths=widths,repeatRows=1); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#17365D')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#edf3fa'),colors.white]),('BOTTOMPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),8)])); story.append(t); story.append(Spacer(1,14))
    p('CAREERCOMPASS / PERSONAL INSIGHTS','Heading2'); p('Career discovery report','Title'); p(f'Prepared for: {escape(name or "Student")} | {date.today().isoformat()}')
    if known is not None and len(known)<len(skills):
        p(f'{len(known)}/{len(skills)} skills assessed. Career matching uses rated skills only. Unassessed skills use a neutral 5 only for illustrative learning-gap and readiness calculations. Interpret partial results cautiously.')
    p('01 / Career recommendations','Heading2'); table([['Rank','Career','Model vote share']]+[[i,c,f'{v:.1%}'] for i,(c,v) in enumerate(ranked[:3],1)],[45,300,150]); best=ranked[0][0]; p('Suggested direction: '+escape(profiles[best][1])); p('02 / Priority skill gaps','Heading2'); table([['Skill','Development priority']]+[[s,priority_label(g)] for s,g in priority],[345,150]);
    for skill,gap in priority:
        action,evidence=guidance(skill); p('<b>'+escape(skill)+'</b>: '+escape(action)+' Evidence: '+escape(evidence))
    p('03 / Learning roadmap','Heading2'); p('Foundation phase: Review '+escape(', '.join(s for s,g in priority[:3]) or 'core skills')+'.'); p('Practice phase: '+escape(profiles[best][1])); p('Portfolio phase: Complete a small relevant project and reassess.'); story.append(PageBreak()); p('04 / Complete skill profile','Heading2'); table([['Skill','Rating','Illustrative target','Source']]+[[s,str(v) if known is None or i in known else 'Not assessed',str(t),(sources or {}).get(s,'Self-rated/legacy')] for i,(s,v,t) in enumerate(zip(skills,x,profiles[best][0]))],[169,92,104,130]); p(f'Method: K-nearest neighbors, K={k}; '+('distance-weighted' if weighted else 'uniform')+' voting. Personalized distance excludes unassessed skills. Accepted quiz and scenario ratings are provisional estimates. Synthetic examples and illustrative targets are not validated career assessments.');
    def footer(c,d): c.setFillColor(colors.HexColor('#17365D')); c.setFont('Helvetica',9); c.drawString(42,25,'CareerCompass | Academic prototype'); c.drawRightString(553,25,str(d.page))
    doc.build(story,onFirstPage=footer,onLaterPages=footer); return b.getvalue()
