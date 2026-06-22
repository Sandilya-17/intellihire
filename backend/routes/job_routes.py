from flask import Blueprint, request, jsonify

job_bp = Blueprint('job', __name__)

_jobs = {}


@job_bp.route('/create', methods=['POST'])
def create_job():
    data = request.get_json()
    required = ['title', 'description']
    for field in required:
        if field not in data:
            return jsonify({"error": f"Missing field: {field}"}), 400

    job_id = str(len(_jobs) + 1)
    _jobs[job_id] = {
        "id": job_id,
        "title": data["title"],
        "description": data["description"],
        "min_cgpa": data.get("min_cgpa", 6.0),
        "min_experience": data.get("min_experience", 0),
        "required_skills": data.get("required_skills", [])
    }
    return jsonify({"success": True, "job_id": job_id, "title": data["title"]})


@job_bp.route('/list', methods=['GET'])
def list_jobs():
    return jsonify({"jobs": list(_jobs.values()), "total": len(_jobs)})


@job_bp.route('/<job_id>', methods=['GET'])
def get_job(job_id):
    j = _jobs.get(job_id)
    if not j:
        return jsonify({"error": "Job not found"}), 404
    return jsonify(j)


def get_job_store():
    return _jobs
