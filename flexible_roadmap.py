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

from dataclasses import dataclass
from typing import Tuple

@dataclass(frozen=True)
class Track:
    name: str
    languages: Tuple[str, ...]
    tools: str
    project: str
    topics: Tuple[str, ...]
    outcome: str

def track(name, languages, tools, project, topics, outcome):
    return Track(name, tuple(languages.split('|')) if languages else (), tools, project, tuple(topics.split('|')), outcome)

def software(language, name, tools, framework, project, concepts, outcome, second='SQL'):
    languages=language + ('|'+second if second else '')
    topics='|'.join([
        f'{language} setup, syntax and variables',
        f'{language} conditions, loops and collections',
        f'{language} functions and modular problem solving',
        f'{language} {concepts}',
        f'{language} data structures and algorithms',
        'Git, debugging and code review',
        f'{second} foundations and data persistence' if second else f'{language} file storage and data formats',
        f'{framework} foundations and application structure',
        f'{language} error handling and unit testing',
        'Application requirements and feature design',
        f'Implement the portfolio application with {language}',
        'Integration, documentation and demonstration',
    ])
    return track(name,languages,tools,project,topics,outcome)

TRACKS = {
    'Software Developer': [
        software('Java','Java backend','JDK, IntelliJ IDEA or VS Code, Maven, Git, Spring Boot','Spring Boot','Build a tested library management API','classes, interfaces and object-oriented programming','Understand enterprise backend development.'),
        software('C++','C++ systems and DSA','GCC or Clang, CMake, GDB, Git','CMake and standard library','Build a command-line inventory manager','classes, references, RAII and memory safety','Develop efficient applications and algorithmic thinking.',second=''),
        software('JavaScript / TypeScript','JavaScript / TypeScript applications','Node.js, npm, VS Code, Git, Express','Node.js and Express','Build a task management application','objects, types, modules and asynchronous functions','Build applications with a typed web stack.'),
        software('C#','C# / .NET development',' .NET SDK, VS Code or Visual Studio, Git, ASP.NET Core','ASP.NET Core','Build a tested expense tracker','classes, interfaces and LINQ','Build applications using the .NET ecosystem.'),
        software('Python','Python application development','Python, VS Code, Git, pytest, FastAPI','FastAPI','Build a tested expense tracker','classes, exceptions and object-oriented programming','Build automation and backend applications.'),
        software('Go','Go backend and services','Go toolchain, VS Code, Git, standard library','Go HTTP server','Build a small task API','structs, interfaces and goroutines','Explore concurrent service development.'),
        software('Rust','Rust systems programming','Cargo, rustc, Git, VS Code','Cargo and standard library','Build a command-line file organizer using sample files','ownership, borrowing and error handling','Explore memory-safe systems development.',second=''),
        software('Kotlin','Kotlin / Android development','Android Studio, Gradle, Git, Jetpack Compose','Jetpack Compose','Build a local study-planner app','null safety, classes and collections','Explore native Android app development.',second=''),
        software('Swift','Swift / iOS development','Xcode on macOS, Swift, Git, SwiftUI','SwiftUI','Build a local habit-tracker prototype','optionals, structs and protocols','Explore native iOS development; Xcode requires macOS.',second=''),
        software('C','C programming and foundations','GCC or Clang, GDB, Git, Make','Make and standard library','Build a tested command-line record manager','arrays, pointers, structs and memory management','Build foundational systems and embedded programming skills.',second=''),
    ],
    'Web Developer': [
        track('Frontend development','JavaScript|TypeScript','HTML, CSS, Git, browser developer tools, React','Build an accessible college club website','Semantic HTML and page structure|CSS layout and responsive design|JavaScript variables and functions|DOM events and accessible forms|JavaScript objects and asynchronous data fetching|TypeScript types and interfaces|React components and state|Routing and reusable UI|Accessibility and keyboard navigation|Frontend testing and error states|Implement a responsive website|Performance, deployment and portfolio','Learn browser-based user interface development.'),
        track('Full stack JavaScript / TypeScript','JavaScript|TypeScript|SQL','HTML, CSS, React, Node.js, Express, PostgreSQL, Git','Build a campus events web application','HTML and CSS responsive layouts|JavaScript fundamentals and DOM|TypeScript and modules|React components and state|Node.js and HTTP concepts|Express API design|SQL tables and queries|Connecting frontend and API|Form validation and testing|Application data model|Build the project end to end|Accessibility, testing and documentation','Learn frontend and backend development with one language family.'),
        *[track(f'{l} backend web development',f'{l}|SQL|JavaScript',f'HTML, CSS, {f}, Git, database tools',f'Build a small college information portal using {f}',f'HTML and CSS foundations|JavaScript interactions|{l} syntax and data types|{l} functions and modules|{f} routing and templates|HTTP requests and validation|SQL database design|Integrating database and web pages|Forms, accessibility and error handling|Backend testing|Implement the web application|Documentation and deployment concepts',f'Explore server-side web development with {l}.') for l,f in [('Python','Django or Flask'),('Java','Spring Boot'),('C#','ASP.NET Core'),('PHP','Laravel'),('Ruby','Rails'),('Go','Go net/http')]]
    ],
    'Data Scientist': [
        *[track(f'{l} and SQL analytics',f'{l}|SQL',t,'Analyze a public transport dataset',f'Descriptive statistics and research questions|{l} syntax and data structures|{l} data cleaning and missing values|SQL filtering and joins|Exploratory data analysis with {l}|Data visualization|Probability and statistical inference|Regression and model evaluation|Feature preparation and reproducibility|Analyze a public dataset using {l}|Validate findings and communicate uncertainty|Create a reproducible report and portfolio',f'Use {l} for data analysis and statistical modeling.') for l,t in [('Python','Jupyter, pandas, NumPy, scikit-learn, Matplotlib'),('R','RStudio, tidyverse, ggplot2, tidymodels'),('Julia','Julia, Pluto or Jupyter, DataFrames.jl, StatsPlots')]]
    ],
    'AI/ML Engineer': [
        track('Applied ML with Python','Python|SQL','NumPy, pandas, scikit-learn, Jupyter, PyTorch or TensorFlow','Build and evaluate a small classifier','Python and numerical computing|Linear algebra and statistics|SQL and dataset preparation|Data cleaning and feature engineering|Supervised learning|Train and test splits|Metrics and error analysis|Neural network fundamentals|Model reliability and bias review|Implement a small classifier|Compare models and document tradeoffs|Model packaging and reproducibility','Build a foundational end-to-end ML workflow.'),
        track('ML systems and C++','Python|C++|SQL','Python, scikit-learn, C++ toolchain, CMake, Git','Benchmark a small, local model inference example','Python data and model fundamentals|Linear algebra and model evaluation|SQL and dataset preparation|Python model training|C++ syntax, types and functions|C++ memory and standard library|C++ build tools and profiling concepts|Model inference and numerical correctness|Compare Python and C++ implementations on sample data|Test a local inference example|Measure runtime and verify outputs|Document performance and limitations','Explore performance-oriented ML engineering after basic Python foundations.'),
        track('Statistical ML with R','R|SQL|Python','RStudio, tidyverse, tidymodels, Jupyter','Compare regression and classification on public data','R syntax and data frames|Probability and statistical inference|SQL and data preparation|Visualization in R|Regression models|Classification models|Cross-validation|Metrics and model diagnostics|Python interoperability concepts|Compare models on public datasets|Review bias and uncertainty|Write a reproducible model report','Explore statistical modeling and model validation.'),
    ],
    'Cybersecurity Analyst': [
        track('Defensive automation with Python','Python|SQL|Bash','Linux concepts, local sample logs, spreadsheets, Git','Create a defensive monitoring report from synthetic logs','Security principles and ethics|Asset inventory and access-control concepts|Python syntax and strings|Parse synthetic log files with Python|SQL for sample security records|Bash for organizing local sample files|Defensive monitoring concepts|Risk assessment and incident documentation|Identify unusual records in synthetic data|Create a local monitoring summary|Review controls and privacy|Document defensive recommendations','Analyze defensive sample data; use only authorized systems.'),
        track('Windows defensive administration','PowerShell|SQL','Windows administration concepts, synthetic logs, spreadsheets','Create an incident reporting template using mock records','Security foundations and ethics|Windows identity and permissions concepts|PowerShell objects and basic syntax|Read and summarize synthetic event logs|SQL for mock records|Asset inventory reporting|Defensive monitoring concepts|Incident triage documentation|Security policies and awareness|Automate a local reporting exercise|Review results against sample data|Document a defensive improvement plan','Develop foundational defensive reporting skills.'),
    ],
    'Cloud Engineer': [
        *[track(f'{l} cloud automation',f'{l}|SQL' if l=='Python' else l,t,'Design and demonstrate a sample deployment workflow',f'Cloud concepts and service models|Linux, networking and identity fundamentals|{l} syntax and local scripting|Git and configuration management|Compute and storage concepts|YAML configuration and containers|Infrastructure as code concepts (Terraform HCL)|Deployment pipeline and testing|Observability and reliability principles|Create a local sample deployment workflow|Cost and access-control review|Document architecture and limitations','Practice deployment architecture and automation with local examples.') for l,t in [('Bash','Linux shell, Git, Docker, Terraform, YAML'),('Python','Python, Git, Docker, Terraform, YAML'),('PowerShell','PowerShell, Git, Docker, YAML'),('Go','Go toolchain, Git, Docker, Terraform')]]
    ],
    'Database Administrator': [
        *[track(f'{dialect} database administration',f'{dialect}|SQL' if dialect!='SQL' else 'SQL',tools,'Design and test a sample library database',f'Relational data models and {dialect} syntax|Tables, keys and constraints|SELECT, filters and sorting|Joins and aggregations|Normalization and schema design|Transactions and integrity|Indexes and query plan concepts|Backup and recovery concepts using sample data|Access control principles|Build a sample database schema|Query testing and data validation|Document the database and maintenance plan','Develop database querying and administration foundations.') for dialect,tools in [('PostgreSQL SQL','PostgreSQL, pgAdmin, SQLite for basic practice'),('T-SQL','SQL Server, SSMS'),('PL/SQL','Oracle Database learning environment')]]
    ],
    'Network Engineer': [
        track('Networking and automation','Python|Bash','Packet Tracer or diagrams, Linux concepts, Git, YAML','Create a campus network diagram and synthetic inventory report','TCP/IP layers and addressing|Subnetting practice|Routing and switching concepts|Wireless and network diagrams|Python syntax and data structures|Parse a synthetic device inventory|Bash and local file automation|YAML network configuration concepts|Reliability and defensive access principles|Design a campus topology|Review mock configuration and document assumptions|Create a troubleshooting reference','Learn networking fundamentals and safe automation using sample records.'),
        track('Network infrastructure fundamentals','','Network diagrams, Packet Tracer, spreadsheets','Draw a campus network topology','Network models|IP addresses and subnetting|Routing concepts|Switching concepts|Wireless networking|Network diagrams|Device inventory|Reliability|Troubleshooting theory|Requirements|Topology design|Documentation','Develop networking skills before choosing an automation language.')
    ],
    'Business Analyst': [
        track('Business analysis and reporting','SQL','Excel, Power BI or Tableau, process maps','Analyze a sample library borrowing process','Business processes and stakeholders|Requirements and process mapping|Spreadsheet formulas and data cleaning|SQL tables and filters|SQL joins and summaries|Dashboard design|Key performance indicators|Acceptance criteria and communication|Project scope|Analyze mock process data|Develop recommendations|Present a business report','Use data tools alongside business communication.'),
        track('Advanced business analytics','SQL|Python','Excel, pandas, Power BI or Tableau','Analyze a sample operations dataset','Business goals and requirements|Excel and data quality|SQL queries and joins|Python syntax and pandas|Exploratory analysis|Visualization and dashboards|Process metrics|Scenario comparison|Define a business question|Analyze synthetic operations data|Check assumptions|Present actionable findings','Explore optional programming for analytics.'),
    ],
    'UI/UX Designer': [
        track('Product design fundamentals','','Figma, Penpot, accessibility checklists','Prototype a campus navigation app','Design principles|User research|Personas|Information architecture|Wireframes|Prototyping|Accessibility|Usability testing|Design brief|Create the prototype|Collect and apply feedback|Prepare a case study','Coding is not required for the core design path.'),
        track('Design-to-code prototyping','JavaScript|TypeScript','HTML, CSS, Figma, browser developer tools','Build an interactive campus navigation prototype','Design principles and user research|Information architecture and wireframes|Semantic HTML|Responsive CSS|JavaScript events|Accessible interaction patterns|TypeScript basics|Interactive prototyping|Design brief|Implement a responsive prototype|Usability testing|Prepare a case study','Explore coding as a complementary design skill.'),
    ],
}
# Non-technology careers retain their professional subject foundations. Where relevant,
# offer a genuine optional digital specialization, rather than implying programming is required.
DIGITAL = {
    'Mechanical Engineer': ('Engineering computing','MATLAB|Python|C++','CAD, MATLAB or Octave, Python, spreadsheets','Analyze a simple mechanical motion dataset','Mechanics and mathematical models|CAD and engineering dimensions|MATLAB or Octave numerical basics|Python numerical analysis|Data visualization|Materials and engineering assumptions|C++ concepts for embedded or simulation work|Model validation and limitations|Engineering design brief|Analyze sample motion data|Review calculations|Prepare design report'),
    'Civil Engineer': ('Civil engineering data tools','Python|MATLAB|SQL','CAD, GIS, spreadsheets, Python or MATLAB','Analyze sample rainfall and drainage data','Engineering drawing and surveying concepts|Materials and structural concepts|Hydrology and drainage principles|Spreadsheet calculations|Python data handling|MATLAB numerical modeling basics|SQL for sample site data|GIS and site planning|Safety standards and limitations|Analyze public rainfall data|Review assumptions|Prepare a concept report'),
    'Healthcare Professional': ('Health data literacy','SQL|R','Spreadsheets, R, public health datasets','Summarize a public, non-identifiable health dataset','Health science and professional ethics|Public health concepts|Evidence literacy|Spreadsheet summaries|SQL fundamentals with public data|R statistics and visualization|Privacy and anonymization concepts|Communication of uncertainty|Define a public health question|Analyze a public aggregate dataset|Verify sources and limitations|Prepare educational material'),
    'Biotechnology Researcher': ('Bioinformatics and research data','R|Python|SQL','Bioconductor, pandas, Jupyter, public databases','Analyze published plant genetics data','Cell biology and genetics|Scientific literature and research ethics|R data frames and statistics|Python data handling|SQL basics for research data|Public biological databases|Sequence data concepts and visualization|Evidence evaluation|Define a research question|Analyze published data|Review limitations|Write a research summary'),
    'Environmental Scientist': ('Environmental data and GIS','R|Python|SQL','QGIS, RStudio, Python, spreadsheets','Analyze public biodiversity observations','Ecology and biodiversity|Environmental indicators|Public datasets and sampling concepts|R data cleaning and statistics|Python visualization|SQL data filtering|GIS mapping of public observations|Environmental policy and evidence evaluation|Define a survey question|Analyze public observations|Review limitations|Prepare an environmental report'),
    'Teacher': ('Educational technology','Python|JavaScript','Learning management tools, presentation software, HTML/CSS','Create a simple interactive learning exercise','Learning theory and objectives|Lesson planning and teaching methods|Inclusive education|Digital learning tools|HTML and CSS lesson content|JavaScript interactive exercises|Python basics for classroom demonstrations|Assessment and feedback|Design a lesson brief|Create an educational activity|Review accessibility|Reflect and document the lesson'),
    'Journalist': ('Data journalism','SQL|Python|R','Spreadsheets, data visualization tools, public datasets','Write a data-supported campus news story','News values and research|Source verification|Interview planning|Spreadsheet data review|SQL public-data queries|Python or R visualization|Media ethics and privacy|Fact checking|Story pitch|Analyze public data|Verify claims and limitations|Publish a sample data story'),
    'Graphic Designer': ('Digital design and web graphics','JavaScript','HTML, CSS, Figma, vector and image design tools','Create an interactive visual identity showcase','Composition and typography|Color theory|Visual hierarchy|Design tools|Brand identity|Layout and responsive CSS|SVG graphics concepts|JavaScript simple interaction|Creative brief|Build a digital visual showcase|Refine accessibility and feedback|Prepare a portfolio'),
    'Architect': ('Computational design','Python|C#','CAD, BIM, Rhino/Grasshopper or equivalent modeling tools','Create a sample parametric spatial model','Spatial design and scale|Accessibility and materials concepts|Site context|CAD and BIM concepts|Parametric modeling fundamentals|Python scripting concepts|C# scripting concepts for design tools|Building regulations overview|Design brief|Develop a conceptual model|Review constraints and assumptions|Prepare a design portfolio'),
    'Financial Analyst': ('Financial modeling and analytics','SQL|Python|R|VBA','Excel, Power BI, pandas, R','Compare sample financial statements and summarize results','Accounting and statements|Spreadsheet formulas and ratios|Budgeting and cash flow concepts|SQL query basics|Python or R data summaries|VBA spreadsheet automation concepts|Scenario analysis with hypothetical data|Reporting and uncertainty|Define a comparison question|Analyze sample statements|Check assumptions and calculations|Prepare an informational report'),
    'Human Resources Specialist': ('People analytics and reporting','SQL','Excel, Power BI, synthetic HR datasets','Create an aggregate onboarding report from mock data','HR fundamentals and ethics|Job descriptions and recruitment concepts|Onboarding and training|Spreadsheet reporting|SQL aggregate queries on synthetic records|Dashboard design|Confidentiality and privacy|Fairness and human oversight concepts|Onboarding brief|Create an aggregate mock report|Review limitations|Present recommendations'),
    'Social Worker': ('Community program data literacy','SQL|R','Spreadsheets, public aggregate datasets, mapping tools','Summarize public community resource data','Community services and social policy|Ethics and confidentiality|Communication and resource mapping|Needs assessment concepts|Spreadsheet summaries|SQL aggregate queries|R visualization basics|Program evaluation|Define a mapping brief|Analyze public aggregate information|Verify sources and privacy|Prepare a resource report'),
    'Lawyer': ('Legal research and technology literacy','','Legal databases, citation tools, spreadsheets','Summarize a public judgment with a research log','Legal systems and terminology|Case reading|Legal research|Statutory interpretation|Argument structure|Digital citation tools|Document organization|Professional ethics and privacy|Judgment selection|Draft a case summary|Verify citations|Present research limitations'),
    'Supply Chain Specialist': ('Supply chain analytics','SQL|Python|R','Excel, Power BI, Python or R','Create a sample inventory planning dashboard','Supply chain and inventory fundamentals|Demand forecasting concepts|Spreadsheet planning|SQL stock and delivery queries|Python or R data summaries|Procurement and logistics|Lead times and performance metrics|Dashboard design|Planning brief|Build a synthetic inventory model|Test hypothetical scenarios|Prepare an operations report'),
}

def tracks_for(career):
    if career in TRACKS:
        return TRACKS[career]
    # The original career-specific curriculum is always the default for non-coding professions.
    from career_details import DETAILS
    core = track('Professional foundations','','Role-specific learning resources and portfolio tools',DETAILS[career][3],TOPICS[career],'Develop the core professional skills; programming is not a requirement.')
    options=[core]
    if career in DIGITAL:
        name, langs, tools, project, topics=DIGITAL[career]
        options.append(track(name,langs,tools,project,topics,'Explore a complementary technology specialization, not a formal qualification.'))
    return options

def related_languages(career):
    return tuple(dict.fromkeys(lang for t in tracks_for(career) for lang in t.languages))

def build_plan(c, priority, project, days=90, selected_track=None):
    """Build the selected career curriculum; one checkable learning task per day."""
    chosen=selected_track or tracks_for(c)[0]
    topics=chosen.topics
    project=chosen.project
    weeks=[]
    # Assessment gaps are not language requirements. Only transferable skills, or a
    # language explicitly in this path, can influence a weekly learning activity.
    compatible=[skill for skill in priority if skill not in ('Python','SQL') or
                any(skill in language for language in chosen.languages)]
    for i,topic in enumerate(topics):
        focus=compatible[i%len(compatible)] if compatible else topic
        tasks=[
            f'Explore {topic}; define three key concepts and one learning goal.',
            f'Follow an introductory example of {topic}; record the steps in your notes.',
            f'Complete a small hands-on or paper-based exercise for {topic}.',
            f'Try a new example independently; connect your work to {focus}.',
            f'Create a small portfolio artifact demonstrating {topic}.',
            f'Test, review or peer-check your artifact; correct at least one issue.',
            f'Summarize {topic}, save your evidence and plan the next week.',
        ]
        if i>=8:
            tasks[4]=f'Apply {topic} to your track project: {project}.'
        weeks.append((topic,tasks))
    weeks.append(('Final project review and next steps',[
        f'Finish or improve your track project: {project}.',
        'Review your work and verify your sources or tests.',
        'Write a one-page project summary explaining the technologies or methods used.',
        'Update your portfolio with the completed work and its limitations.',
        'Repeat your skill assessment and compare your own ratings.',
        'Reflect on remaining gaps and choose your next learning milestone.',
    ]))
    if days == 90:
        return weeks
    total_weeks=(days+6)//7
    expanded=[]
    for i in range(total_weeks):
        stage=min(len(weeks)-1,i*len(weeks)//total_weeks)
        topic,base=weeks[stage]
        first=(i==0 or (i-1)*len(weeks)//total_weeks!=stage)
        cycle=i-(stage*total_weeks+len(weeks)-1)//len(weeks)
        practice=f'practice round {cycle+1}'
        tasks=list(base) if first else [
            f'Review {topic} and identify a new learning goal ({practice}).',
            f'Find a more challenging example for {topic}.',
            f'Complete a different exercise for {topic} and document the outcome.',
            f'Apply {topic} to a new sample; compare it with your previous work.',
            f'Improve your project evidence for {topic}: {project}.',
            f'Check your work against your goal; record feedback and any unresolved issue.',
            f'Reflect on {topic} and choose the next independent practice task.']
        while len(tasks)<7:
            tasks.append(f'Reflect on {topic} and update your learning goals.')
        expanded.append((topic,tasks[:min(7,days-i*7)]))
    return expanded

def plan_pdf(c,weeks,done,minutes,selected_track=None):
    chosen=selected_track or tracks_for(c)[0]
    total=sum(len(tasks) for _,tasks in weeks)
    buf=BytesIO(); styles=getSampleStyleSheet(); story=[]
    def p(s,style='BodyText'): return Paragraph(escape(s),styles[style])
    for i,(topic,tasks) in enumerate(weeks):
        if i%2==0:
            if i: story.append(PageBreak())
            story.extend([p(f'CareerCompass | {total}-day learning plan','Title'),p(c+' | '+str(minutes)+' minutes/day | '+str(len(done))+'/'+str(total)+' completed'),p('Learning path: '+chosen.name),p('Languages: '+(', '.join(chosen.languages) or 'Not required for this path')),p('Tools: '+chosen.tools),p('Exploratory study plan; not a professional qualification.'),Spacer(1,8)])
        story.append(p(f'Week {i+1}: {topic}','Heading2'))
        rows=[[p('Day'),p('Learning activity'),p('Done')]]
        for j,task in enumerate(tasks):
            day=i*7+j+1; rows.append([p(str(day)),p(task),p('Yes' if day in done else '[ ]')])
        t=Table(rows,colWidths=[35,410,55],repeatRows=1); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dbeafe')),('VALIGN',(0,0),(-1,-1),'TOP'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f1f5f9')]),('BOTTOMPADDING',(0,0),(-1,-1),6)])); story.extend([t,Spacer(1,12)])
    SimpleDocTemplate(buf,pagesize=A4,leftMargin=47,rightMargin=47,topMargin=35,bottomMargin=35).build(story); return buf.getvalue()
