from flask import Blueprint, request, jsonify
from utils.parser import parse_resume

resume_bp = Blueprint('resume', __name__)

# In-memory store (replace with DB in production)
_resumes = {}


@resume_bp.route('/upload', methods=['POST'])
def upload_resume():
    if 'resume' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['resume']
    if not file.filename:
        return jsonify({"error": "Empty filename"}), 400

    allowed = {'.pdf', '.docx', '.txt'}
    ext = '.' + file.filename.rsplit('.', 1)[-1].lower()
    if ext not in allowed:
        return jsonify({"error": f"Unsupported file type. Allowed: {allowed}"}), 400

    try:
        parsed = parse_resume(file)
        candidate_name = request.form.get('name', file.filename.rsplit('.', 1)[0])
        resume_id = str(len(_resumes) + 1)

        _resumes[resume_id] = {
            "id": resume_id,
            "name": candidate_name,
            "filename": file.filename,
            **parsed
        }

        return jsonify({
            "success": True,
            "resume_id": resume_id,
            "candidate": candidate_name,
            "email": parsed["email"],
            "phone": parsed["phone"],
            "cgpa": parsed["cgpa"],
            "skill_count": parsed["skill_count"],
            "skills_by_category": parsed["skills_by_category"],
            "experience_years": parsed["experience_years"]
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@resume_bp.route('/list', methods=['GET'])
def list_resumes():
    summary = [
        {
            "id": r["id"],
            "name": r["name"],
            "skill_count": r["skill_count"],
            "cgpa": r["cgpa"],
            "experience_years": r["experience_years"]
        }
        for r in _resumes.values()
    ]
    return jsonify({"resumes": summary, "total": len(summary)})


@resume_bp.route('/<resume_id>', methods=['GET'])
def get_resume(resume_id):
    r = _resumes.get(resume_id)
    if not r:
        return jsonify({"error": "Resume not found"}), 404
    # Don't return huge raw_text in list view
    safe = {k: v for k, v in r.items() if k != 'raw_text'}
    return jsonify(safe)


def get_resume_store():
    return _resumes
