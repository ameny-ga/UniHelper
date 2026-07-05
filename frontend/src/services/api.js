/**
 * UniHelp — API Service Layer
 * 
 * Centralizes all HTTP calls to the FastAPI backend.
 * Uses fetch() instead of axios to keep dependencies minimal.
 * 
 * WHY a service layer?
 *   Components should not contain HTTP logic directly.
 *   This layer handles base URL, headers, error parsing,
 *   and provides a clean async interface to the backend.
 */

const API_BASE = '/api';

/**
 * Generic fetch wrapper with error handling.
 * @param {string} endpoint - API path (e.g., '/chat')
 * @param {object} options - fetch options (method, body, etc.)
 * @returns {Promise<object>} - parsed JSON response
 * @throws {Error} - with server error message
 */
async function request(endpoint, options = {}) {
    const url = `${API_BASE}${endpoint}`;

    const config = {
        headers: {
            'Content-Type': 'application/json',
        },
        ...options,
    };

    const response = await fetch(url, config);

    if (!response.ok) {
        let errorMessage = `HTTP ${response.status}`;
        try {
            const errorData = await response.json();
            errorMessage = errorData.detail || errorMessage;
        } catch {
            // Response wasn't JSON — use status text
            errorMessage = response.statusText || errorMessage;
        }
        throw new Error(errorMessage);
    }

    return response.json();
}

// ── Chat API ───────────────────────────────────────────────────

/**
 * Send a question to the RAG pipeline.
 * @param {string} query - student's question
 * @param {number} [topK] - number of chunks to retrieve
 * @returns {Promise<{answer: string, sources: Array, query: string}>}
 */
export async function sendChatMessage(query, topK = null) {
    const body = { query };
    if (topK) body.top_k = topK;

    return request('/chat/', {
        method: 'POST',
        body: JSON.stringify(body),
    });
}

// ── Documents API ──────────────────────────────────────────────

/**
 * Upload a document file for indexing.
 * @param {File} file - the file to upload
 * @returns {Promise<{filename: string, chunks_created: number, message: string}>}
 */
export async function uploadDocument(file) {
    const formData = new FormData();
    formData.append('file', file);

    // Don't set Content-Type — browser sets it with boundary for multipart
    const response = await fetch(`${API_BASE}/documents/upload`, {
        method: 'POST',
        body: formData,
    });

    if (!response.ok) {
        let errorMessage = `HTTP ${response.status}`;
        try {
            const errorData = await response.json();
            errorMessage = errorData.detail || errorMessage;
        } catch {
            errorMessage = response.statusText || errorMessage;
        }
        throw new Error(errorMessage);
    }

    return response.json();
}

/**
 * List all uploaded documents.
 * @returns {Promise<Array<{filename: string, size_bytes: number}>>}
 */
export async function listDocuments() {
    return request('/documents/list');
}

/**
 * Get vector store statistics.
 * @returns {Promise<{total_chunks: number, total_documents: number, documents: Array}>}
 */
export async function getDocumentStats() {
    return request('/documents/stats');
}

/**
 * Reindex all uploaded documents.
 * @returns {Promise<{message: string, total_chunks: number}>}
 */
export async function reindexDocuments() {
    return request('/documents/reindex', { method: 'POST' });
}

/**
 * Delete a document by filename.
 * @param {string} filename
 * @returns {Promise<{message: string}>}
 */
export async function deleteDocument(filename) {
    return request(`/documents/${encodeURIComponent(filename)}`, {
        method: 'DELETE',
    });
}

// ── Email API ──────────────────────────────────────────────────

/**
 * Generate a formal administrative email.
 * @param {object} emailData - student info and request details
 * @returns {Promise<{email: string, request_type: string, subject: string}>}
 */
export async function generateEmail(emailData) {
    return request('/email/generate', {
        method: 'POST',
        body: JSON.stringify(emailData),
    });
}

// ── Health Check ───────────────────────────────────────────────

/**
 * Check backend health status.
 * @returns {Promise<object>}
 */
export async function checkHealth() {
    const response = await fetch('/health');
    return response.json();
}
