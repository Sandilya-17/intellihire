from flask import Blueprint, request, jsonify
from utils.parser import match_resume_to_jd
from models.scorer import score_candidate
from routes.resume_routes import get_resume_store
from routes.job_routes import get_job_store

match_bp = Blueprint('match', __name__)

_results = {}  # Cache match results


@match_bp.route('/score', methods=['POST'])
def score():
    """Score a single resume against a job description."""
    data = request.get_json()
    resume_id = str(data.get("resume_id", ""))
    job_id = str(data.get("job_id", ""))

    resumes = get_resume_store()
    jobs = get_job_store()

    if resume_id not in resumes:
        return jsonify({"error": "Resume not found"}), 404
    if job_id not in jobs:
        return jsonify({"error": "Job not found"}), 404

    resume = resumes[resume_id]
    job = jobs[job_id]

    match_data = match_resume_to_jd(resume["raw_text"], job["description"])
    score_data = score_candidate(match_data, resume, job)

    result = {
        "resume_id": resume_id,
        "job_id": job_id,
        "candidate_name": resume["name"],
        "job_title": job["title"],
        **match_data,
        **score_data
    }

    key = f"{resume_id}_{job_id}"
    _results[key] = result
    return jsonify(result)


@match_bp.route('/batch', methods=['POST'])
def batch_score():
    """Score ALL uploaded resumes against a single job."""
    data = request.get_json()
    job_id = str(data.get("job_id", ""))

    resumes = get_resume_store()
    jobs = get_job_store()

    if job_id not in jobs:
        return jsonify({"error": "Job not found"}), 404

    job = jobs[job_id]
    results = []

    for resume_id, resume in resumes.items():
        match_data = match_resume_to_jd(resume["raw_text"], job["description"])
        score_data = score_candidate(match_data, resume, job)
        results.append({
            "resume_id": resume_id,
            "candidate_name": resume["name"],
            "job_title": job["title"],
            **match_data,
            **score_data
        })

    # Sort by shortlist_score descending
    results.sort(key=lambda x: x["shortlist_score"], reverse=True)

    # Add rank
    for i, r in enumerate(results, 1):
        r["rank"] = i

    return jsonify({
        "job_title": job["title"],
        "total_candidates": len(results),
        "shortlisted": sum(1 for r in results if r["recommended"]),
        "results": results
    })


@match_bp.route('/results', methods=['GET'])
def get_results():
    return jsonify({"results": list(_results.values())})
