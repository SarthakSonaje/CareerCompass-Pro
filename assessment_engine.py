"""Adaptive questioning and transparent, non-validated scoring.

Four items per skill. Start with foundation knowledge, move up after a
correct answer or down after an incorrect answer. Skipping is not incorrect.
Use unused items and prefer items unseen in the previous attempt.
"""
import random
import secrets
from assessment_questions import BANK, BY_ID, SCENARIO_SKILLS

QUESTIONS_PER_SKILL = 4
MIN_ANSWERED = 3
LEVEL_NAMES = {1: "Foundational", 2: "Applied", 3: "Challenge"}
SKIP = "__skip__"

def _choose(attempt, desired_level):
    used = {a["id"] for a in attempt["records"]}
    old = set(attempt["previous"])
    candidates = [q for q in BANK[attempt["skill"]] if q.id not in used]
    if not candidates:
        raise ValueError("No unused questions remain")
    closest = min(abs(q.level - desired_level) for q in candidates)
    candidates = [q for q in candidates if abs(q.level - desired_level) == closest]
    fresh = [q for q in candidates if q.id not in old]
    rng = random.Random(attempt["seed"] + len(used)*7919)
    q = rng.choice(fresh or candidates)
    options = [q.answer, *q.distractors]
    rng.shuffle(options)
    attempt["question"] = q.id
    attempt["options"] = options
    attempt["selected"] = None

def new_attempt(skill, previous=(), seed=None):
    if skill not in BANK:
        raise ValueError("Unknown skill")
    attempt = {"skill": skill, "seed": secrets.randbits(48) if seed is None else seed,
               "previous": list(previous), "records": [], "question": None,
               "options": [], "selected": None}
    _choose(attempt, 1)
    return attempt

def record_answer(attempt, answer):
    if attempt["question"] is None or len(attempt["records"]) >= QUESTIONS_PER_SKILL:
        raise ValueError("This attempt is complete")
    q = BY_ID[attempt["question"]]
    if answer != SKIP and answer not in attempt["options"]:
        raise ValueError("Select a listed answer or skip")
    skipped = answer == SKIP
    correct = None if skipped else answer == q.answer
    attempt["records"].append({"id":q.id,"level":q.level,"answer": None if skipped else answer,
                               "correct":correct})
    attempt["selected"] = None
    if len(attempt["records"]) == QUESTIONS_PER_SKILL:
        attempt["question"] = None
        attempt["options"] = []
        return
    next_level = q.level if skipped else max(1,min(3,q.level + (1 if correct else -1)))
    _choose(attempt, next_level)

def result(attempt):
    if len(attempt["records"]) != QUESTIONS_PER_SKILL or attempt["question"] is not None:
        raise ValueError("Finish the questions before scoring")
    records = attempt["records"]
    answered = sum(r["correct"] is not None for r in records)
    correct = sum(r["correct"] is True for r in records)
    highest = max((r["level"] for r in records if r["correct"] is True), default=0)
    # 5 points for proportion correct, up to 3 for difficulty demonstrated.
    # A short MCQ/scenario test cannot demonstrate independent advanced practice.
    # At most 8/10; retain "not assessed" when too few questions are answered.
    estimate = min(8, max(1, int(5 * correct/answered + highest + 0.5))) if answered >= MIN_ANSWERED else None
    return {"skill":attempt["skill"],"answered":answered,"correct":correct,
            "skipped":QUESTIONS_PER_SKILL-answered,"highest_level":highest,
            "estimate":estimate,"scenario":attempt["skill"] in SCENARIO_SKILLS,
            "question_ids":[r["id"] for r in records],"records":[dict(r) for r in records]}
