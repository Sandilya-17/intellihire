/* IntelliHire — main.js */

let currentJobId = null;
let uploadedResumes = [];
let selectedFile = null;

// ── Job Description ──────────────────────────────────────────
async function createJob() {
  const title = document.getElementById('jobTitle').value.trim();
  const desc  = document.getElementById('jobDesc').value.trim();
  const minCgpa = parseFloat(document.getElementById('minCgpa').value) || 6.0;
  const minExp  = parseFloat(document.getElementById('minExp').value) || 0;
  const statusEl = document.getElementById('jobStatus');

  if (!title || !desc) {
    setStatus(statusEl, '⚠️ Please fill in both title and description.', 'error');
    return;
  }

  setStatus(statusEl, '<span class="spinner"></span> Saving...', '');
  try {
    const res = await fetch('/api/job/create', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title, description: desc, min_cgpa: minCgpa, min_experience: minExp })
    });
    const data = await res.json();
    if (data.success) {
      currentJobId = data.job_id;
      setStatus(statusEl, `✅ Job saved! ID: ${data.job_id}`, 'success');
      checkMatchReady();
    } else {
      setStatus(statusEl, `❌ ${data.error}`, 'error');
    }
  } catch (e) {
    setStatus(statusEl, '❌ Network error', 'error');
  }
}

// ── Resume Upload ────────────────────────────────────────────
function handleFileSelect(event) {
  const file = event.target.files[0];
  if (!file) return;
  selectedFile = file;

  const preview = document.getElementById('filePreview');
  const size = (file.size / 1024).toFixed(1);
  preview.innerHTML = `📎 ${file.name} <span style="color:var(--muted)">(${size} KB)</span>`;

  document.getElementById('uploadBtn').disabled = false;

  // Drag zone visual feedback
  const dz = document.getElementById('dropZone');
  dz.classList.add('active');
}

// Drag & drop
const dropZone = document.getElementById('dropZone');
dropZone.addEventListener('dragover', e => { e.preventDefault(); dropZone.classList.add('active'); });
dropZone.addEventListener('dragleave', () => dropZone.classList.remove('active'));
dropZone.addEventListener('drop', e => {
  e.preventDefault();
  dropZone.classList.remove('active');
  const file = e.dataTransfer.files[0];
  if (file) {
    selectedFile = file;
    document.getElementById('filePreview').innerHTML = `📎 ${file.name}`;
    document.getElementById('uploadBtn').disabled = false;
  }
});

async function uploadResume() {
  if (!selectedFile) return;

  const name = document.getElementById('candidateName').value.trim() || selectedFile.name.replace(/\.[^.]+$/, '');
  const statusEl = document.getElementById('uploadStatus');
  const btn = document.getElementById('uploadBtn');

  setStatus(statusEl, '<span class="spinner"></span> Parsing resume...', '');
  btn.disabled = true;

  const formData = new FormData();
  formData.append('resume', selectedFile);
  formData.append('name', name);

  try {
    const res = await fetch('/api/resume/upload', { method: 'POST', body: formData });
    const data = await res.json();

    if (data.success) {
      uploadedResumes.push(data);
      setStatus(statusEl, `✅ ${data.candidate} uploaded — ${data.skill_count} skills found`, 'success');
      renderUploadedList();
      resetUploadForm();
      checkMatchReady();
    } else {
      setStatus(statusEl, `❌ ${data.error}`, 'error');
      btn.disabled = false;
    }
  } catch (e) {
    setStatus(statusEl, '❌ Upload failed', 'error');
    btn.disabled = false;
  }
}

function resetUploadForm() {
  selectedFile = null;
  document.getElementById('candidateName').value = '';
  document.getElementById('filePreview').innerHTML = '';
  document.getElementById('resumeFile').value = '';
  document.getElementById('dropZone').classList.remove('active');
  document.getElementById('uploadBtn').disabled = true;
}

function renderUploadedList() {
  const container = document.getElementById('uploadedList');
  if (!uploadedResumes.length) { container.innerHTML = ''; return; }

  container.innerHTML = '<div style="font-size:13px;color:var(--muted);margin-bottom:8px;">Uploaded Resumes</div>' +
    uploadedResumes.map(r => `
      <div class="uploaded-item">
        <div>
          <div class="name">${r.candidate}</div>
          <div class="meta">${r.email || 'No email'} · CGPA: ${r.cgpa || 'N/A'} · ${r.experience_years}y exp</div>
        </div>
        <span class="badge-skills">${r.skill_count} skills</span>
      </div>
    `).join('');
}

// ── Match ────────────────────────────────────────────────────
function checkMatchReady() {
  const section = document.getElementById('matchSection');
  if (currentJobId && uploadedResumes.length > 0) {
    section.style.display = 'block';
  }
}

async function batchMatch() {
  const statusEl = document.getElementById('matchStatus');
  setStatus(statusEl, '<span class="spinner"></span> Screening candidates...', '');

  try {
    const res = await fetch('/api/match/batch', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ job_id: currentJobId })
    });
    const data = await res.json();

    if (data.results) {
      setStatus(statusEl, `✅ Done! ${data.total_candidates} screened, ${data.shortlisted} shortlisted.`, 'success');
      renderResults(data);
    } else {
      setStatus(statusEl, `❌ ${data.error}`, 'error');
    }
  } catch (e) {
    setStatus(statusEl, '❌ Screening failed', 'error');
  }
}

// ── Results Rendering ────────────────────────────────────────
function renderResults(data) {
  const section = document.getElementById('resultsSection');
  section.style.display = 'block';

  // Summary
  const avgScore = data.results.length
    ? (data.results.reduce((s, r) => s + r.shortlist_score, 0) / data.results.length).toFixed(1)
    : 0;

  document.getElementById('resultsSummary').innerHTML = `
    <div class="summary-card"><div class="num">${data.total_candidates}</div><div class="label">Total Candidates</div></div>
    <div class="summary-card"><div class="num" style="color:var(--green)">${data.shortlisted}</div><div class="label">Shortlisted</div></div>
    <div class="summary-card"><div class="num" style="color:var(--red)">${data.total_candidates - data.shortlisted}</div><div class="label">Not Shortlisted</div></div>
    <div class="summary-card"><div class="num" style="color:var(--accent)">${avgScore}%</div><div class="label">Avg Match Score</div></div>
  `;

  // Result cards
  document.getElementById('resultsGrid').innerHTML = data.results.map(r => {
    const scoreColor = r.shortlist_score >= 75 ? 'green' : r.shortlist_score >= 50 ? 'yellow' : 'red';

    const matchedPills = r.matched_skills.slice(0, 6).map(s =>
      `<span class="pill matched">${s}</span>`).join('');
    const missingPills = r.missing_skills.slice(0, 4).map(s =>
      `<span class="pill missing">- ${s}</span>`).join('');

    const gapAdvice = (r.skill_gap_advice || []).slice(0, 3).map(a =>
      `<p>💡 ${a}</p>`).join('');

    return `
      <div class="result-card ${r.recommended ? 'shortlisted' : 'not-shortlisted'}">
        <div class="rank-circle">#${r.rank}</div>

        <div class="result-main">
          <div class="result-name">${r.candidate_name}</div>
          <div class="result-job">${r.job_title}</div>
          <div class="result-metrics">
            <div class="metric"><span class="val ${scoreColor}">${r.match_score}%</span><span class="key">Match Score</span></div>
            <div class="metric"><span class="val blue">${r.matched_count}</span><span class="key">Skills Matched</span></div>
            <div class="metric"><span class="val yellow">${r.missing_count}</span><span class="key">Skills Missing</span></div>
            <div class="metric"><span class="val">${r.tfidf_score}%</span><span class="key">TF-IDF Score</span></div>
          </div>
          <div class="skill-pills">
            ${matchedPills}
            ${missingPills}
          </div>
          ${gapAdvice ? `<div class="gap-advice">${gapAdvice}</div>` : ''}
        </div>

        <div class="result-score-col">
          <div class="big-score ${scoreColor}">${r.shortlist_score}%</div>
          <div class="tier-tag">${r.tier}</div>
          <span class="rec-badge ${r.recommended ? 'yes' : 'no'}">
            ${r.recommended ? '✓ Shortlisted' : '✗ Rejected'}
          </span>
        </div>
      </div>
    `;
  }).join('');

  section.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ── Utility ──────────────────────────────────────────────────
function setStatus(el, msg, type) {
  el.innerHTML = msg;
  el.className = `status-msg${type ? ' ' + type : ''}`;
}
