/**
 * AI Resume Ranker - Main JavaScript
 * Handles file uploads, API calls, and results rendering
 */

// State management
let state = {
    sessionId: null,
    uploadedFiles: [],
    reportId: null
};

// DOM Elements
const elements = {
    uploadZone: document.getElementById('uploadZone'),
    fileInput: document.getElementById('fileInput'),
    uploadedFiles: document.getElementById('uploadedFiles'),
    jobTitle: document.getElementById('jobTitle'),
    jobDescription: document.getElementById('jobDescription'),
    rankBtn: document.getElementById('rankBtn'),
    resultsSection: document.getElementById('resultsSection'),
    resultsSummary: document.getElementById('resultsSummary'),
    rankingsList: document.getElementById('rankingsList'),
    downloadPdfBtn: document.getElementById('downloadPdfBtn'),
    downloadCsvBtn: document.getElementById('downloadCsvBtn'),
    clearBtn: document.getElementById('clearBtn'),
    loadingOverlay: document.getElementById('loadingOverlay'),
    toastContainer: document.getElementById('toastContainer')
};

// Initialize
document.addEventListener('DOMContentLoaded', init);

function init() {
    setupUploadZone();
    setupFormHandlers();
    setupDownloadHandlers();
}

// ==================== Upload Handling ====================

function setupUploadZone() {
    const { uploadZone, fileInput } = elements;

    // Click to browse
    uploadZone.addEventListener('click', () => fileInput.click());

    // File input change
    fileInput.addEventListener('change', handleFileSelect);

    // Drag and drop
    uploadZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadZone.classList.add('dragover');
    });

    uploadZone.addEventListener('dragleave', () => {
        uploadZone.classList.remove('dragover');
    });

    uploadZone.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadZone.classList.remove('dragover');
        const files = Array.from(e.dataTransfer.files);
        uploadFiles(files);
    });
}

function handleFileSelect(e) {
    const files = Array.from(e.target.files);
    uploadFiles(files);
    e.target.value = ''; // Reset input
}

async function uploadFiles(files) {
    if (files.length === 0) return;

    const formData = new FormData();
    files.forEach(file => formData.append('files', file));

    showLoading('Uploading resumes...');

    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.success) {
            state.sessionId = data.session_id;
            state.uploadedFiles = data.files;
            renderUploadedFiles();
            showToast(`${data.uploaded} resume(s) uploaded successfully`, 'success');
            updateRankButton();
            elements.clearBtn.style.display = 'flex';
        } else {
            showToast(data.error || 'Upload failed', 'error');
        }

        if (data.errors && data.errors.length > 0) {
            data.errors.forEach(err => showToast(err, 'warning'));
        }
    } catch (error) {
        showToast('Upload failed. Please try again.', 'error');
        console.error('Upload error:', error);
    } finally {
        hideLoading();
    }
}

function renderUploadedFiles() {
    const { uploadedFiles } = elements;

    uploadedFiles.innerHTML = state.uploadedFiles.map((filename, index) => `
        <div class="file-item" data-index="${index}">
            <div class="file-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                    <polyline points="14 2 14 8 20 8"></polyline>
                </svg>
            </div>
            <div class="file-info">
                <div class="file-name">${escapeHtml(filename)}</div>
                <div class="file-status">Ready for analysis</div>
            </div>
        </div>
    `).join('');
}

// ==================== Form Handling ====================

function setupFormHandlers() {
    const { jobDescription, jobTitle, rankBtn, clearBtn } = elements;

    // Enable/disable rank button based on inputs
    jobDescription.addEventListener('input', updateRankButton);
    jobTitle.addEventListener('input', updateRankButton);

    // Rank button click
    rankBtn.addEventListener('click', rankResumes);

    // Clear button
    clearBtn.addEventListener('click', clearSession);
}

function updateRankButton() {
    const { rankBtn, jobDescription } = elements;
    const hasFiles = state.uploadedFiles.length > 0;
    const hasDescription = jobDescription.value.trim().length >= 50;
    rankBtn.disabled = !(hasFiles && hasDescription);
}

async function rankResumes() {
    const { jobTitle, jobDescription } = elements;

    if (!state.sessionId) {
        showToast('Please upload resumes first', 'warning');
        return;
    }

    const description = jobDescription.value.trim();
    if (description.length < 50) {
        showToast('Please provide a more detailed job description (min 50 characters)', 'warning');
        return;
    }

    showLoading('Analyzing resumes with AI...');

    try {
        const response = await fetch('/api/rank', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: state.sessionId,
                job_description: description,
                job_title: jobTitle.value.trim() || 'Job Position'
            })
        });

        const data = await response.json();

        if (data.success) {
            state.reportId = data.report_id;
            renderResults(data.rankings);
            showToast(`Ranked ${data.total_resumes} candidates`, 'success');
        } else {
            showToast(data.error || 'Ranking failed', 'error');
        }
    } catch (error) {
        showToast('Ranking failed. Please try again.', 'error');
        console.error('Ranking error:', error);
    } finally {
        hideLoading();
    }
}

function renderResults(rankings) {
    const { resultsSection, resultsSummary, rankingsList } = elements;

    // Show results section
    resultsSection.style.display = 'block';
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });

    // Update summary
    const avgScore = rankings.reduce((sum, r) => sum + r.overall_score, 0) / rankings.length;
    resultsSummary.textContent = `${rankings.length} candidates ranked • Average score: ${avgScore.toFixed(1)}%`;

    // Render ranking cards
    rankingsList.innerHTML = rankings.map((result, index) => {
        const rankBadgeClass = index === 0 ? 'gold' : index === 1 ? 'silver' : index === 2 ? 'bronze' : '';
        const isTop = index === 0;

        return `
            <div class="ranking-card ${isTop ? 'top-candidate' : ''}">
                <div class="ranking-header">
                    <div class="rank-badge ${rankBadgeClass}">${result.rank}</div>
                    <div class="candidate-info">
                        <div class="candidate-name">${escapeHtml(result.filename)}</div>
                        <div class="candidate-score">${result.experience_years} years experience</div>
                    </div>
                    <div class="score-display">
                        <div class="score-value">${result.overall_score}%</div>
                        <div class="score-label">Match Score</div>
                    </div>
                </div>
                <div class="ranking-details">
                    <div class="detail-item">
                        <div class="detail-label">Content Similarity</div>
                        <div class="detail-value">${result.similarity_score}%</div>
                    </div>
                    <div class="detail-item">
                        <div class="detail-label">Keyword Match</div>
                        <div class="detail-value">${result.keyword_score}%</div>
                    </div>
                    <div class="detail-item">
                        <div class="detail-label">Skills Match</div>
                        <div class="detail-value">${result.skill_score}%</div>
                    </div>
                </div>
                ${result.matching_skills.length > 0 ? `
                    <div class="skills-section">
                        <div class="skills-label">Matching Skills</div>
                        <div class="skills-list">
                            ${result.matching_skills.slice(0, 8).map(skill =>
            `<span class="skill-tag matched">${escapeHtml(skill)}</span>`
        ).join('')}
                        </div>
                    </div>
                ` : ''}
                ${result.skills_found.length > result.matching_skills.length ? `
                    <div class="skills-section">
                        <div class="skills-label">Other Skills</div>
                        <div class="skills-list">
                            ${result.skills_found
                    .filter(s => !result.matching_skills.includes(s))
                    .slice(0, 6)
                    .map(skill => `<span class="skill-tag">${escapeHtml(skill)}</span>`)
                    .join('')}
                        </div>
                    </div>
                ` : ''}
            </div>
        `;
    }).join('');
}

// ==================== Download Handling ====================

function setupDownloadHandlers() {
    elements.downloadPdfBtn.addEventListener('click', () => downloadReport('pdf'));
    elements.downloadCsvBtn.addEventListener('click', () => downloadReport('csv'));
}

function downloadReport(type) {
    if (!state.reportId) {
        showToast('No report available', 'warning');
        return;
    }

    window.location.href = `/api/download/${state.reportId}/${type}`;
    showToast(`Downloading ${type.toUpperCase()} report...`, 'info');
}

// ==================== Session Management ====================

async function clearSession() {
    if (state.sessionId) {
        try {
            await fetch(`/api/clear/${state.sessionId}`, { method: 'DELETE' });
        } catch (error) {
            console.error('Clear error:', error);
        }
    }

    // Reset state
    state = { sessionId: null, uploadedFiles: [], reportId: null };

    // Reset UI
    elements.uploadedFiles.innerHTML = '';
    elements.jobTitle.value = '';
    elements.jobDescription.value = '';
    elements.resultsSection.style.display = 'none';
    elements.rankingsList.innerHTML = '';
    elements.clearBtn.style.display = 'none';
    updateRankButton();

    showToast('Session cleared', 'info');
}

// ==================== UI Utilities ====================

function showLoading(message = 'Loading...') {
    const overlay = elements.loadingOverlay;
    overlay.querySelector('.loading-text').textContent = message;
    overlay.classList.add('active');
}

function hideLoading() {
    elements.loadingOverlay.classList.remove('active');
}

function showToast(message, type = 'info') {
    const icons = {
        success: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg>',
        error: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line></svg>',
        warning: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>',
        info: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg>'
    };

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <div class="toast-icon">${icons[type]}</div>
        <div class="toast-message">${escapeHtml(message)}</div>
    `;

    elements.toastContainer.appendChild(toast);

    // Auto remove after 4 seconds
    setTimeout(() => {
        toast.classList.add('toast-out');
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
