from pathlib import Path
import csv, random, math, json
from copy import deepcopy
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
from meridian_theme import NAV_ICONS, FIELD_ICONS, BRAND_HTML, HERO_PREVIEW, theme_css, themed_bar_chart
from smart_assessment import render_assessment, assessment_pdf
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

def skill_distance(x, v, known=None):
    """Use only observed dimensions for partial profiles; retain full KNN otherwise."""
    if known is None or not known:
        return sum((a-b)**2 for a,b in zip(x,v))
    return sum((x[i]-v[i])**2 for i in known)*len(x)/len(known)

def predict(x,train,k=25,weighted=True,known=None):
    near=sorted((skill_distance(x,v,known),i,c) for i,(v,c) in enumerate(train))[:k]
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

def save_hybrid_assessment(draft):
    ratings=deepcopy(draft["ratings"])
    known=[i for i,s in enumerate(SKILLS) if ratings[s] is not None]
    if not known:
        return
    # The legacy learning plan and plots expect 22 numerical values. Mask unknown
    # skills in KNN; use the marked neutral placeholder only for legacy gap tools.
    values=[ratings[s] if ratings[s] is not None else 5 for s in SKILLS]
    train,_=load()
    profile=deepcopy(draft["profile"])
    sources=deepcopy(draft["sources"])
    evidence=deepcopy(draft["evidence"])
    results=predict(values,train,25,True,known)
    st.session_state["skills"]=values
    st.session_state["known_indices"]=known
    st.session_state["answered_count"]=len(known)
    st.session_state["saved_interests"]=list(profile["interests"])
    st.session_state["saved_student_name"]=profile["name"]
    st.session_state.history.append({
        "Time":datetime.now().isoformat(timespec="seconds"),
        "Skills":values,"SkillRatings":ratings,"Sources":sources,
        "KnownIndices":known,"AssessmentEvidence":evidence,"Profile":profile,
        "K":25,"Weighted":True,"Results":results[:3],
    })
    navigate("My results","Recommendations")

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
    st.button('Open your personalized development plan',key='development_'+c,icon=':material/route:',on_click=open_plan,args=(c,))

def main():
    st.set_page_config(page_title='CareerCompass | Career guidance',page_icon='🧭',layout='wide',initial_sidebar_state='auto')
    train,test=load()
    st.session_state.setdefault('skills',[5]*len(SKILLS))
    st.session_state.setdefault('history',[])
    st.session_state.setdefault('nav_group','Home')
    if st.session_state.nav_group not in PAGES:
        st.session_state.nav_group = 'Home'
    st.sidebar.markdown(BRAND_HTML,unsafe_allow_html=True)
    group=st.session_state.nav_group
    for name in PAGES:
        st.sidebar.button(name, key='nav_button_'+name, icon=NAV_ICONS[name], type='primary' if name==group else 'secondary', use_container_width=True, on_click=navigate,args=(name,))
    if st.session_state.history:
        st.sidebar.success('Assessment saved')
    with st.container(key='theme_dock'):
        theme=st.segmented_control('Appearance',['Light','Dark'],default='Light',key='theme_choice',label_visibility='collapsed') or 'Light'
    st.markdown(theme_css(theme, include_hero=group=='Home'),unsafe_allow_html=True)
    k, weighted = 25, True
    x=st.session_state.skills; known=st.session_state.get("known_indices"); ranked=predict(x,train,k,weighted,known); best=ranked[0][0]
    if len(PAGES[group])>1:
        page=st.segmented_control('Choose a view',PAGES[group],default=PAGES[group][0],key='sub_'+group,label_visibility='collapsed') or PAGES[group][0]
    else:
        page=PAGES[group][0]
    if page!='Mission control':
        st.title({'Student profile & assessment':'Discover your skills','Recommendations':'Your career recommendations','Skill analytics':'Understand your skill gaps','Career explorer & comparison':'Compare career paths','Learning roadmap':'Your learning roadmap','Development priorities':'Plan your skill improvements','What-if simulator':'Explore future possibilities','Reports & history':'Your reports','ML laboratory':'Your career guidance hub','Career directory':'Explore career opportunities','Career quiz':'Knowledge check','Course finder':'Learning resources','Feedback':'Feedback and privacy'}[page])
        if group in ('My results','My learning plan','Reports') and not st.session_state.history:
            st.info('You are viewing example ratings. Complete your assessment for personalized results.')
            st.button('Complete my assessment',type='primary',icon=':material/assignment:',on_click=navigate,args=('My assessment',),key='assessment_prompt')
        elif group in ('My results','My learning plan','Reports') and known is not None and len(known)<len(SKILLS):
            st.info(f'{len(known)}/{len(SKILLS)} skills rated. Recommendations compare rated skills only; charts, readiness, and learning-gap tools use a neutral 5 for unassessed skills as an illustrative placeholder.')
            if len(known)<8:
                st.caption('Limited evidence: interpret recommendations cautiously and assess more skills for broader coverage.')
    if page=='Mission control':
        with st.container(key="meridian_hero"):
            if (BASE/'meridian_hero.png').is_file():
                with st.container(key="meridian_photo"):
                    st.image(str(BASE/'meridian_hero.png'),use_container_width=True)
            text_col, illustration_col=st.columns([1.6,1],vertical_alignment="center")
            with text_col:
                st.markdown('<h1 class="meridian-headline">Find work that<br>feels right for you.</h1><p class="meridian-subtitle">Turn your skills and interests into a career direction.</p>',unsafe_allow_html=True)
                st.button('Find my career',type='primary',key='meridian_start',icon=':material/explore:',on_click=navigate,args=('My assessment',))
            with illustration_col:
                st.markdown(HERO_PREVIEW,unsafe_allow_html=True)
        cards=[
            ('◎','Discover your strengths','Understand your skills, interests and work style.','Assess my skills','My assessment'),
            ('◇','Explore meaningful careers','Find career paths that fit your unique profile and goals.','Explore careers','Explore careers'),
            ('▤','Plan your learning journey','Build a personalized plan to develop the skills you need.','Open learning plan','My learning plan'),
        ]
        for i,(col,(symbol,title,description,button,target)) in enumerate(zip(st.columns(3),cards)):
            with col:
                with st.container(key=f"meridian_action_{i}"):
                    st.markdown(f'<div class="meridian-action-copy"><span class="meridian-action-icon" aria-hidden="true">{symbol}</span><h3 class="meridian-action-title">{title}</h3><p class="meridian-action-desc">{description}</p></div>',unsafe_allow_html=True)
                    st.button(button,key=f'meridian_step_{i}',icon=NAV_ICONS[target],on_click=navigate,args=(target,),use_container_width=True)
        if st.session_state.history:
            st.subheader('Continue your journey')
            st.metric('Leading career suggestion',best)
            st.button('View my results',type='primary',key='cta_my_results',icon=':material/leaderboard:',on_click=navigate,args=('My results','Recommendations'))
        st.subheader('Find a field that interests you')
        for i,field in enumerate(sorted(set(FIELDS.values()))):
            with st.container(border=True,key=f"card_field_{i}"):
                text_col, action_col = st.columns([3, 1], vertical_alignment="center")
                with text_col:
                    st.subheader(field)
                    st.write(' · '.join(c for c in LABELS if FIELDS[c]==field)[:180])
                with action_col:
                    st.button('Explore '+field,key='field_'+field,icon=FIELD_ICONS.get(field,':material/explore:'),on_click=open_field,args=(field,),use_container_width=True)
    elif page=='Career directory':
        with st.container(border=True,key="card_group_0"):
            field=st.selectbox('Career field',['All sectors']+sorted(set(FIELDS.values())),key='directory_field')
            query=st.text_input('Search careers',placeholder='Try design, engineering or science')
            available=[c for c in LABELS if (field=='All sectors' or FIELDS[c]==field) and query.lower() in (c+' '+FIELDS[c]).lower()]
        if not available: st.info('No careers found. Try a different search.')
        for c in available:
            with st.expander(c+' · '+FIELDS[c]):
                show_details(c)
                st.button('Build a plan for '+c,key='directory_'+c,icon=':material/route:',on_click=open_plan,args=(c,))
    elif page=='Student profile & assessment':
        render_assessment(save_hybrid_assessment)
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
                strengths=[skill for i,(skill,v,t) in enumerate(zip(SKILLS,x,targets)) if (known is None or i in known) and t>=7 and v>=t]
                st.write('**Relevant strengths:** '+(', '.join(strengths) or 'No high-priority target fully covered yet.'))
                st.write('**Next skills to develop:** '+(', '.join(skill for skill,g in gaps(x,c) if g>0) or 'Review core skills.'))
                st.button('Build my plan for '+c,key='result_'+c,icon=':material/route:',on_click=open_plan,args=(c,))
        st.button('Build my learning plan',type='primary',key='cta_build_plan',icon=':material/route:',on_click=navigate,args=('My learning plan','Learning roadmap'))
        with st.expander('Why these careers? View prediction evidence'):
            st.subheader('Why this suggestion?'); st.write('The model compares your rated skills with labeled examples using Euclidean distance. For partial assessments, unassessed skills are excluded and the squared distance is rescaled to the full profile length. Nearby examples vote for career labels.')
            st.table([{'Skill':s,'Your rating':str(v) if known is None or i in known else 'Not assessed','Illustrative target':str(t),'Absolute difference':str(abs(v-t)) if known is None or i in known else '—'} for i,(s,v,t) in enumerate(zip(SKILLS,x,PROFILES[best][0]))])
            st.caption('The target comparison explains profile similarity, not causal feature importance.')
            st.subheader('Prediction evidence: closest training examples')
            nearest=sorted((skill_distance(x,v,known),i,c) for i,(v,c) in enumerate(train))[:min(k,10)]
            st.table([{'Training row':i+1,'Career':c,'Euclidean distance':round(math.sqrt(d),3),'Vote weight':round(1/(1+math.sqrt(d)) if weighted else 1,3)} for d,i,c in nearest])

    elif page=='Skill analytics':
        with st.container(border=True,key="card_group_2"):
            c=st.selectbox('Career target',LABELS,index=LABELS.index(best)); st.metric('Illustrative readiness index',f'{readiness(x,c):.0%}')
            st.altair_chart(themed_bar_chart([{'Skill':s,'Current':v,'Target':t} for s,v,t in zip(SKILLS,x,PROFILES[c][0])],'Skill',['Current','Target'],theme),theme=None,use_container_width=True)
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
            before=dict(ranked); after=dict(predict(changed,train,k,weighted)); st.altair_chart(themed_bar_chart([{'Career':c,'Before':before.get(c,0),'After':after.get(c,0)} for c in LABELS],'Career',['Before','After'],theme),theme=None,use_container_width=True); st.write('Simulated top career:',max(after,key=after.get)); st.caption('Simulation considers all slider values as hypothetical ratings, including previously unassessed skills. It does not change your saved assessment.')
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
                st.caption('Assessment skill gaps (using your saved ratings and any neutral placeholders): '+', '.join(priority)+'. These are separate from the technology stack you selected.')
            st.caption('Progress is saved for this session only. Suggested learning activities are not a professional qualification.')
        if st.button('Prepare learning plan PDF',key=f'prepare_{c}_{selected_name}_{months}',icon=':material/picture_as_pdf:'):
            st.session_state['prepared_roadmap']=(c,selected_name,months,minutes,frozenset(done),plan_pdf(c,weeks,done,minutes,selected_track=chosen))
        prepared=st.session_state.get('prepared_roadmap')
        if prepared and prepared[:5]==(c,selected_name,months,minutes,frozenset(done)):
            st.download_button('Download / print learning plan (PDF)',prepared[5],file_name=f'CareerCompass_{c.replace(chr(32),chr(95)).replace(chr(47),chr(45))}_{months}_month_plan.pdf',mime='application/pdf',type='primary',icon=':material/download:')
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
                st.button('View development priorities',key='cta_development',icon=':material/trending_up:',on_click=navigate,args=('My learning plan','Development priorities'),use_container_width=True)
        with st.container(border=True,key="card_right_"+group.replace(" ","_")):
            text_col, action_col = st.columns([3, 1], vertical_alignment="center")
            with text_col:
                st.subheader('Explore a future scenario')
                st.write('See how changing skill ratings affects your recommendations.')
            with action_col:
                st.button('Open simulator',key='cta_simulator',icon=':material/tune:',on_click=navigate,args=('My learning plan','What-if simulator'),use_container_width=True)
        st.button('View my report',key='cta_report',icon=':material/description:',on_click=navigate,args=('Reports',),type='primary')
    elif page=='Career quiz':
        st.write('A short general knowledge check, separate from career scores.')
        with st.form('knowledge_quiz'):
            answers=[]
            for i,(skill,q,opts,correct) in enumerate(QUESTIONS):
                with st.container(border=True,key=f'card_quiz_{i}'):
                    answers.append(st.radio(q,opts,index=None,key=f'knowledge_{i}'))
            if st.form_submit_button('Check answers',type='primary',icon=':material/check_circle:'):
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
            st.download_button('Export feedback to share with project team',json.dumps({'rating':rating,'comment':comment}), 'feedback.json',icon=':material/download:')
            st.caption('Feedback is exported locally, not submitted to a server. Assessment history and progress are session-only. Optional display names appear in reports. This academic prototype is not professional career advice.')
    elif page=='ML laboratory':
        st.write('Turn your recommendations into informed decisions. Explore the work, qualifications and practical next steps before choosing a direction.')
        if st.session_state.history:
            with st.container(border=True,key="card_section_4"):
                st.caption('YOUR TOP SUGGESTION')
                st.subheader(best)
                show_details(best)
                st.button('Build my learning plan',type='primary',key='cta_guidance_plan',icon=':material/route:',on_click=open_plan,args=(best,))
        else:
            st.info('Complete your assessment to see personalized guidance here.')
            st.button('Start assessment',type='primary',key='cta_guidance_assess',icon=':material/assignment:',on_click=navigate,args=('My assessment',))
        with st.container(border=True,key="card_left_"+group.replace(" ","_")):
            text_col, action_col = st.columns([3, 1], vertical_alignment="center")
            with text_col:
                st.subheader('Compare your options')
                st.write('Compare responsibilities, education and skills before committing to a career.')
            with action_col:
                st.button('Explore careers',key='cta_guidance_explore',icon=':material/work_outline:',on_click=navigate,args=('Explore careers',),use_container_width=True)
        with st.container(border=True,key="card_right_"+group.replace(" ","_")):
            text_col, action_col = st.columns([3, 1], vertical_alignment="center")
            with text_col:
                st.subheader('Try a small project')
                st.write('Choose a practical activity, reflect on what you enjoyed and ask a mentor for feedback.')
            with action_col:
                st.button('See learning activities',key='cta_activities',icon=':material/school:',on_click=navigate,args=('My learning plan','Learning roadmap'),use_container_width=True)
        st.subheader('Frequently asked questions')
        for q,answer in [('Does my top suggestion decide my future?','No. Use it as a starting point alongside your interests, qualifications and real-world experience.'),('Can I explore a different career?','Yes. You can browse every career and choose a different learning plan.'),('How are suggestions generated?','The Python K-nearest neighbors model compares self-ratings and accepted quiz estimates with synthetic example profiles. Unknown skills are excluded from personalized matching. It is not a validated career aptitude test.')]:
            with st.expander(q): st.write(answer)
        with st.expander('Academic model evaluation (for project reviewers)'):
            st.write('These checks measure how well the model classifies synthetic examples, not how accurately it predicts real career success.')
            if st.button('Compare four ML algorithms',icon=':material/compare_arrows:'):
                with st.spinner('Training and evaluating models...'):
                    st.session_state['comparison']=compare_models(train,test)
            if 'comparison' in st.session_state:
                st.table(st.session_state['comparison'])
                st.caption('Same held-out synthetic test split; macro-averaged metrics. Benchmark KNN uses standard distance weights, unlike the app custom voting rule.')
            if st.button('Check model performance',icon=':material/analytics:'):
                with st.spinner('Evaluating example profiles...'):
                    a,_,_=evaluate(train,test,k,weighted)
                st.session_state['guidance_accuracy']=a
            if 'guidance_accuracy' in st.session_state:
                st.metric('Synthetic test accuracy',f"{st.session_state['guidance_accuracy']:.1%}")
                st.write('Percentage of held-out synthetic profiles classified correctly.')
            if st.button('Check consistency across five groups',icon=':material/analytics:'):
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
        latest=st.session_state.history[-1] if st.session_state.history else {}
        st.download_button('Download professional PDF report', make_pdf(st.session_state.get('saved_student_name',st.session_state.get('student_name','')),x,ranked,SKILLS,PROFILES,priority,k,weighted,known=known,sources=latest.get('Sources')), 'CareerCompass_Report.pdf', mime='application/pdf',type='primary',icon=':material/download:')
        if 'SkillRatings' in latest:
            st.download_button('Download skill assessment PDF',assessment_pdf(latest.get('Profile',{}).get('name',''),latest['SkillRatings'],latest['Sources'],latest['AssessmentEvidence']),file_name='CareerCompass_Skill_Assessment.pdf',mime='application/pdf',icon=':material/download:')
        st.divider()
        st.subheader('Assessment history')
        history = st.session_state.history
        if history:
            rows = []
            for i, entry in enumerate(history, 1):
                career, vote = entry['Results'][0]
                rows.append({'Assessment': i, 'Date and time': entry['Time'].replace('T', ' '), 'Top recommendation': career, 'Model support': f'{vote:.1%}'})
            st.table(rows)
            with st.expander('View saved assessment details'):
                choice = st.selectbox('Choose assessment', list(range(len(history))), format_func=lambda i: f'Assessment {i+1}')
                entry = history[choice]
                recorded=entry.get('SkillRatings',dict(zip(SKILLS,entry['Skills'])))
                st.table([{'Skill':skill,'Rating':f'{recorded[skill]}/10' if recorded.get(skill) is not None else 'Not assessed','Source':entry.get('Sources',{}).get(skill,'Legacy rating')} for skill in SKILLS])
                st.table([{'Career': c, 'Model support': f'{v:.1%}'} for c,v in entry['Results']])
            import io
            buffer = io.StringIO()
            writer = csv.DictWriter(buffer, fieldnames=list(rows[0]))
            writer.writeheader(); writer.writerows(rows)
            st.download_button('Export history as CSV', buffer.getvalue(), 'assessment_history.csv', mime='text/csv',icon=':material/download:')
            with st.expander('Technical export (optional)'):
                st.download_button('Export full assessment data', json.dumps(history, indent=2), 'assessment_history.json', mime='application/json',icon=':material/download:')
        else:
            st.info('No saved assessments yet. Complete your skill assessment to build your history.')
        st.caption('History is kept only during the current session unless exported.')

    if page=='ML laboratory':
        st.caption('Academic prototype using synthetic data. Model vote shares and readiness indices are illustrative, not validated career assessments.')

if __name__=='__main__': main()
