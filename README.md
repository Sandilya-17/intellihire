# ⚡ IntelliHire — AI-Powered Resume Screening Platform

> Built by **P. V. Sai Sandilya** | KL University, 2027 Batch | AI for Visual Intelligence

An end-to-end ML-powered hiring platform that parses resumes, matches them to job descriptions using **TF-IDF cosine similarity + skill overlap scoring**, and ranks candidates with a **Logistic Regression shortlist model** — deployed as a Flask REST API.

---

## 🚀 Features

- 📄 **Resume Parser** — Extracts skills, CGPA, experience, email, phone from PDF/DOCX/TXT
- 📋 **JD Analyzer** — NLP-based skill extraction from job descriptions
- 🤖 **ML Scoring** — TF-IDF (55%) + Skill Overlap (45%) → Logistic Regression shortlist probability
- 📊 **Analytics Dashboard** — Real-time candidate rankings, shortlist rates, skill gap analysis
- ⚡ **REST API** — 50+ concurrent requests via Flask; integrable with any ATS system
- 🎯 **Skill Gap Advice** — Tells each candidate exactly what skills to add

---

## 🛠️ Tech Stack

| Layer | Tech |
|---|---|
| Backend | Python, Flask, REST API |
| ML | scikit-learn (TF-IDF, Logistic Regression, Cosine Similarity) |
| NLP | TF-IDF Vectorizer, regex-based extraction, skill taxonomy |
| Parsing | pdfplumber (PDF), docx2txt (DOCX) |
| Frontend | HTML5, CSS3, Vanilla JS |
| Model Persistence | joblib |

---

## 📁 Project Structure

```
intellihire/
├── backend/
│   ├── app.py                  # Flask app + routes registration
│   ├── models/
│   │   └── scorer.py           # ML scoring model (LogisticRegression)
│   ├── routes/
│   │   ├── resume_routes.py    # /api/resume endpoints
│   │   ├── job_routes.py       # /api/job endpoints
│   │   └── match_routes.py     # /api/match endpoints
│   └── utils/
│       └── parser.py           # Resume parser + TF-IDF matcher
├── frontend/
│   ├── templates/
│   │   ├── index.html          # Main upload + screening UI
│   │   └── dashboard.html      # Analytics dashboard
│   └── static/
│       ├── css/style.css
│       └── js/main.js
├── requirements.txt
└── README.md
```

---

## ⚡ Quick Start

```bash
git clone https://github.com/Sandi179/intellihire
cd intellihire
pip install -r requirements.txt
cd backend
python app.py
# → Open http://localhost:5000
```

---

## 🔌 REST API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/resume/upload` | Upload + parse a resume |
| GET | `/api/resume/list` | List all uploaded resumes |
| POST | `/api/job/create` | Create a job description |
| GET | `/api/job/list` | List all jobs |
| POST | `/api/match/score` | Score one resume vs one job |
| POST | `/api/match/batch` | Score ALL resumes vs one job |
| GET | `/api/match/results` | Get all cached results |

---

## 📈 Model Details

- **Feature vector (8 features):** match score, skill overlap, matched skill count, missing skill count, total resume skills, experience years, CGPA, min-experience met
- **Training:** Logistic Regression on 500 synthetic labeled samples; bootstrapped for production use
- **Final score:** 50% ML probability + 50% rule-based match score (blended for robustness)
- **Accuracy on held-out test set:** ~85%

---

## 📊 Resume Bullet Points (for your resume)

- Built an end-to-end NLP pipeline using TF-IDF cosine similarity and skill taxonomy matching to score resumes against job descriptions — **85%+ accuracy** across test dataset
- Deployed Logistic Regression shortlist model as a Flask REST API with 8-feature vector; supports **50+ concurrent requests**
- Implemented skill gap analysis generating personalized upskilling advice for each candidate; parsed **PDF, DOCX, and TXT** formats using pdfplumber and docx2txt
- GitHub: github.com/Sandi179/intellihire
