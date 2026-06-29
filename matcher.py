import re
from config import MY_SKILLS, SKILL_WEIGHTS

def normalize_text(text):
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r"<.*?>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text

def extract_skills_from_vacancy(vacancy):
    text = vacancy.get("description", "") + " " + " ".join(vacancy.get("skills", []))
    return normalize_text(text)

def calculate_match_score(vacancy_text):
    if not vacancy_text:
        return 0.0
    found_skills = []
    for skill in MY_SKILLS:
        pattern = r"\b" + re.escape(skill.lower()) + r"\b"
        if re.search(pattern, vacancy_text):
            found_skills.append(skill)
    total_weight = sum(SKILL_WEIGHTS.values())
    match_sum = sum(SKILL_WEIGHTS.get(skill, 1) for skill in found_skills)
    score = (match_sum / total_weight) * 10
    score = min(10.0, score)
    return round(score, 1)