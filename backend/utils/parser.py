import re
import io
import pdfplumber
import docx2txt
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ── Skill taxonomy ───────────────────────────────────────────
SKILL_CATEGORIES = {
    "Programming Languages": [
        "python", "java", "c++", "c", "javascript", "typescript",
        "go", "rust", "kotlin", "swift", "r", "scala"
    ],
    "Web & Backend": [
        "flask", "django", "fastapi", "spring boot", "node.js", "express",
        "rest api", "graphql", "microservices", "docker", "kubernetes"
    ],
    "AI / ML": [
        "machine learning", "deep learning", "nlp", "computer vision",
        "scikit-learn", "tensorflow", "pytorch", "transformers", "llm",
        "rag", "generative ai", "bert", "gpt", "hugging face", "xgboost"
    ],
    "Data & Databases": [
        "sql", "mysql", "postgresql", "mongodb", "redis", "elasticsearch",
        "pandas", "numpy", "spark", "hadoop", "data engineering"
    ],
    "Cloud & DevOps": [
        "aws", "azure", "gcp", "oracle cloud", "oci", "ci/cd",
        "github actions", "terraform", "ansible", "linux"
    ],
    "Tools & Others": [
        "git", "github", "jira", "agile", "scrum", "junit",
        "selenium", "postman", "swagger", "automation anywhere"
    ]
}

ALL_SKILLS = {skill for skills in SKILL_CATEGORIES.values() for skill in skills}


def extract_text(file) -> str:
    """Extract raw text from PDF or DOCX file object."""
    filename = file.filename.lower()
    raw = b""

    if filename.endswith(".pdf"):
        with pdfplumber.open(io.BytesIO(file.read())) as pdf:
            return "\n".join(p.extract_text() or "" for p in pdf.pages)

    elif filename.endswith(".docx"):
        file.seek(0)
        return docx2txt.process(io.BytesIO(file.read()))

    elif filename.endswith(".txt"):
        return file.read().decode("utf-8", errors="ignore")

    return ""


def extract_email(text: str) -> str:
    match = re.search(r'[\w.+-]+@[\w-]+\.[a-z]{2,}', text, re.I)
    return match.group() if match else ""


def extract_phone(text: str) -> str:
    match = re.search(r'(\+?\d[\d\s\-]{8,14}\d)', text)
    return match.group().strip() if match else ""


def extract_cgpa(text: str) -> str:
    match = re.search(r'(?:cgpa|gpa)[:\s]*([0-9]+\.?[0-9]*)', text, re.I)
    return match.group(1) if match else ""


def extract_skills(text: str) -> dict:
    text_lower = text.lower()
    found = {}
    for category, skills in SKILL_CATEGORIES.items():
        matched = [s for s in skills if s in text_lower]
        if matched:
            found[category] = matched
    return found


def extract_experience_years(text: str) -> float:
    """Rough heuristic: count year ranges like 2022–2024."""
    ranges = re.findall(r'(20\d{2})\s*[–\-—]\s*(20\d{2}|present)', text, re.I)
    total = 0.0
    for start, end in ranges:
        end_year = 2025 if end.lower() == "present" else int(end)
        total += max(0, end_year - int(start))
    return round(total, 1)


def parse_resume(file) -> dict:
    text = extract_text(file)
    skills = extract_skills(text)
    flat_skills = [s for lst in skills.values() for s in lst]

    return {
        "raw_text": text,
        "email": extract_email(text),
        "phone": extract_phone(text),
        "cgpa": extract_cgpa(text),
        "skills_by_category": skills,
        "all_skills": flat_skills,
        "skill_count": len(flat_skills),
        "experience_years": extract_experience_years(text),
        "word_count": len(text.split())
    }


def match_resume_to_jd(resume_text: str, jd_text: str) -> dict:
    """Compute match score using TF-IDF cosine similarity + skill overlap."""

    # TF-IDF similarity
    vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])
    tfidf_score = float(cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0])

    # Skill overlap
    resume_skills = set(extract_skills(resume_text.lower()).keys())
    jd_text_lower = jd_text.lower()
    jd_skills = {s for s in ALL_SKILLS if s in jd_text_lower}
    resume_flat = {s for skills in extract_skills(resume_text).values() for s in skills}

    matched_skills = resume_flat & jd_skills
    missing_skills = jd_skills - resume_flat
    skill_overlap = len(matched_skills) / max(len(jd_skills), 1)

    # Weighted final score
    final_score = round((0.55 * tfidf_score + 0.45 * skill_overlap) * 100, 2)

    return {
        "match_score": min(final_score, 99.9),
        "tfidf_score": round(tfidf_score * 100, 2),
        "skill_overlap_score": round(skill_overlap * 100, 2),
        "matched_skills": sorted(matched_skills),
        "missing_skills": sorted(missing_skills),
        "matched_count": len(matched_skills),
        "missing_count": len(missing_skills)
    }
