from flask import Flask
from flask_cors import CORS
from routes.resume_routes import resume_bp
from routes.job_routes import job_bp
from routes.match_routes import match_bp

app = Flask(__name__, template_folder='../frontend/templates',
            static_folder='../frontend/static')
app.secret_key = 'intellihire-secret-2025'
CORS(app)

app.register_blueprint(resume_bp, url_prefix='/api/resume')
app.register_blueprint(job_bp,    url_prefix='/api/job')
app.register_blueprint(match_bp,  url_prefix='/api/match')

# Serve frontend
from flask import render_template
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
