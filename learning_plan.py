from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4

TOPICS = {
'Software Developer':'Python syntax and functions|Lists, dictionaries and problem solving|Git and debugging|Object-oriented programming|Data structures and algorithms|File handling and SQL|Application architecture|Unit testing and error handling|Project requirements|Implement core features|Integration and testing|Documentation and demonstration',
'Data Scientist':'Statistics|Python data handling|Data cleaning|Exploratory analysis|Visualization|Probability|Regression|Model evaluation|Research question|Dataset analysis|Validation|Communicating findings',
'AI/ML Engineer':'Python|Linear algebra|Probability|Data preparation|Supervised learning|Model evaluation|Feature engineering|Model reliability|Project design|Classifier training|Error analysis|Model documentation',
'Web Developer':'HTML|CSS|JavaScript|Responsive layouts|Accessibility|Forms|Backend basics|Testing|Site planning|Page implementation|Usability testing|Publishing',
'Cybersecurity Analyst':'Security principles|Asset inventory|Authentication concepts|Security policies|Risk assessment|Defensive monitoring concepts|Incident reporting|Security awareness|Checklist scope|Draft checklist|Review controls|Present recommendations',
'UI/UX Designer':'Design principles|User research|Personas|Information architecture|Wireframes|Prototyping|Accessibility|Usability testing|Design brief|Prototype|Feedback|Case study',
'Business Analyst':'Business processes|Stakeholders|Requirements|Process mapping|Spreadsheets|Data interpretation|Acceptance criteria|Communication|Project scope|Process analysis|Recommendations|Presentation',
'Cloud Engineer':'Cloud concepts|Linux concepts|Networking|Identity concepts|Compute and storage|Cost estimation|Reliability|Deployment planning|Architecture brief|Diagram|Review tradeoffs|Documentation',
'Database Administrator':'Relational models|SQL queries|Normalization|Constraints|Joins|Indexes|Backup concepts|Data integrity|Schema planning|Sample database|Query testing|Documentation',
'Network Engineer':'Network concepts|IP addressing|Routing concepts|Switching concepts|Wireless concepts|Network diagrams|Reliability|Troubleshooting theory|Requirements|Topology design|Review|Documentation',
'Mechanical Engineer':'Engineering drawing|Mechanics|Materials|CAD basics|Dimensions|Mechanisms|Design constraints|Simulation concepts|Design brief|CAD model|Review|Design report',
'Civil Engineer':'Engineering drawing|Surveying concepts|Materials|Structural concepts|Hydrology|Drainage principles|Site planning|Safety standards overview|Concept brief|Drainage sketch|Review assumptions|Report',
'Healthcare Professional':'Health science overview|Medical terminology|Ethics|Public health|Evidence literacy|Communication|Health education|Qualification pathways|Poster brief|Draft poster|Verify sources|Present poster',
'Biotechnology Researcher':'Cell biology|Genetics|Scientific literature|Research ethics|Experimental design concepts|Statistics|Data interpretation|Citation skills|Review question|Literature synthesis|Evidence review|Research summary',
'Environmental Scientist':'Ecology|Biodiversity|Environmental indicators|Public datasets|Sampling concepts|Data visualization|Environmental policy|Evidence evaluation|Survey question|Public observation analysis|Review limitations|Report',
'Teacher':'Learning theory|Subject knowledge|Learning objectives|Lesson planning|Teaching methods|Inclusive education|Assessment|Feedback|Lesson brief|Sample lesson|Peer review|Reflection',
'Journalist':'News values|Research|Source verification|Interview planning|Writing|Editing|Media ethics|Fact checking|Story pitch|Draft story|Verify claims|Publish sample',
'Graphic Designer':'Composition|Typography|Color theory|Visual hierarchy|Design tools|Brand identity|Layout|Feedback|Creative brief|Identity design|Refinement|Portfolio',
'Architect':'Spatial design|Drawing|Scale|Accessibility|Materials concepts|Site context|Building regulations overview|Presentation drawing|Design brief|Library sketch|Review accessibility|Portfolio',
'Financial Analyst':'Accounting basics|Financial statements|Spreadsheet skills|Ratios|Budgeting|Cash flow|Scenario analysis|Reporting|Comparison brief|Sample statement analysis|Check assumptions|Report',
'Human Resources Specialist':'HR fundamentals|Job descriptions|Recruitment concepts|Interview design|Onboarding|Training|Workplace ethics|Confidentiality|Onboarding brief|Draft plan|Review|Presentation',
'Social Worker':'Community services|Social policy|Ethics|Communication|Resource mapping|Needs assessment concepts|Confidentiality|Program evaluation|Mapping brief|Public resource map|Verify information|Report',
'Lawyer':'Legal systems|Legal terminology|Case reading|Legal research|Statutory interpretation|Argument structure|Legal writing|Professional ethics|Judgment selection|Case summary|Citation review|Presentation',
'Supply Chain Specialist':'Supply chain basics|Inventory|Demand forecasting|Spreadsheets|Procurement|Logistics|Lead times|Performance metrics|Planning brief|Inventory model|Scenario testing|Report',
}
def build_plan(c, priority, project, days=90):
    topics=TOPICS[c].split('|'); weeks=[]
    for i,topic in enumerate(topics):
        focus=priority[i%len(priority)] if priority else topic
        tasks=[f'Study {topic}: identify three key concepts.',f'Find a reliable introductory resource on {topic}; write notes.',f'Work through a safe sample or paper-based example of {topic}.',f'Practice {topic} independently; connect it to {focus}.',f'Create a small artifact demonstrating {topic}.',f'Review your artifact against the learning goal; correct errors.',f'Recap {topic}, record progress and plan the next week.']
        if i>=8: tasks[4]=f'Apply {topic} to your portfolio project: {project}.'
        weeks.append((topic,tasks))
    weeks.append(('Final review and next steps',[f'Finish portfolio project: {project}.','Review your work and verify sources or tests.','Write a one-page project summary.','Update your resume or portfolio with the completed work.','Repeat your skill assessment and compare ratings.','Reflect on remaining gaps and plan the next 30 days.']))
    if days == 90:
        return weeks
    # Spread the existing curriculum over the chosen duration, adding practice and review.
    total_weeks=(days+6)//7
    expanded=[]
    for i in range(total_weeks):
        stage=min(12,i*13//total_weeks)
        topic,base=weeks[stage]
        first=(i==0 or (i-1)*13//total_weeks!=stage)
        tasks=list(base) if first else [
            f'Review {topic} and identify a remaining knowledge gap.',
            f'Find a new learning example for {topic}.',
            f'Practice a different example of {topic}.',
            f'Apply {topic} to a small relevant exercise.',
            f'Improve your portfolio evidence for {topic}: {project}.',
            f'Check your work and record feedback on {topic}.',
            f'Summarize progress on {topic} and set the next goal.']
        while len(tasks)<7: tasks.append(f'Reflect on {topic} and update your learning goals.')
        expanded.append((topic,tasks[:min(7,days-i*7)]))
    return expanded

def plan_pdf(c,weeks,done,minutes):
    total=sum(len(tasks) for _,tasks in weeks)
    buf=BytesIO(); styles=getSampleStyleSheet(); story=[]
    def p(s,style='BodyText'): return Paragraph(escape(s),styles[style])
    for i,(topic,tasks) in enumerate(weeks):
        if i%2==0:
            if i: story.append(PageBreak())
            story.extend([p(f'CareerCompass | {total}-day learning plan','Title'),p(c+' | '+str(minutes)+' minutes/day | '+str(len(done))+'/'+str(total)+' completed'),p('Exploratory study plan; not a professional qualification.'),Spacer(1,12)])
        story.append(p(f'Week {i+1}: {topic}','Heading2'))
        rows=[[p('Day'),p('Learning activity'),p('Done')]]
        for j,task in enumerate(tasks):
            day=i*7+j+1; rows.append([p(str(day)),p(task),p('Yes' if day in done else '[ ]')])
        t=Table(rows,colWidths=[35,410,55],repeatRows=1); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dbeafe')),('VALIGN',(0,0),(-1,-1),'TOP'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f1f5f9')]),('BOTTOMPADDING',(0,0),(-1,-1),6)])); story.extend([t,Spacer(1,12)])
    SimpleDocTemplate(buf,pagesize=A4,leftMargin=47,rightMargin=47,topMargin=35,bottomMargin=35).build(story); return buf.getvalue()
