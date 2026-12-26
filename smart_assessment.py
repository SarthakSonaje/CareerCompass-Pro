"""Streamlit-native guided skill assessment, independent of the KNN model."""
from io import BytesIO
from datetime import date
from xml.sax.saxutils import escape
import streamlit as st
from careers import SKILLS, FIELDS
from upgrade import EXAMPLES
from assessment_questions import BANK, BY_ID, SCENARIO_SKILLS
from assessment_engine import (QUESTIONS_PER_SKILL, MIN_ANSWERED, LEVEL_NAMES, SKIP,
                               new_attempt, record_answer, result)

GROUPS = [
    ("Technology and analytical skills", SKILLS[:10]),
    ("Science and practical skills", SKILLS[10:14]),
    ("People and professional skills", SKILLS[14:]),
]
MODES = ["Self-assessment", "Guided assessment", "Complete assessment"]
ACTIVITIES = ["Building applications","Analyzing data","Designing interfaces","Troubleshooting systems",
              "Helping people","Scientific research","Teaching","Writing and media",
              "Building physical structures","Managing finances"]
EDUCATION = ["School","Undergraduate","Postgraduate","Other"]
STATE_KEY = "cc_assessment_state"

def state():
    ss = st.session_state
    if STATE_KEY not in ss:
        saved = ss.get("history", [])
        last = saved[-1] if saved else {}
        ratings = last.get("SkillRatings")
        # Old sessions had numeric ratings only. Preserve them as legacy self-ratings.
        if ratings is None:
            ratings = dict(zip(SKILLS, last.get("Skills", [])))
        ss[STATE_KEY] = {
            "ratings":{s:ratings.get(s) for s in SKILLS},
            "sources":{s:last.get("Sources",{}).get(s,"Self-rated" if ratings.get(s) is not None else "Not assessed") for s in SKILLS},
            "evidence":dict(last.get("AssessmentEvidence",{})),
            "profile":{"name":last.get("Profile",{}).get("name",ss.get("saved_student_name",ss.get("student_name",""))),
                       "education":last.get("Profile",{}).get("education","Undergraduate"),
                       "interests":last.get("Profile",{}).get("interests",ss.get("saved_interests",[])),
                       "activity":last.get("Profile",{}).get("activity",ACTIVITIES[0])},
            "mode":"Guided assessment", "active":None, "notice":"",
        }
    return ss[STATE_KEY]

def _set_mode():
    state()["mode"] = st.session_state["_cc_assess_mode"] or "Guided assessment"

def _profile_change(field, key):
    state()["profile"][field] = st.session_state[key]

def _profile_fields(draft):
    p = draft["profile"]
    with st.expander("Your profile and interests (optional)", expanded=False):
        st.caption("Optional details help you explore careers. Your name is used only in downloaded reports.")
        fields = [("name","_cc_profile_name"),("education","_cc_profile_education"),("interests","_cc_profile_interests"),("activity","_cc_profile_activity")]
        for field,key in fields:
            if key not in st.session_state:
                st.session_state[key] = p[field]
        a,b = st.columns(2)
        with a:
            st.text_input("Display name (optional)",key=fields[0][1],on_change=_profile_change,args=fields[0])
        with b:
            st.selectbox("Education level",EDUCATION,key=fields[1][1],on_change=_profile_change,args=fields[1])
        st.multiselect("Career fields you enjoy",sorted(set(FIELDS.values())),key=fields[2][1],on_change=_profile_change,args=fields[2])
        st.selectbox("Which activity interests you most?",ACTIVITIES,key=fields[3][1],on_change=_profile_change,args=fields[3])

def _rating_key(skill):
    return "_cc_rating_" + str(SKILLS.index(skill))

def _rating_change(skill):
    draft = state()
    value = st.session_state[_rating_key(skill)]
    old_value = draft["ratings"].get(skill)
    source = draft["sources"].get(skill)
    draft["ratings"][skill] = None if value == "Not sure" else int(value)
    if value == "Not sure":
        draft["sources"][skill] = "Not assessed"
    elif source == "Quiz estimate" and value == old_value:
        pass
    else:
        draft["sources"][skill] = "Self-rated (adjusted)" if skill in draft["evidence"] else "Self-rated"

def _previous(skill):
    return state()["evidence"].get(skill,{}).get("question_ids",[])

def _start(skills, mode):
    if not skills:
        return
    draft = state()
    if draft["active"]:
        return
    draft["active"] = {"queue":list(skills),"index":0,"paused":False,"mode":mode,
                       "attempt":new_attempt(skills[0],_previous(skills[0]))}
    draft["notice"] = ""

def _pause():
    state()["active"]["paused"] = True

def _resume():
    state()["active"]["paused"] = False

def _end():
    draft=state()
    draft["active"]=None
    draft["notice"]="Test ended. All ratings you already accepted are kept."

def _advance_skill():
    draft=state()
    active=draft["active"]
    active["index"] += 1
    if active["index"] >= len(active["queue"]):
        draft["active"]=None
        draft["notice"]="Skill check complete. Review the suggested ratings below before generating your career recommendations."
    else:
        skill=active["queue"][active["index"]]
        active["attempt"]=new_attempt(skill,_previous(skill))

def _select_answer(answer):
    state()["active"]["attempt"]["selected"] = answer

def _submit_answer():
    attempt=state()["active"]["attempt"]
    if attempt["selected"] is not None:
        record_answer(attempt,attempt["selected"])

def _retake():
    active=state()["active"]
    attempt=active["attempt"]
    previous=[r["id"] for r in attempt["records"]]
    active["attempt"]=new_attempt(attempt["skill"],previous)

def _finish_skill(use_estimate):
    draft=state()
    attempt=draft["active"]["attempt"]
    report=result(attempt)
    skill=report["skill"]
    draft["evidence"][skill]=report
    if use_estimate and report["estimate"] is not None:
        draft["ratings"][skill]=report["estimate"]
        draft["sources"][skill]="Quiz estimate"
        # The rating widget is not rendered on the test screen. Refresh its value
        # before the review screen is rendered again.
        st.session_state[_rating_key(skill)]=report["estimate"]
    elif draft["sources"].get(skill)=="Quiz estimate":
        # A retained older estimate must not be misrepresented as the newest test.
        draft["sources"][skill]="Previous estimate"
    _advance_skill()

def _skip_skill():
    _advance_skill()

def _render_test(draft):
    active=draft["active"]
    attempt=active["attempt"]
    skill=attempt["skill"]
    total=len(active["queue"])
    pos=active["index"]
    count=len(attempt["records"])
    title,action=st.columns([3,1],vertical_alignment="center")
    with title:
        st.subheader(f"{active['mode']} · {skill}")
        st.caption(f"Skill {pos+1} of {total} · {count} of {QUESTIONS_PER_SKILL} questions completed")
    with action:
        st.button("Pause and review",key="_cc_pause",icon=":material/pause:",on_click=_pause,use_container_width=True)
    st.progress((pos*QUESTIONS_PER_SKILL+count)/(total*QUESTIONS_PER_SKILL))
    if attempt["question"] is None:
        report=result(attempt)
        with st.container(border=True,key="card_assessment_test_result"):
            st.subheader(f"{skill} — check completed")
            a,b,c=st.columns(3)
            a.metric("Suggested rating",f"{report['estimate']}/10" if report["estimate"] is not None else "Unrated")
            b.metric("Best answers",f"{report['correct']}/{report['answered']}" if report["answered"] else "0/0")
            c.metric("Skipped",str(report["skipped"]))
            if report["estimate"] is None:
                st.info(f"Answer at least {MIN_ANSWERED} questions to receive a suggested rating. You can retake the check or keep your current rating.")
            elif report["scenario"]:
                st.info("This is a scenario-judgement estimate, not a measurement of your actual personality or behavior. Review it using your own experience.")
            else:
                st.info("This is a short knowledge-based estimate, not proof of independent practical ability. Review or adjust it before saving.")
            st.caption("Suggested rating uses correctness and the highest difficulty answered correctly, capped at 8/10. A 9–10 rating should be supported by independent practical experience.")
            with st.expander("Review answers and explanations"):
                for i,r in enumerate(report["records"],1):
                    q=BY_ID[r["id"]]
                    st.write(f"**{i}. {q.prompt}**")
                    st.write("Your answer: "+(r["answer"] or "Skipped"))
                    st.write("Best answer: "+q.answer)
                    st.caption(q.explanation)
                    st.divider()
            a,b,c=st.columns(3)
            a.button("Use rating and continue",type="primary",key="_cc_apply",icon=":material/check_circle:",on_click=_finish_skill,args=(True,),disabled=report["estimate"] is None,use_container_width=True)
            b.button("Keep current rating",key="_cc_keep",icon=":material/check:",on_click=_finish_skill,args=(False,),use_container_width=True)
            c.button("Retake skill check",key="_cc_retake",icon=":material/refresh:",on_click=_retake,use_container_width=True)
        return
    q=BY_ID[attempt["question"]]
    with st.container(border=True,key="card_assessment_question"):
        st.caption(f"{LEVEL_NAMES[q.level]} · Question {count+1} of {QUESTIONS_PER_SKILL}")
        st.subheader(q.prompt)
        if q.skill in SCENARIO_SKILLS:
            st.caption("Choose the most constructive response in this scenario.")
        else:
            st.caption("Choose the best answer. Difficulty adapts automatically after each question.")
        with st.container(key="assessment_options"):
            for i,option in enumerate(attempt["options"]):
                st.button(f"{chr(65+i)}. {option}", key=f"_cc_q_{q.id}_{i}",
                          type="primary" if attempt["selected"]==option else "secondary",
                          on_click=_select_answer,args=(option,),use_container_width=True)
            st.button("Not sure / skip this question",key="_cc_skip_question",
                      type="primary" if attempt["selected"]==SKIP else "secondary",
                      on_click=_select_answer,args=(SKIP,),use_container_width=True)
        a,b=st.columns([3,1])
        a.button("View skill result" if count==QUESTIONS_PER_SKILL-1 else "Next question →",
                 type="primary",key="_cc_next",on_click=_submit_answer,
                 disabled=attempt["selected"] is None,use_container_width=True)
        b.button("Skip entire skill",key="_cc_skip_skill",icon=":material/skip_next:",on_click=_skip_skill,use_container_width=True)
        st.caption("Skipping a question does not count as an incorrect answer. Your progress is kept in this browser session.")

def _review_ratings(draft, guided, test_available):
    st.subheader("Review your skill ratings")
    st.caption("0 = no experience · 5 = can do with help · 10 = independently advanced. Choose Not sure to leave a skill unassessed.")
    for g,skills in GROUPS:
        done=sum(draft["ratings"][s] is not None for s in skills)
        with st.expander(f"{g} · {done}/{len(skills)} rated",expanded=(g==GROUPS[0][0])):
            for skill in skills:
                key=_rating_key(skill)
                val=draft["ratings"][skill]
                if key not in st.session_state:
                    st.session_state[key]="Not sure" if val is None else val
                if guided:
                    a,b=st.columns([2.5,1],vertical_alignment="bottom")
                else:
                    a=st.container()
                with a:
                    st.selectbox(skill,["Not sure",*range(11)],key=key,
                                 format_func=lambda v: v if v=="Not sure" else f"{v}/10",
                                 help=f"Example: {EXAMPLES[SKILLS.index(skill)]}.",
                                 on_change=_rating_change,args=(skill,))
                if guided:
                    with b:
                        st.button(("Retake " if skill in draft["evidence"] else "Test ")+skill,
                                  key=f"_cc_test_{SKILLS.index(skill)}",icon=":material/quiz:",disabled=not test_available,
                                  on_click=_start,args=([skill],"Guided assessment"),use_container_width=True)
                source=draft["sources"][skill]
                ev=draft["evidence"].get(skill)
                if val is not None:
                    label=f"{source}"
                    if ev and source=="Quiz estimate":
                        label+=f" · {ev['correct']}/{ev['answered']} best answers · {ev['skipped']} skipped"
                    st.caption(label)
                elif ev:
                    st.caption("Check attempted · no rating accepted")
                if skill!=skills[-1]:
                    st.divider()

def assessment_pdf(name, ratings, sources, evidence):
    """Create a printable skill-profile PDF; unassessed values stay unassessed."""
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    buffer=BytesIO()
    doc=SimpleDocTemplate(buffer,pagesize=A4,rightMargin=42,leftMargin=42,topMargin=42,bottomMargin=42)
    styles=getSampleStyleSheet()
    ink=colors.HexColor("#15343D")
    teal=colors.HexColor("#087D75")
    styles["Title"].textColor=ink
    styles["Heading2"].textColor=teal
    small=ParagraphStyle("SmallSkill",parent=styles["BodyText"],fontSize=8.5,leading=11)
    head=ParagraphStyle("SkillHeader",parent=small,textColor=colors.white,fontName="Helvetica-Bold")
    count=sum(ratings.get(s) is not None for s in SKILLS)
    story=[Paragraph("CareerCompass",styles["Heading2"]),
           Paragraph("Personal skill assessment",styles["Title"]),
           Paragraph(f"Prepared for: {escape((name or 'Student')[:120])} | {date.today().isoformat()}",styles["BodyText"]),
           Paragraph(f"Skills rated: {count}/{len(SKILLS)}. Quiz scores are provisional estimates, not validated aptitude or professional qualifications.",styles["BodyText"]),
           Spacer(1,12)]
    rows=[[Paragraph(t,head) for t in ["Skill","Rating","Source","Latest check"]]]
    for s in SKILLS:
        rating=ratings.get(s)
        ev=evidence.get(s)
        check=f"{ev['correct']}/{ev['answered']} best; {ev['skipped']} skipped" if ev else "-"
        rows.append([Paragraph(escape(str(t)),small) for t in [s,f"{rating}/10" if rating is not None else "Not assessed",sources.get(s,"Not assessed"),check]])
    table=Table(rows,colWidths=[144,75,125,166],repeatRows=1)
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),teal),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.HexColor("#ECF7F4"),colors.white]),
                               ("VALIGN",(0,0),(-1,-1),"TOP"),("TOPPADDING",(0,0),(-1,-1),6),("BOTTOMPADDING",(0,0),(-1,-1),6)]))
    story.extend([table,Spacer(1,10),Paragraph("How to interpret this report",styles["Heading2"]),
                  Paragraph("Each adaptive check asks four questions. At least three non-skipped answers are required for a suggested rating. The rating combines answer correctness with the highest demonstrated question difficulty, up to 8/10. Scenario questions measure responses to examples, not actual behavior. Users can keep or adjust any estimate. Unassessed skills are not treated as evidence in the personalized KNN recommendation.",styles["BodyText"])])
    def footer(c,d):
        c.setFillColor(ink); c.setFont("Helvetica",9)
        c.drawString(42,24,"CareerCompass | Academic prototype")
        c.drawRightString(A4[0]-42,24,str(d.page))
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    return buffer.getvalue()

def render_assessment(save_callback):
    draft=state()
    if draft["active"] and not draft["active"]["paused"]:
        _render_test(draft)
        return
    st.write("Rate skills yourself or discover an estimated rating through adaptive questions. Use the method that suits you.")
    if draft["notice"]:
        st.success(draft.pop("notice"))
        draft["notice"]=""
    _profile_fields(draft)
    rated=sum(v is not None for v in draft["ratings"].values())
    tested=sum(s=="Quiz estimate" or s=="Previous estimate" for s in draft["sources"].values())
    with st.container(border=True,key="card_assessment_progress"):
        st.markdown(f"**{rated}/{len(SKILLS)} skills rated** · {tested} accepted quiz estimates")
        st.progress(rated/len(SKILLS))
    active=draft["active"]
    if active:
        with st.container(border=True,key="card_assessment_paused"):
            st.subheader("You have a paused assessment")
            st.write(f"Continue from {active['attempt']['skill']} · skill {active['index']+1} of {len(active['queue'])}.")
            a,b=st.columns(2)
            a.button("Resume assessment",type="primary",key="_cc_resume",icon=":material/play_arrow:",on_click=_resume,use_container_width=True)
            b.button("End paused assessment",key="_cc_end",icon=":material/stop_circle:",on_click=_end,use_container_width=True)
    if "_cc_assess_mode" not in st.session_state:
        st.session_state["_cc_assess_mode"]=draft["mode"]
    st.segmented_control("Assessment method",MODES,key="_cc_assess_mode",on_change=_set_mode)
    mode=draft["mode"]
    with st.container(border=True,key="card_assessment_method"):
        if mode=="Self-assessment":
            st.subheader("Rate skills using your experience")
            st.write("Choose a rating from 0 to 10, or leave it as Not sure.")
        elif mode=="Guided assessment":
            st.subheader("Get help with the skills you are unsure about")
            st.write("Take individual four-question checks or test all unrated skills. Questions adapt to your answers, and you can accept or adjust the estimates.")
            if rated<len(SKILLS):
                st.button(f"Test all {len(SKILLS)-rated} unrated skills →",type="primary",key="_cc_guided_all",icon=":material/quiz:",
                          on_click=_start,args=([s for s in SKILLS if draft["ratings"][s] is None],"Guided assessment"),disabled=active is not None)
            else:
                st.success("All skills have ratings. You can still retake any individual check.")
        else:
            st.subheader("Complete adaptive skill assessment")
            st.write(f"Explore all {len(SKILLS)} skills with {len(SKILLS)*QUESTIONS_PER_SKILL} short questions. You can pause, resume, skip unfamiliar skills and review each suggested rating.")
            st.caption("Allow around 30–45 minutes or longer, depending on your pace. No time limit.")
            st.button("Start complete assessment →",type="primary",key="_cc_full_start",icon=":material/assignment:",
                      on_click=_start,args=(SKILLS,"Complete assessment"),disabled=active is not None)
    _review_ratings(draft,mode!="Self-assessment",active is None)
    with st.container(border=True,key="card_assessment_save"):
        st.subheader("Ready to explore careers?")
        if rated == 0:
            st.info("Rate or assess at least one skill to generate personalized suggestions.")
        elif rated < 8:
            st.info("You have rated relatively few skills. Results will be especially tentative; assess more skills for broader coverage.")
        st.caption("Unknown skills are excluded from personalized KNN distance calculations. The existing learning-gap tools use a clearly marked neutral placeholder for unassessed skills. No quiz rating is a professional qualification.")
        st.button("Save assessment and view my results →",type="primary",key="_cc_save_profile",icon=":material/check_circle:",
                  disabled=rated==0,on_click=save_callback,args=(draft,))
        if rated or draft["evidence"]:
            st.download_button("Download skill assessment PDF",
                assessment_pdf(draft["profile"]["name"],draft["ratings"],draft["sources"],draft["evidence"]),
                file_name="CareerCompass_Skill_Assessment.pdf",mime="application/pdf",key="_cc_draft_pdf",icon=":material/download:")
