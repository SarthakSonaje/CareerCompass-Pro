from pathlib import Path
import csv, random, math, json
from collections import defaultdict, Counter
from datetime import datetime
import streamlit as st
import altair as alt
from careers import SKILLS, PROFILES, FIELDS
from upgrade import EXAMPLES, RESOURCES, QUESTIONS, blended, compare_models
from report_pdf import make_pdf
from career_details import DETAILS
from flexible_roadmap import build_plan, plan_pdf, tracks_for, related_languages
from skill_guidance import guidance, priority_label
BASE=Path(__file__).resolve().parent
LABELS=sorted(PROFILES)

@st.cache_data
def load():
    groups=defaultdict(list)
    with (BASE/'career_dataset.csv').open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f): groups[r['Career']].append(([int(r[s]) for s in SKILLS],r['Career']))
    rng=random.Random(42); train=[]; test=[]
    for rows in groups.values():
        rng.shuffle(rows); n=len(rows)//5; test+=rows[:n]; train+=rows[n:]
    return train,test

def predict(x,train,k=25,weighted=True):
    near=sorted((sum((a-b)**2 for a,b in zip(x,v)),i,c) for i,(v,c) in enumerate(train))[:k]
    votes=Counter()
    for d,_,c in near: votes[c]+=1/(1+math.sqrt(d)) if weighted else 1
    total=sum(votes.values())
    return sorted(((c,v/total) for c,v in votes.items()),key=lambda t:(-t[1],t[0]))

def evaluate(train,test,k,weighted):
    cm={c:Counter() for c in LABELS}
    for x,y in test: cm[y][predict(x,train,k,weighted)[0][0]]+=1
    metrics=[]
    for c in LABELS:
        tp=cm[c][c]; p=tp/max(1,sum(cm[a][c] for a in LABELS)); r=tp/max(1,sum(cm[c].values()))
        metrics.append({'Career':c,'Precision':round(p,3),'Recall':round(r,3),'F1':round(2*p*r/(p+r),3) if p+r else 0})
    return sum(cm[c][c] for c in LABELS)/len(test),cm,metrics

def gaps(x,c):
    return sorted([(s,max(0,t-v)) for s,t,v in zip(SKILLS,PROFILES[c][0],x)],key=lambda a:-a[1])

def readiness(x,c):
    t=PROFILES[c][0]; return sum(min(a,b) for a,b in zip(x,t))/sum(t)

def crossval(train,k,weighted):
    groups=defaultdict(list)
    for row in train: groups[row[1]].append(row)
    folds=[[] for _ in range(5)]
    for rows in groups.values():
        for i,row in enumerate(rows): folds[i%5].append(row)
    return [evaluate([r for j,f in enumerate(folds) if j!=i for r in f],folds[i],k,weighted)[0] for i in range(5)]

def optimize(x,c,budget):
    changed=list(x); steps=[]; target=PROFILES[c][0]
    for _ in range(budget):
        i=max(range(len(x)),key=lambda j:target[j]-changed[j])
        if changed[i]>=target[i]: break
        changed[i]+=1; steps.append(SKILLS[i])
    return changed,steps

PAGES = {
    'Home': ['Mission control'],
    'Explore careers': ['Career directory'],
    'My assessment': ['Student profile & assessment'],
    'My results': ['Recommendations', 'Skill analytics', 'Career explorer & comparison'],
    'My learning plan': ['Learning roadmap', 'Development priorities', 'What-if simulator'],
    'Reports': ['Reports & history'],
    'Career guidance': ['ML laboratory', 'Career quiz', 'Course finder', 'Feedback'],
}

def navigate(group, page=None):
    st.session_state['nav_group'] = group
    if page:
        st.session_state['sub_'+group] = page

def save_milestone(c,i):
    st.session_state[f'done_{c}_{i}']=st.session_state[f'road_{c}_{i}']

def open_field(field):
    st.session_state['directory_field']=field
    navigate('Explore careers')

def open_plan(c):
    st.session_state['road_target']=c
    navigate('My learning plan','Learning roadmap')

def show_details(c):
    role,education,progression,project,challenge=DETAILS[c]
    st.write('**What you do:** '+role)
    st.write('**Education to explore:** '+education)
    st.write('**Career progression (example):** '+progression)
    st.write('**Core skills:** '+', '.join(s for s,t in zip(SKILLS,PROFILES[c][0]) if t>=8))
    st.write('**First practical project:** '+project)
    st.write('**Common challenge:** '+challenge)
    st.caption('Pathways vary by employer and jurisdiction; verify formal qualifications independently.')

def development_section(x,c):
    st.subheader('Your professional development priorities')
    st.write('Build practical evidence of your abilities for '+c+'. Start with the highest-priority areas and review your progress weekly.')
    items=[(skill,gap) for skill,gap in gaps(x,c) if gap>0]
    if not items:
        st.success('Your self-ratings cover the illustrative targets. Focus on applying your skills in a practical project.')
    for i,(skill,gap) in enumerate(items):
        action,evidence=guidance(skill)
        with st.container(border=True,key=f"cc_development_{i}"):
            st.caption(priority_label(gap))
            st.subheader(skill)
            st.write('**What to work on:** '+action)
            st.write('**Evidence of progress:** '+evidence)
    st.write('**Career-specific project:** '+DETAILS[c][3])
    st.caption('Priorities are based on self-ratings and illustrative career profiles, not employer requirements.')
    st.button('Open your personalized development plan',key='development_'+c,on_click=open_plan,args=(c,))

def main():
    st.set_page_config(page_title='CareerCompass | Career guidance',page_icon='🧭',layout='wide',initial_sidebar_state='expanded')
    train,test=load()
    st.session_state.setdefault('skills',[5]*len(SKILLS))
    st.session_state.setdefault('history',[])
    st.session_state.setdefault('nav_group','Home')
    if st.session_state.nav_group not in PAGES:
        st.session_state.nav_group = 'Home'
    st.sidebar.title('🧭 CareerCompass')
    st.sidebar.divider()
    group=st.session_state.nav_group
    for name in PAGES:
        st.sidebar.button(name, key='nav_button_'+name, type='primary' if name==group else 'secondary', use_container_width=True, on_click=navigate,args=(name,))
    st.sidebar.divider()
    if st.session_state.history:
        st.sidebar.success('Assessment complete')
    with st.container(key='theme_dock'):
        theme=st.segmented_control('Appearance',['Dark','Light'],default='Light',key='theme_choice',label_visibility='collapsed') or 'Light'
    bg,panel,fg,accent,muted,border = {'Dark':('#101827','#19263a','#edf4ff','#2563eb','#b6c6dc','#34465e'),'Light':('#f8fbff','#ffffff','#243b53','#3478d4','#52677f','#dbe7f3')}[theme]
    soft = '#e8f1ff' if theme == 'Light' else '#24364e'
    st.markdown(f'''<style>
    :root {{color-scheme:{theme.lower()};}}
    .stApp, [data-testid="stAppViewContainer"] {{background:{bg};color:{fg};}}
    [data-testid="stSidebar"], [data-testid="stHeader"] {{background:{panel};color:{fg};}}
    [data-testid="stVerticalBlockBorderWrapper"], [data-testid="stExpander"] details {{background:{panel};border:1px solid {border};border-radius:16px;}}
    .stApp h1,.stApp h2,.stApp h3,.stApp p,.stApp label,.stApp [data-testid="stMetricValue"],.stApp summary {{color:{fg};}}
    .stApp [data-testid="stCaptionContainer"] p {{color:{muted};}}
    .stApp button[kind="secondary"], .stApp button[kind="secondaryFormSubmit"], .stApp button[kind="secondaryDownload"] {{background:{panel};color:{fg};border:1px solid {border};border-radius:10px;}}
    .stApp button[kind="primary"], .stApp button[kind="primaryFormSubmit"], .stApp button[kind="primaryDownload"] {{background:{accent};color:white;border:1px solid {accent};border-radius:10px;}}
    .stApp button[kind^="primary"] p {{color:white;}}
    .stApp button[kind^="secondary"] p {{color:{fg};}}
    .stApp [data-baseweb="input"], .stApp [data-baseweb="select"] > div, .stApp [data-baseweb="textarea"] {{background:{panel};color:{fg};border-color:{border};}}
    .stApp input {{color:{fg};}}
    /* Preserve Streamlit's native sidebar open/close controls. */
    [data-testid="stToolbarActions"], [data-testid="stDecoration"], #MainMenu, footer {{visibility:hidden;}}
    [data-testid="stSidebarCollapsedControl"], [data-testid="stSidebarCollapseButton"], [data-testid="collapsedControl"] {{visibility:visible !important; color:{fg} !important;}}
    [data-testid="stSidebarCollapsedControl"] button, [data-testid="stSidebarCollapseButton"] button, [data-testid="collapsedControl"] button {{color:{fg} !important; background:{panel} !important; border:1px solid {border};}}
    [data-testid="stHeader"] {{z-index:100;}}
    .st-key-theme_dock {{position:fixed;top:0.55rem;right:1rem;z-index:1000;width:max-content;max-width:calc(100vw - 5rem);padding:0.2rem 0.4rem;background:{panel};border:1px solid {border};border-radius:12px;}}
    .st-key-theme_dock [data-testid="stSegmentedControl"] {{margin:0;}}
    [data-testid="stAppViewerBadge"], [data-testid="stAppViewerBadgeContainer"], .viewerBadge_container__r5tak, [class*="viewerBadge_container"], [class*="viewerBadge_link"], [data-testid="stManageAppButton"] {{display:none !important;}}
    .stHorizontalBlock {{align-items:center;}}
    [class*="st-key-card_"] {{width:100%;}}
    @media(max-width:640px) {{.st-key-theme_dock {{right:0.5rem;}}}}
    [data-testid="stSidebar"] button {{text-align:left;min-height:46px;}}
    [data-testid="stSidebar"] button > div {{justify-content:flex-start;}}
    .stApp [data-testid="stSegmentedControl"] button {{background:{panel};color:{fg};border-color:{border};}}
    .stApp [data-testid="stSegmentedControl"] button[aria-pressed="true"] {{background:{accent};color:white;}}
    .stApp [data-testid="stSegmentedControl"] button[aria-pressed="true"] p {{color:white;}}
    .block-container {{max-width:1120px;padding-top:4.2rem;padding-bottom:2rem;}}

    /* Override native widget surfaces as well as their nested BaseWeb elements. */
    .stApp [data-baseweb="input"], .stApp [data-baseweb="input"] > div,
    .stApp [data-baseweb="base-input"], .stApp [data-baseweb="base-input"] > div,
    .stApp [data-baseweb="textarea"], .stApp [data-baseweb="textarea"] > div,
    .stApp [data-baseweb="select"] > div, .stApp [data-baseweb="select"] > div > div,
    .stApp input:not([type="checkbox"]):not([type="radio"]), .stApp textarea,
    [data-baseweb="popover"] [role="listbox"], [data-baseweb="menu"],
    [data-baseweb="popover"] [role="option"] {{background-color:{panel} !important;color:{fg} !important;border-color:{border} !important;}}
    .stApp [data-baseweb="select"] svg, .stApp [data-baseweb="input"] svg {{color:{fg} !important;fill:currentColor !important;}}
    .stApp input::placeholder,.stApp textarea::placeholder {{color:{muted} !important;opacity:1;}}
    [data-baseweb="popover"] [role="option"]:hover, [data-baseweb="popover"] [aria-selected="true"] {{background-color:{soft} !important;color:{fg} !important;}}
    .stApp [data-testid="stSegmentedControl"] button, .stApp [data-baseweb="button-group"] button,
    .stApp button[kind*="segmented"], .stApp button[kind*="Segmented"] {{background:{panel} !important;color:{fg} !important;border-color:{border} !important;}}
    .stApp [data-testid="stSegmentedControl"] button[aria-pressed="true"], .stApp [data-baseweb="button-group"] button[aria-pressed="true"], .stApp button[kind*="Active"][kind*="segmented"] {{background:{accent} !important;color:white !important;}}
    .stApp [data-testid="stSegmentedControl"] button p, .stApp [data-baseweb="button-group"] button p {{color:inherit !important;}}
    .stApp [data-testid="stAlert"], .stApp [data-testid="stAlert"] [data-baseweb="notification"], .stApp [data-testid="stAlert"] [role="alert"] {{background:{soft} !important;color:{fg} !important;border-radius:10px;}}
    .stApp [data-testid="stAlert"] p, .stApp [data-testid="stAlert"] svg {{color:{fg} !important;}}
    .stApp [data-testid="stBadge"], .stApp [data-testid="stBadge"] > span {{background:{soft} !important;color:{fg} !important;}}
    .stApp [data-testid="stProgress"] [role="progressbar"] > div {{background-color:{border} !important;}}
    .stApp [data-testid="stProgress"] [role="progressbar"] > div > div {{background-color:{accent} !important;}}
    .stApp [data-testid="stCheckbox"] label > span:first-child {{background-color:{panel};border-color:{muted};}}
    .stApp [data-testid="stCheckbox"] label:has(input:checked) > span:first-child {{background-color:{accent};}}
    .stApp [data-testid="stSidebarCollapseButton"] svg, .stApp [data-testid="stSidebarCollapsedControl"] svg, [data-testid="stSidebarCollapsedControl"] svg {{color:{fg} !important;fill:currentColor !important;}}
    [data-testid="stAppViewerBadge"], [data-testid="stAppViewerBadgeContainer"], [data-testid="stManageAppButton"], [data-testid="stManageApp"], [class*="viewerBadge"], [class*="manageApp"], button[aria-label="Manage app"], button[title="Manage app"] {{display:none !important;}}

    [class*="viewerBadge"], [class*="ViewerBadge"], [data-testid*="ViewerBadge"], [data-testid*="viewerBadge"], [class*="profileBadge"], [data-testid="stAppCreatorBadge"] {{display:none !important;visibility:hidden !important;}}
    [data-testid="stApp"], .stApp {{ --background-color:{bg}; --secondary-background-color:{panel}; --text-color:{fg}; --primary-color:{accent}; }}
    [data-baseweb="select"] > div, [data-baseweb="select"] > div > div, [data-baseweb="select"] > div > div > div, [data-baseweb="input"], [data-baseweb="base-input"] {{background:{panel} !important; color:{fg} !important; border-color:{border} !important;}}
    [data-baseweb="select"] svg {{background:transparent !important;color:{fg} !important;}}
    [data-testid="stExpander"] summary, [data-testid="stExpander"] summary > div, [data-testid="stExpander"] summary:hover {{background:{panel} !important;color:{fg} !important;}}
    [data-testid="stAlert"] div, [data-testid="stAlertContainer"], [data-testid="stAlertContainer"] div {{background:{soft} !important;color:{fg} !important;}}
    [data-testid="stSegmentedControl"] button, [data-testid="stButtonGroup"] button, button[kind^="segmented"], button[kind^="pills"] {{background:{panel} !important;color:{fg} !important;border-color:{border} !important;}}
    [data-testid="stButtonGroup"] button[aria-pressed="true"], button[kind="segmented_controlActive"], button[kind="pillsActive"] {{background:{accent} !important;color:white !important;}}
    [data-testid="stButtonGroup"] button p {{color:inherit !important;}}
    [data-testid="stSidebarCollapseButton"] button, [data-testid="stSidebarCollapsedControl"] button {{color:{fg} !important;}}
    [data-baseweb="tag"] {{background:{soft} !important;color:{fg} !important;}}

    /* Consistent contrast for both themes, including nested widget surfaces. */
    .stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] * {{color:{muted} !important;opacity:1 !important;}}
    .stApp [data-testid="stVerticalBlockBorderWrapper"], .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] [data-testid="stBadge"]) {{border-color:{border};}}
    .stApp [data-testid="stVerticalBlockBorderWrapper"] {{background:{panel} !important;box-shadow:0 3px 14px #14243a0c;}}
    .stApp [data-baseweb="select"] div {{background-color:{panel} !important;color:{fg} !important;}}
    .stApp [data-baseweb="select"] svg {{color:{accent} !important;fill:currentColor !important;}}
    .stApp [data-testid="stBadge"], .stApp [data-testid="stBadge"] * {{background:{soft} !important;color:{fg} !important;opacity:1 !important;}}
    .cc-label {{display:inline-block;padding:0.38rem 0.8rem;border-radius:999px;font-size:0.78rem;font-weight:700;letter-spacing:0.035em;background:{soft};color:{fg} !important;border:1px solid {border};}}
    .cc-direction {{display:inline-block;background:{accent};color:#ffffff !important;font-size:0.85rem;font-weight:750;letter-spacing:0.08em;padding:0.65rem 1rem;border-radius:10px;box-shadow:0 4px 12px #2563eb30;margin-bottom:0.5rem;}}
    .stApp button[kind^="secondary"] {{background:{panel} !important;color:{fg} !important;border:1px solid {border} !important;}}
    .stApp button[kind^="secondary"]:hover {{background:{soft} !important;border-color:{accent} !important;}}
    [data-testid="stSidebarCollapseButton"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] {{color:{fg} !important;opacity:1 !important;}}
    [data-testid="stSidebarCollapseButton"] *, [data-testid="stSidebarCollapsedControl"] *, [data-testid="collapsedControl"] * {{color:{fg} !important;opacity:1 !important;}}
    [data-testid="stSidebarCollapseButton"] svg, [data-testid="stSidebarCollapsedControl"] svg, [data-testid="collapsedControl"] svg {{fill:currentColor !important;}}
    </style>''',unsafe_allow_html=True)
    if theme == 'Light':
        st.markdown("""<style>
        :root, .stApp, [data-testid="stApp"] {color-scheme:light; --background-color:#f8fbff; --secondary-background-color:#ffffff; --text-color:#243b53; --primary-color:#3478d4;}
        [data-testid="stSidebar"] {background:#f0f6ff !important;}
        [data-testid="stHeader"] {background:#f8fbff !important;}
        .stApp [data-baseweb="select"], .stApp [data-baseweb="select"] *, .stApp [data-baseweb="input"] *, .stApp [data-baseweb="base-input"] *, .stApp [data-baseweb="textarea"] * {background-color:#ffffff !important;color:#243b53 !important;border-color:#dbe7f3 !important;}
        .stApp [data-baseweb="select"] svg {color:#3478d4 !important;fill:currentColor !important;}
        [data-baseweb="popover"], [data-baseweb="popover"] [role="listbox"], [data-baseweb="menu"], [data-baseweb="menu"] *, [role="option"] {background-color:#ffffff !important;color:#243b53 !important;}
        [role="option"]:hover, [role="option"][aria-selected="true"] {background:#e8f1ff !important;}
        .stApp [data-testid="stBadge"], .stApp [data-testid="stBadge"] *, .stApp span[data-baseweb="tag"] {background:#e8f1ff !important;color:#245da8 !important;}
        .stApp [data-testid="stVerticalBlockBorderWrapper"], .stApp [data-testid="stVerticalBlockBorderWrapper"] > div, .stApp [data-testid="stExpander"] details, .stApp [data-testid="stForm"] {background:#ffffff !important;border-color:#dbe7f3 !important;}
        /* Light-mode cards: support both current and older Streamlit container DOMs. */
        .stApp [data-testid="stVerticalBlockBorderWrapper"],
        .stApp [data-testid="stVerticalBlock"][style*="border"],
        .stApp [class*="st-key-card_"],
        .stApp [class*="st-key-cc_development_"] {
            background:#ffffff !important; border:1px solid #cbdcf0 !important;
            border-radius:16px !important; padding:1rem 1.2rem !important;
            box-shadow:0 3px 12px rgba(60,100,150,.08) !important;
            box-sizing:border-box;
        }
        .stApp [class*="st-key-cc_development_"] {
            background:#f0f7ff !important; border:1px solid #bfd6f1 !important;
            border-left:4px solid #83b5ed !important;
        }
        .stApp [class*="st-key-cc_development_"] [data-testid="stCaptionContainer"] p {
            color:#35649a !important;font-weight:600;
        }
        .stApp [data-testid="stTable"] th {background:#eaf3ff !important;color:#243b53 !important;}
        .stApp [data-testid="stTable"] td {background:#ffffff !important;color:#243b53 !important;border-color:#dbe7f3 !important;}
        .stApp [data-testid="stMetric"] {background:#f0f6ff;border-radius:12px;padding:12px;}
        .stApp .cc-label.cc-top {background:#dcfce7 !important;color:#166534 !important;border:1px solid #bbf7d0 !important;}
        .stApp .cc-label.cc-option {background:#ede9fe !important;color:#5b21b6 !important;border:1px solid #ddd6fe !important;}
        .stApp .cc-label.cc-plan {background:#e0f2fe !important;color:#075985 !important;border:1px solid #bae6fd !important;}
        .stApp .cc-direction {background:#e4efff !important;color:#245da8 !important;box-shadow:none;letter-spacing:.02em;text-transform:none;}
        .stApp button[kind^="primary"] {background:#3478d4 !important;border-color:#3478d4 !important;color:white !important;}
        .stApp button[kind^="primary"]:hover {background:#2868bd !important;}
        .stApp [data-testid="stButtonGroup"] button[aria-pressed="true"], .stApp button[kind="segmented_controlActive"], .stApp button[kind="pillsActive"] {background:#e0edff !important;color:#245da8 !important;border-color:#a9c9f5 !important;}
        .stApp [data-testid="stButtonGroup"] button[aria-pressed="true"] p {color:#245da8 !important;}

        /* Shared card system for every page, including native forms and expanders. */
        .stApp [class*="st-key-card_"], .stApp [class*="st-key-cc_development_"] {
            background:#ffffff !important; border:1px solid #c4d8ee !important;
            border-radius:16px !important; padding:1rem 1.25rem !important;
            box-shadow:0 3px 12px rgba(60,100,150,.08) !important;
        }
        .stApp [class*="st-key-card_group_"], .stApp [class*="st-key-cc_development_"] {background:#f0f7ff !important;}
        .stApp [data-testid="stExpander"] details, .stApp [data-testid="stForm"] {
            background:#ffffff !important; border:1px solid #c4d8ee !important;
            border-radius:14px !important; box-shadow:0 3px 10px rgba(60,100,150,.07) !important;
        }
        .stApp [data-testid="stExpander"] summary, .stApp [data-testid="stExpander"] summary > div {background:#edf5ff !important; color:#243b53 !important; border-radius:12px !important;}
        .stApp [data-testid="stMetric"] {background:#eef6ff !important; border:1px solid #d1e2f5 !important; border-radius:12px !important; padding:12px !important;}
        .stApp [data-testid="stTable"], .stApp [data-testid="stDataFrame"], .stApp [data-testid="stVegaLiteChart"], .stApp [data-testid="stArrowVegaLiteChart"] {background:#ffffff !important; border:1px solid #d1e2f5 !important; border-radius:12px !important; padding:8px !important; box-sizing:border-box;}

        /* Global light-mode form controls, including BaseWeb end adornments. */
        .stApp :is([data-baseweb="select"], [data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"]) {
            background:#ffffff !important; border-color:#a9c9e9 !important; box-shadow:none !important;
        }
        .stApp :is([data-baseweb="select"] > div, [data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="base-input"]) {
            border:1px solid #a9c9e9 !important; border-radius:10px !important; overflow:hidden;
        }
        .stApp :is([data-baseweb="select"], [data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"]) * {
            background:#ffffff !important; border-color:#a9c9e9 !important; box-shadow:none !important; color:#243b53 !important;
        }
        .stApp [data-baseweb="select"] > div > div:last-child,
        .stApp [data-baseweb="select"] [data-baseweb="icon"],
        .stApp [data-baseweb="select"] button,
        .stApp [data-baseweb="select"] [role="button"],
        .stApp [data-baseweb="input"] button,
        .stApp [data-baseweb="base-input"] button,
        .stApp [data-testid="stNumberInput"] button {
            background:#e3f0ff !important; color:#2865a5 !important; border-color:#a9c9e9 !important;
        }
        .stApp [data-baseweb="select"] svg, .stApp [data-baseweb="input"] svg {
            background:transparent !important; color:#2865a5 !important; fill:currentColor !important;
        }
        .stApp :is([data-baseweb="select"] > div, [data-baseweb="input"], [data-baseweb="textarea"]):focus-within {
            border-color:#679edb !important; box-shadow:0 0 0 3px #dcecff !important;
        }
        .stApp [data-baseweb="tag"], .stApp [data-baseweb="tag"] * {background:#e3f0ff !important;color:#2865a5 !important;}
        [data-baseweb="popover"], [data-baseweb="popover"] > div, [data-baseweb="menu"], [role="listbox"] {
            background:#ffffff !important; border-color:#a9c9e9 !important; color:#243b53 !important;
        }
        [role="option"]:hover, [role="option"][aria-selected="true"], [role="option"]:focus {background:#e3f0ff !important;color:#243b53 !important;}
        .stApp [data-testid="stTooltipIcon"] svg {color:#527aa5 !important;fill:currentColor !important;}
        /* Final light control override: paint the actual BaseWeb control and end adornment. */
        html body [data-testid="stSelectbox"] [data-baseweb="select"] > div,
        html body [data-testid="stMultiSelect"] [data-baseweb="select"] > div {
            background: #ffffff !important; border: 1px solid #a8c9ed !important;
            outline: none !important; box-shadow: none !important; border-radius: 10px !important;
        }
        html body [data-baseweb="select"] > div > div:last-child,
        html body [data-baseweb="select"] > div > div:last-child > div,
        html body [data-baseweb="select"] > div > div:last-child > span {
            background: #e5f1ff !important; color: #2865a5 !important;
            border-color: #a8c9ed !important; box-shadow: none !important;
        }
        html body [data-baseweb="select"] > div:focus-within {
            border: 1px solid #79a9df !important; box-shadow: 0 0 0 2px #dcecff !important;
        }
        html body [data-baseweb="select"] svg {background:transparent !important; color:#2865a5 !important; fill:currentColor !important;}
        </style>""",unsafe_allow_html=True)
    k, weighted = 25, True
    x=st.session_state.skills; ranked=predict(x,train,k,weighted); best=ranked[0][0]
    if len(PAGES[group])>1:
        page=st.segmented_control('Choose a view',PAGES[group],default=PAGES[group][0],key='sub_'+group,label_visibility='collapsed') or PAGES[group][0]
    else:
        page=PAGES[group][0]
    if page!='Mission control':
        st.title({'Student profile & assessment':'Tell us about your skills','Recommendations':'Your career recommendations','Skill analytics':'Understand your skill gaps','Career explorer & comparison':'Compare career paths','Learning roadmap':'Your learning roadmap','Development priorities':'Plan your skill improvements','What-if simulator':'Explore future possibilities','Reports & history':'Your reports','ML laboratory':'Your career guidance hub','Career directory':'Explore career opportunities','Career quiz':'Knowledge check','Course finder':'Learning resources','Feedback':'Feedback and privacy'}[page])
        if group in ('My results','My learning plan','Reports') and not st.session_state.history:
            st.info('You are viewing example ratings. Complete your assessment for personalized results.')
            st.button('Complete my assessment',on_click=navigate,args=('My assessment',),key='assessment_prompt')
    if page=='Mission control':
        with st.container(border=True,key="card_section_1"):
            st.markdown('<span class="cc-direction">Find your direction</span>', unsafe_allow_html=True)
            st.title('Discover your potential. Design your future.')
            st.write('Explore what different careers actually involve, discover your strengths and turn your next step into a practical learning plan.')
            left,right=st.columns(2)
            left.button('Start my career journey →',type='primary',on_click=navigate,args=('My assessment',),use_container_width=True)
            right.button('Explore career opportunities →',on_click=navigate,args=('Explore careers',),use_container_width=True)
        st.divider()
        st.subheader('How it works')
        for num,title,desc in [(1,'Assess your skills','Rate your skills at your own pace.'),(2,'Discover careers','Explore your top matches and the reasons behind them.'),(3,'Build your plan','Identify skill gaps and follow a learning roadmap.')]:
            with st.container(border=True,key=f"card_step_{num}"):
                text_col, action_col = st.columns([3, 1], vertical_alignment="center")
                with text_col:
                    st.caption(f'STEP {num:02}'); st.subheader(title); st.write(desc)
                with action_col:
                    st.button(['Start assessment','Explore results','Open learning plan'][num-1],key=f'home_step_{num}',on_click=navigate,args=(['My assessment','My results','My learning plan'][num-1],),use_container_width=True)
        st.divider()
        if st.session_state.history:
            st.subheader('Continue your journey')
            st.metric('Leading career suggestion',best)
            st.button('View my results',on_click=navigate,args=('My results','Recommendations'))
        st.subheader('Find a field that interests you')
        for i,field in enumerate(sorted(set(FIELDS.values()))):
            with st.container(border=True,key=f"card_field_{i}"):
                text_col, action_col = st.columns([3, 1], vertical_alignment="center")
                with text_col:
                    st.subheader(field)
                    st.write(' · '.join(c for c in LABELS if FIELDS[c]==field)[:180])
                with action_col:
                    st.button('Explore '+field,key='field_'+field,on_click=open_field,args=(field,),use_container_width=True)
    elif page=='Career directory':
        with st.container(border=True,key="card_group_0"):
            field=st.selectbox('Career field',['All sectors']+sorted(set(FIELDS.values())),key='directory_field')
            query=st.text_input('Search careers',placeholder='Try design, engineering or science')
            available=[c for c in LABELS if (field=='All sectors' or FIELDS[c]==field) and query.lower() in (c+' '+FIELDS[c]).lower()]
        if not available: st.info('No careers found. Try a different search.')
        for c in available:
            with st.expander(c+' · '+FIELDS[c]):
                show_details(c)
                st.button('Build a plan for '+c,key='directory_'+c,on_click=open_plan,args=(c,))
    elif page=='Student profile & assessment':
        st.write('Rate each skill from 0 (no experience) to 10 (advanced). Your answers are used to suggest careers.')
        with st.form('assessment'):
            st.text_input('Display name (optional)',key='student_name'); st.selectbox('Education level',['School','Undergraduate','Postgraduate','Other'],key='education')
            st.divider()
            st.subheader('Your interests')
            st.multiselect('Career fields you enjoy',sorted(set(FIELDS.values())),key='interests')
            st.selectbox('Which activity interests you most?',['Building applications','Analyzing data','Designing interfaces','Troubleshooting systems','Helping people','Scientific research','Teaching','Writing and media','Building physical structures','Managing finances'],key='quiz')
            st.divider()
            st.subheader('Your skill ratings')
            values=[]
            for title,indices in [('Technology and analytical skills',range(0,10)),('Science and practical skills',range(10,14)),('People and professional skills',range(14,22))]:
                with st.expander(title,expanded=True):
                    cols=st.columns(2)
                    for j,i in enumerate(indices):
                        choice=cols[j%2].selectbox(SKILLS[i], ['Not sure']+list(range(11)),index=x[i]+1 if st.session_state.history else 0,key='skill_'+SKILLS[i],help=f'Example: {EXAMPLES[i]}. 0 = no experience; 5 = can do with help; 10 = can do independently at an advanced level.')
                        values.append(choice)
            st.caption('Not sure answers use a neutral rating of 5; revisit them after practice.')
            if st.form_submit_button('Save assessment and view next step',type='primary'):
                st.session_state['answered_count']=sum(v!='Not sure' for v in values); values=[5 if v=='Not sure' else v for v in values]; st.session_state['saved_interests']=list(st.session_state.interests); st.session_state.skills=values; st.session_state.history.append({'Time':datetime.now().isoformat(timespec='seconds'),'Skills':values,'K':k,'Weighted':weighted,'Results':predict(values,train,k,weighted)[:3]}); st.success('Assessment saved.')
        if st.session_state.history:
            st.progress(st.session_state.get('answered_count',22)/22,text=f"{st.session_state.get('answered_count',22)}/22 skills rated confidently")
            st.button('View my career recommendations →',type='primary',on_click=navigate,args=('My results','Recommendations'))
    elif page=='Recommendations':
        with st.container(border=True,key="card_group_1"):
            st.subheader('Skills and interests shortlist')
            st.table([{'Career':c,'Combined score':f'{v:.1%}','Interest match':FIELDS[c] in st.session_state.get('saved_interests',[])} for c,v in blended(ranked,st.session_state.get('saved_interests',[]))[:3]])
            st.caption('With interests selected: 80% KNN vote share + 20% selected field indicator. This is a heuristic, not a probability. The original ML results below remain separate.')
        if not any(x): st.warning('Start with introductory skills before interpreting predictions.')
        for rank,(c,p) in enumerate(ranked[:3],1):
            with st.container(border=True,key=f"card_result_{rank}"):
                st.markdown(f'<span class="cc-label cc-{"top" if rank==1 else "option"}">{"TOP SUGGESTION" if rank==1 else f"OPTION {rank:02}"}</span>', unsafe_allow_html=True); st.subheader(c); st.metric('Model vote share',f'{p:.1%}'); st.progress(p); st.write(DETAILS[c][0])
        st.caption('Model support is based on synthetic examples, not a probability of career success.')
        for c,p in ranked[:3]:
            with st.container(border=True,key=f"card_section_2_{c}"):
                st.subheader(c)
                show_details(c)
                targets=PROFILES[c][0]
                strengths=[skill for skill,v,t in zip(SKILLS,x,targets) if t>=7 and v>=t]
                st.write('**Relevant strengths:** '+(', '.join(strengths) or 'No high-priority target fully covered yet.'))
                st.write('**Next skills to develop:** '+(', '.join(skill for skill,g in gaps(x,c) if g>0) or 'Review core skills.'))
                st.button('Build my plan for '+c,key='result_'+c,on_click=open_plan,args=(c,))
        st.button('Build my learning plan →',type='primary',on_click=navigate,args=('My learning plan','Learning roadmap'))
        with st.expander('Why these careers? View prediction evidence'):
            st.subheader('Why this suggestion?'); st.write('The model compares your skill ratings with labeled examples using Euclidean distance. Nearby examples vote for career labels.')
            st.table([{'Skill':s,'Your rating':v,'Illustrative target':t,'Absolute difference':abs(v-t)} for s,v,t in zip(SKILLS,x,PROFILES[best][0])])
            st.caption('The target comparison explains profile similarity, not causal feature importance.')
            st.subheader('Prediction evidence: closest training examples')
            nearest=sorted((sum((a-b)**2 for a,b in zip(x,v)),i,c) for i,(v,c) in enumerate(train))[:min(k,10)]
            st.dataframe([{'Training row':i+1,'Career':c,'Euclidean distance':round(math.sqrt(d),3),'Vote weight':round(1/(1+math.sqrt(d)) if weighted else 1,3)} for d,i,c in nearest])

    elif page=='Skill analytics':
        with st.container(border=True,key="card_group_2"):
            c=st.selectbox('Career target',LABELS,index=LABELS.index(best)); st.metric('Illustrative readiness index',f'{readiness(x,c):.0%}')
            st.bar_chart([{'Skill':s,'Current':v,'Target':t} for s,v,t in zip(SKILLS,x,PROFILES[c][0])],x='Skill',y=['Current','Target'])
        development_section(x,c)
        with st.container(border=True,key="card_group_3"):
            st.subheader('Next milestones')
            for skill,gap in gaps(x,c)[:3]:
                if gap: st.write(f'• Practice {skill}: aim to close the illustrative {gap}-point gap.')
            st.write('Portfolio milestone: '+DETAILS[c][3])
    elif page=='Career explorer & comparison':
        with st.container(border=True,key="card_group_4"):
            field=st.selectbox('Explore a sector',['All sectors']+sorted(set(FIELDS.values())))
            available=[c for c in LABELS if field=='All sectors' or FIELDS[c]==field]
            selected=st.multiselect('Compare careers',available,default=available[:2])
        for i,c in enumerate(selected):
            with st.container(border=True,key=f'card_compare_{i}'):
                st.subheader(c); st.write(PROFILES[c][1]); st.progress(readiness(x,c),text='Illustrative readiness')
        with st.container(border=True,key="card_group_5"):
            if selected: st.table([{'Skill':s,**{c:PROFILES[c][0][i] for c in selected}} for i,s in enumerate(SKILLS)])
    elif page=='What-if simulator':
        with st.container(border=True,key="card_group_6"):
            cols=st.columns(2); changed=[cols[i%2].slider(s,0,10,x[i],key='sim_'+s) for i,s in enumerate(SKILLS)]
            before=dict(ranked); after=dict(predict(changed,train,k,weighted)); st.bar_chart([{'Career':c,'Before':before.get(c,0),'After':after.get(c,0)} for c in LABELS],x='Career',y=['Before','After']); st.write('Simulated top career:',max(after,key=after.get)); st.caption('Simulation does not change your saved assessment.')
    elif page=='Development priorities':
        with st.container(border=True,key="card_group_7"):
            c=st.selectbox('Choose a target career',LABELS,index=LABELS.index(best))
        development_section(x,c)
    elif page=='Learning roadmap':
        with st.container(border=True,key="card_group_8"):
            c=st.selectbox('Target career',LABELS,index=LABELS.index(best),key='road_target'); priority=[s for s,g in gaps(x,c) if g][:3]
            minutes=st.select_slider('Daily study time (minutes)',options=[30,45,60,90,120],value=60,key='plan_minutes')
            duration=st.selectbox('How long would you like to study?', ['3 months','6 months','1 year','2 years','3 years','4 years','Custom duration'],key='road_duration')
            months=st.slider('Number of months',3,48,12,key='custom_plan_months') if duration=='Custom duration' else {'3 months':3,'6 months':6,'1 year':12,'2 years':24,'3 years':36,'4 years':48}[duration]
            days=round(months*365/12) if months!=3 else 90
            st.caption('Choose a pace that fits your schedule. Longer plans add practice and review, not formal qualifications. Maximum: 48 months.')
        paths=tracks_for(c)
        with st.container(border=True,key="card_section_roadmap_languages"):
            st.subheader('Choose your learning path')
            selected_name=st.selectbox('Specialization / technology stack', [t.name for t in paths],key=f'road_track_{c}')
            chosen=next(t for t in paths if t.name==selected_name)
            st.write('**Languages in this path:** '+(', '.join(chosen.languages) or 'Programming is not required for this path.'))
            other=[lang for lang in related_languages(c) if lang not in chosen.languages]
            if other:
                st.write('**Other relevant languages to explore:** '+', '.join(other))
            st.write('**Tools and technologies:** '+chosen.tools)
            st.write('**Project goal:** '+chosen.project)
            st.caption(chosen.outcome+' Choose one path at a time; you can explore the alternatives later.')
        weeks=build_plan(c,priority,chosen.project,days,selected_track=chosen)
        progress=st.session_state.setdefault('daily_plan_progress',{})
        done=progress.setdefault((c,selected_name,months),set())
        with st.container(border=True,key="card_section_3"):
            st.markdown(f'<span class="cc-label cc-plan">{months}-MONTH PLAN</span>', unsafe_allow_html=True)
            st.subheader(c)
            a,b,d=st.columns(3)
            a.metric('Days completed',f'{len(done)}/{days}'); b.metric('Days remaining',days-len(done)); d.metric('Study hours planned',f'{days*minutes/60:g}')
            st.progress(len(done)/days)
            st.write('**Learning focus:** '+(', '.join(chosen.languages) or chosen.name))
            if priority:
                st.caption('Assessment skill gaps (from the original skill questionnaire): '+', '.join(priority)+'. These are separate from the technology stack you selected.')
            st.caption('Progress is saved for this session only. Suggested learning activities are not a professional qualification.')
        if st.button('Prepare learning plan PDF',key=f'prepare_{c}_{selected_name}_{months}'):
            st.session_state['prepared_roadmap']=(c,selected_name,months,minutes,frozenset(done),plan_pdf(c,weeks,done,minutes,selected_track=chosen))
        prepared=st.session_state.get('prepared_roadmap')
        if prepared and prepared[:5]==(c,selected_name,months,minutes,frozenset(done)):
            st.download_button('Download / print learning plan (PDF)',prepared[5],file_name=f'CareerCompass_{c.replace(chr(32),chr(95)).replace(chr(47),chr(45))}_{months}_month_plan.pdf',mime='application/pdf',type='primary')
        st.caption('Open the downloaded PDF and press Ctrl+P to print.')
        blocks=list(range(0,len(weeks),4))
        start=st.selectbox('Choose learning weeks',blocks,format_func=lambda n:f'Weeks {n+1}–{min(n+4,len(weeks))}',key=f'plan_block_{c}_{selected_name}_{months}')
        end=min(start+4,len(weeks))
        for i in range(start,end):
            topic,tasks=weeks[i]; count=sum(i*7+j+1 in done for j in range(len(tasks)))
            with st.expander(f'Week {i+1} | {topic} | {count}/{len(tasks)} completed',expanded=i==start):
                name,url=RESOURCES[FIELDS[c]]
                st.markdown(f'Learning resource directory: [{name}]({url}) — search for {topic}.')
                st.write('**Weekly assignment:** '+tasks[min(4,len(tasks)-1)])
                for j,task in enumerate(tasks):
                    day=i*7+j+1; key=f'daily_{c}_{selected_name}_{months}_{day}'
                    def update_day(day=day,key=key,done=done):
                        if st.session_state[key]: done.add(day)
                        else: done.discard(day)
                    st.checkbox(f'Day {day} · {task}',value=day in done,key=key,on_change=update_day)
                st.progress(count/len(tasks))
                st.caption('Daily routine: study, practice and write a short reflection within your selected time budget.')
        st.subheader('Make your plan more personal')
        with st.container(border=True,key="card_left_"+group.replace(" ","_")):
            text_col, action_col = st.columns([3, 1], vertical_alignment="center")
            with text_col:
                st.subheader('Prioritize your skills')
                st.write('Discover practical learning activities and evidence of progress for your target career.')
            with action_col:
                st.button('View development priorities →',on_click=navigate,args=('My learning plan','Development priorities'),use_container_width=True)
        with st.container(border=True,key="card_right_"+group.replace(" ","_")):
            text_col, action_col = st.columns([3, 1], vertical_alignment="center")
            with text_col:
                st.subheader('Explore a future scenario')
                st.write('See how changing skill ratings affects your recommendations.')
            with action_col:
                st.button('Open simulator →',on_click=navigate,args=('My learning plan','What-if simulator'),use_container_width=True)
        st.button('View my report →',on_click=navigate,args=('Reports',),type='primary')
    elif page=='Career quiz':
        st.write('A short general knowledge check, separate from career scores.')
        with st.form('knowledge_quiz'):
            answers=[]
            for i,(skill,q,opts,correct) in enumerate(QUESTIONS):
                with st.container(border=True,key=f'card_quiz_{i}'):
                    answers.append(st.radio(q,opts,index=None,key=f'knowledge_{i}'))
            if st.form_submit_button('Check answers'):
                st.metric('Correct answers',f'{sum(a==opts[correct] for a,(_,_,opts,correct) in zip(answers,QUESTIONS))}/{len(QUESTIONS)}')
                for a,(skill,q,opts,correct) in zip(answers,QUESTIONS): st.write(f'{skill}: correct answer — {opts[correct]}')
    elif page=='Course finder':
        with st.container(border=True,key="card_group_9"):
            c=st.selectbox('Choose a career',LABELS)
            name,url=RESOURCES[FIELDS[c]]
            st.markdown(f'Explore introductory learning at [{name}]({url}).')
            st.write(PROFILES[c][1]); st.subheader('Suggested portfolio project'); st.write(DETAILS[c][3])
            st.caption('Resource directories may include paid options; availability has not been verified.')
    elif page=='Feedback':
        with st.container(border=True,key="card_group_10"):
            st.write('Share feedback without including names or sensitive information.')
            rating=st.slider('Usefulness',1,5,3); comment=st.text_area('Suggestions')
            st.download_button('Export feedback to share with project team',json.dumps({'rating':rating,'comment':comment}), 'feedback.json')
            st.caption('Feedback is exported locally, not submitted to a server. Assessment history and progress are session-only. Optional display names appear in reports. This academic prototype is not professional career advice.')
    elif page=='ML laboratory':
        st.write('Turn your recommendations into informed decisions. Explore the work, qualifications and practical next steps before choosing a direction.')
        if st.session_state.history:
            with st.container(border=True,key="card_section_4"):
                st.caption('YOUR TOP SUGGESTION')
                st.subheader(best)
                show_details(best)
                st.button('Build my learning plan',type='primary',on_click=open_plan,args=(best,))
        else:
            st.info('Complete your assessment to see personalized guidance here.')
            st.button('Start assessment',type='primary',on_click=navigate,args=('My assessment',))
        with st.container(border=True,key="card_left_"+group.replace(" ","_")):
            text_col, action_col = st.columns([3, 1], vertical_alignment="center")
            with text_col:
                st.subheader('Compare your options')
                st.write('Compare responsibilities, education and skills before committing to a career.')
            with action_col:
                st.button('Explore careers',on_click=navigate,args=('Explore careers',),use_container_width=True)
        with st.container(border=True,key="card_right_"+group.replace(" ","_")):
            text_col, action_col = st.columns([3, 1], vertical_alignment="center")
            with text_col:
                st.subheader('Try a small project')
                st.write('Choose a practical activity, reflect on what you enjoyed and ask a mentor for feedback.')
            with action_col:
                st.button('See learning activities',on_click=navigate,args=('My learning plan','Learning roadmap'),use_container_width=True)
        st.subheader('Frequently asked questions')
        for q,answer in [('Does my top suggestion decide my future?','No. Use it as a starting point alongside your interests, qualifications and real-world experience.'),('Can I explore a different career?','Yes. You can browse every career and choose a different learning plan.'),('How are suggestions generated?','The Python K-nearest neighbors model compares your self-rated skills with synthetic example profiles. It is not a validated career aptitude test.')]:
            with st.expander(q): st.write(answer)
        with st.expander('Academic model evaluation (for project reviewers)'):
            st.write('These checks measure how well the model classifies synthetic examples, not how accurately it predicts real career success.')
            if st.button('Compare four ML algorithms'):
                with st.spinner('Training and evaluating models...'):
                    st.session_state['comparison']=compare_models(train,test)
            if 'comparison' in st.session_state:
                st.dataframe(st.session_state['comparison'],hide_index=True)
                st.caption('Same held-out synthetic test split; macro-averaged metrics. Benchmark KNN uses standard distance weights, unlike the app custom voting rule.')
            if st.button('Check model performance'):
                with st.spinner('Evaluating example profiles...'):
                    a,_,_=evaluate(train,test,k,weighted)
                st.session_state['guidance_accuracy']=a
            if 'guidance_accuracy' in st.session_state:
                st.metric('Synthetic test accuracy',f"{st.session_state['guidance_accuracy']:.1%}")
                st.write('Percentage of held-out synthetic profiles classified correctly.')
            if st.button('Check consistency across five groups'):
                with st.spinner('Checking consistency...'):
                    st.session_state['guidance_cv']=crossval(train,k,weighted)
            if 'guidance_cv' in st.session_state:
                scores=st.session_state['guidance_cv']
                st.metric('Average cross-validation accuracy',f'{sum(scores)/len(scores):.1%}')
                st.table([{'Group':i+1,'Accuracy':f'{v:.1%}'} for i,v in enumerate(scores)])
    else:
        st.write('Review your career suggestions and keep a copy of your learning priorities.')
        priority = [(skill, gap) for skill, gap in gaps(x, best) if gap > 0]
        with st.container(border=True,key="card_section_5"):
            st.caption('CURRENT CAREER REPORT')
            st.subheader(best)
            left, right = st.columns(2)
            left.metric('Model vote share', f'{ranked[0][1]:.1%}')
            right.metric('Target skill coverage', f'{readiness(x, best):.0%}')
            st.progress(ranked[0][1])
            st.write(PROFILES[best][1])
        with st.container(border=True,key="card_group_11"):
            st.subheader('Career recommendations')
            st.table([{'Rank': i, 'Career': c, 'Model support': f'{v:.1%}'} for i, (c,v) in enumerate(ranked[:3], 1)])
        development_section(x,best)
        st.download_button('Download professional PDF report', make_pdf(st.session_state.get('student_name',''),x,ranked,SKILLS,PROFILES,priority,k,weighted), 'CareerCompass_Report.pdf', mime='application/pdf',type='primary')
        st.divider()
        st.subheader('Assessment history')
        history = st.session_state.history
        if history:
            rows = []
            for i, entry in enumerate(history, 1):
                career, vote = entry['Results'][0]
                rows.append({'Assessment': i, 'Date and time': entry['Time'].replace('T', ' '), 'Top recommendation': career, 'Model support': f'{vote:.1%}'})
            st.dataframe(rows, hide_index=True, use_container_width=True)
            with st.expander('View saved assessment details'):
                choice = st.selectbox('Choose assessment', list(range(len(history))), format_func=lambda i: f'Assessment {i+1}')
                entry = history[choice]
                st.table([{'Skill': skill, 'Rating': f'{value}/10'} for skill,value in zip(SKILLS,entry['Skills'])])
                st.table([{'Career': c, 'Model support': f'{v:.1%}'} for c,v in entry['Results']])
            import io
            buffer = io.StringIO()
            writer = csv.DictWriter(buffer, fieldnames=list(rows[0]))
            writer.writeheader(); writer.writerows(rows)
            st.download_button('Export history as CSV', buffer.getvalue(), 'assessment_history.csv', mime='text/csv')
            with st.expander('Technical export (optional)'):
                st.download_button('Export full assessment data', json.dumps(history, indent=2), 'assessment_history.json', mime='application/json')
        else:
            st.info('No saved assessments yet. Complete your skill assessment to build your history.')
        st.caption('History is kept only during the current session unless exported.')

    if page=='ML laboratory':
        st.caption('Academic prototype using synthetic data. Model vote shares and readiness indices are illustrative, not validated career assessments.')

if __name__=='__main__': main()
