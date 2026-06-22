"""
Candidate scoring model.
Combines rule-based heuristics with a trained LogisticRegression classifier
to produce a 0-100 shortlist probability score.
"""

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
import joblib
import os

MODEL_PATH = os.path.join(os.path.dirname(__file__), "scorer.pkl")
SCALER_PATH = os.path.join(os.path.dirname(__file__), "scaler.pkl")


def _build_feature_vector(match_data: dict, resume_data: dict, jd_requirements: dict) -> np.ndarray:
    """
    Feature vector (8 features):
    0 – match_score (0-100)
    1 – skill_overlap_score (0-100)
    2 – matched_skill_count
    3 – missing_skill_count (negative signal)
    4 – resume skill_count
    5 – experience_years
    6 – cgpa (0-10 scale; 0 if not found)
    7 – min_experience_met (binary)
    """
    cgpa_str = resume_data.get("cgpa", "0") or "0"
    try:
        cgpa = float(cgpa_str)
    except ValueError:
        cgpa = 0.0

    min_exp = jd_requirements.get("min_experience", 0)
    exp_years = resume_data.get("experience_years", 0)

    features = np.array([
        match_data.get("match_score", 0),
        match_data.get("skill_overlap_score", 0),
        match_data.get("matched_count", 0),
        match_data.get("missing_count", 0),
        resume_data.get("skill_count", 0),
        exp_years,
        cgpa,
        1.0 if exp_years >= min_exp else 0.0
    ]).reshape(1, -1)

    return features


def _generate_synthetic_training_data():
    """
    Generate synthetic labeled data to bootstrap the model.
    In production you'd replace this with real labeled resumes.
    """
    np.random.seed(42)
    n = 500

    # Positive class (shortlisted): high match, many skills, decent CGPA
    pos = np.column_stack([
        np.random.uniform(65, 99, n // 2),   # match_score
        np.random.uniform(60, 99, n // 2),   # skill_overlap
        np.random.randint(5, 15, n // 2),    # matched_skills
        np.random.randint(0, 4, n // 2),     # missing_skills
        np.random.randint(8, 20, n // 2),    # skill_count
        np.random.uniform(0, 4, n // 2),     # exp_years
        np.random.uniform(7.0, 10.0, n // 2),# cgpa
        np.ones(n // 2)                       # min_exp_met
    ])

    # Negative class: low match, few skills, low CGPA
    neg = np.column_stack([
        np.random.uniform(0, 50, n // 2),
        np.random.uniform(0, 45, n // 2),
        np.random.randint(0, 5, n // 2),
        np.random.randint(4, 15, n // 2),
        np.random.randint(1, 8, n // 2),
        np.random.uniform(0, 2, n // 2),
        np.random.uniform(4.0, 7.5, n // 2),
        np.zeros(n // 2)
    ])

    X = np.vstack([pos, neg])
    y = np.array([1] * (n // 2) + [0] * (n // 2))
    return X, y


def load_or_train_model():
    if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
        model = joblib.load(MODEL_PATH)
        scaler = joblib.load(SCALER_PATH)
        return model, scaler

    X, y = _generate_synthetic_training_data()
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    model = LogisticRegression(max_iter=500, random_state=42)
    model.fit(X_scaled, y)

    joblib.dump(model, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)
    return model, scaler


_model, _scaler = load_or_train_model()


def score_candidate(match_data: dict, resume_data: dict, jd_requirements: dict) -> dict:
    features = _build_feature_vector(match_data, resume_data, jd_requirements)
    scaled = _scaler.transform(features)
    prob = float(_model.predict_proba(scaled)[0][1])

    # Blend ML probability with rule-based match score for robustness
    rule_score = match_data.get("match_score", 0) / 100
    blended = round((0.5 * prob + 0.5 * rule_score) * 100, 1)

    tier = (
        "Strong Match 🟢" if blended >= 75 else
        "Good Match 🟡" if blended >= 50 else
        "Weak Match 🔴"
    )

    skill_gap_advice = []
    for skill in match_data.get("missing_skills", [])[:5]:
        skill_gap_advice.append(f"Add '{skill}' — mentioned in JD but missing from your resume")

    return {
        "shortlist_score": blended,
        "ml_probability": round(prob * 100, 1),
        "tier": tier,
        "recommended": blended >= 60,
        "skill_gap_advice": skill_gap_advice
    }
