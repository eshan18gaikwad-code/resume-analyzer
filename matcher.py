from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from skills_list import SKILLS

def extract_skills(text):
    found_skills = []
    for skill in SKILLS:
        if skill.lower() in text.lower():
            found_skills.append(skill)
    return found_skills

def match_resume_to_job(resume_text, job_text):
    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform([resume_text, job_text])
    score = cosine_similarity(vectors[0], vectors[1])[0][0]
    
    # Force proper decimal format
    score_percent = round(float(score) * 100, 2)

    resume_skills = extract_skills(resume_text)
    job_skills = extract_skills(job_text)

    matched = [s for s in job_skills if s in resume_skills]
    missing = [s for s in job_skills if s not in resume_skills]

    return score_percent, matched, missing