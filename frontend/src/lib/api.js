/**
 * REST API Client — centralized module for all backend API calls.
 * Uses VITE_API_BASE_URL from environment or defaults to http://localhost:8000.
 */

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

async function handleResponse(response) {
  if (!response.ok) {
    let errorDetail = 'API call failed';
    try {
      const errorJson = await response.json();
      errorDetail = errorJson.detail || errorJson.error || JSON.stringify(errorJson);
    } catch (_) {
      errorDetail = response.statusText || `${response.status}`;
    }
    throw new Error(errorDetail);
  }
  return response.json();
}

/**
 * Starts a new generation job.
 * @param {FormData} formData
 * @returns {Promise<object>} { job_id, status, created_at }
 */
export async function generateJob(formData) {
  const response = await fetch(`${API_BASE}/generate`, {
    method: 'POST',
    body: formData,
  });
  return handleResponse(response);
}

/**
 * Lists all jobs with status and cost.
 * @returns {Promise<object>} { jobs: Job[] }
 */
export async function getJobs() {
  const response = await fetch(`${API_BASE}/jobs`);
  return handleResponse(response);
}

/**
 * Get full job details.
 * @param {string} jobId
 * @returns {Promise<object>} Job
 */
export async function getJob(jobId) {
  const response = await fetch(`${API_BASE}/jobs/${jobId}`);
  return handleResponse(response);
}

/**
 * Get all file contents for the editor.
 * @param {string} jobId
 * @returns {Promise<object>} { files: Record<string, string> }
 */
export async function getJobFiles(jobId) {
  const response = await fetch(`${API_BASE}/jobs/${jobId}/files`);
  return handleResponse(response);
}

/**
 * Process user edits: compute diff, embed in Vector DB, save locally.
 * @param {string} jobId
 * @param {Record<string, string>} editedFiles
 * @returns {Promise<object>} { status, improvement_summary, diff_tokens }
 */
export async function saveToModel(jobId, editedFiles) {
  const response = await fetch(`${API_BASE}/jobs/${jobId}/save-to-model`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ edited_files: editedFiles }),
  });
  return handleResponse(response);
}

/**
 * Uploads a user-edited ZIP.
 * @param {string} jobId
 * @param {File} zipFile
 * @returns {Promise<object>}
 */
export async function uploadZip(jobId, zipFile) {
  const formData = new FormData();
  formData.append('zip_file', zipFile);
  const response = await fetch(`${API_BASE}/jobs/${jobId}/upload`, {
    method: 'POST',
    body: formData,
  });
  return handleResponse(response);
}

/**
 * Get step-by-step cost breakdown for one specific job.
 * @param {string} jobId
 * @returns {Promise<object>} CostBreakdown
 */
export async function getJobCost(jobId) {
  const response = await fetch(`${API_BASE}/jobs/${jobId}/cost`);
  return handleResponse(response);
}

/**
 * Get all-time cost summary.
 * @returns {Promise<object>} CostSummary
 */
export async function getCostSummary() {
  const response = await fetch(`${API_BASE}/cost/summary`);
  return handleResponse(response);
}

/**
 * Delete a job and all associated files.
 * @param {string} jobId
 * @returns {Promise<object>} { deleted: true, job_id }
 */
export async function deleteJob(jobId) {
  const response = await fetch(`${API_BASE}/jobs/${jobId}`, {
    method: 'DELETE',
  });
  return handleResponse(response);
}

/**
 * Sends a message to the AI Chat Assistant to update workspace code files.
 * @param {string} jobId
 * @param {string} instruction
 * @param {Record<string, string>} files
 * @param {string} activeFile
 * @returns {Promise<object>} { files, message }
 */
export async function sendChatMessage(jobId, instruction, files, activeFile) {
  const response = await fetch(`${API_BASE}/jobs/${jobId}/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ instruction, files, active_file: activeFile }),
  });
  return handleResponse(response);
}

/**
 * Fetches the assistant chat history for a job workspace session.
 * @param {string} jobId
 * @returns {Promise<object>} { history: Array }
 */
export async function getChatHistory(jobId) {
  const response = await fetch(`${API_BASE}/jobs/${jobId}/chat`);
  return handleResponse(response);
}
