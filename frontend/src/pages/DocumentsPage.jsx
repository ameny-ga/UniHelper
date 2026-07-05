/**
 * UniHelp — Documents Page
 * 
 * Manage university documents:
 *   - Upload PDF, DOCX, TXT files
 *   - View list of indexed documents
 *   - See vector store statistics
 *   - Re-index all documents
 *   - Delete individual documents
 * 
 * The upload triggers the full RAG pipeline:
 *   File → Parse → Chunk → Embed (API call) → Store in FAISS
 */

import { useState, useEffect, useRef } from 'react'
import {
    uploadDocument,
    listDocuments,
    getDocumentStats,
    reindexDocuments,
    deleteDocument,
} from '../services/api.js'

// Map file extensions to display properties
const EXT_MAP = {
    '.pdf': { icon: '📕', className: 'pdf' },
    '.docx': { icon: '📘', className: 'docx' },
    '.txt': { icon: '📗', className: 'txt' },
}

/**
 * Format bytes to human-readable size string.
 * @param {number} bytes
 * @returns {string} e.g. "1.5 MB"
 */
function formatSize(bytes) {
    if (bytes < 1024) return `${bytes} B`
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

export default function DocumentsPage() {
    const [documents, setDocuments] = useState([])
    const [stats, setStats] = useState(null)
    const [uploading, setUploading] = useState(false)
    const [reindexing, setReindexing] = useState(false)
    const [toast, setToast] = useState(null)
    const [dragover, setDragover] = useState(false)
    const fileInputRef = useRef(null)

    // Load documents and stats on mount
    useEffect(() => {
        loadData()
    }, [])

    // Auto-hide toast after 4 seconds
    useEffect(() => {
        if (toast) {
            const timer = setTimeout(() => setToast(null), 4000)
            return () => clearTimeout(timer)
        }
    }, [toast])

    async function loadData() {
        try {
            const [docs, st] = await Promise.all([listDocuments(), getDocumentStats()])
            setDocuments(docs)
            setStats(st)
        } catch (err) {
            showToast(`Erreur de chargement : ${err.message}`, 'error')
        }
    }

    function showToast(message, type = 'success') {
        setToast({ message, type })
    }

    /**
     * Handle file upload — triggers the full ingestion pipeline.
     * @param {File} file
     */
    async function handleUpload(file) {
        if (!file) return

        setUploading(true)
        try {
            const result = await uploadDocument(file)
            showToast(result.message)
            await loadData()
        } catch (err) {
            showToast(`Échec de l'upload : ${err.message}`, 'error')
        } finally {
            setUploading(false)
        }
    }

    async function handleReindex() {
        if (!confirm('Réindexer tous les documents ? Cela va recalculer tous les embeddings.')) return

        setReindexing(true)
        try {
            const result = await reindexDocuments()
            showToast(result.message)
            await loadData()
        } catch (err) {
            showToast(`Erreur de réindexation : ${err.message}`, 'error')
        } finally {
            setReindexing(false)
        }
    }

    async function handleDelete(filename) {
        if (!confirm(`Supprimer "${filename}" ? Le document sera retiré de l'index.`)) return

        try {
            const result = await deleteDocument(filename)
            showToast(result.message)
            await loadData()
        } catch (err) {
            showToast(`Erreur de suppression : ${err.message}`, 'error')
        }
    }

    // Drag & drop handlers
    function handleDragOver(e) {
        e.preventDefault()
        setDragover(true)
    }

    function handleDragLeave() {
        setDragover(false)
    }

    function handleDrop(e) {
        e.preventDefault()
        setDragover(false)
        const file = e.dataTransfer.files[0]
        if (file) handleUpload(file)
    }

    function getExtInfo(filename) {
        const ext = '.' + filename.split('.').pop().toLowerCase()
        return EXT_MAP[ext] || { icon: '📄', className: 'txt' }
    }

    return (
        <>
            <div className="page-header">
                <h2>📄 Gestion des Documents</h2>
                <p>Uploadez, indexez et gérez les documents universitaires officiels.</p>
            </div>

            <div className="page-body">
                {/* Stats */}
                {stats && (
                    <div className="stats-bar">
                        <div className="stat-item">
                            <div className="stat-value">{stats.total_documents}</div>
                            <div className="stat-label">Documents</div>
                        </div>
                        <div className="stat-item">
                            <div className="stat-value">{stats.total_chunks}</div>
                            <div className="stat-label">Chunks indexés</div>
                        </div>
                    </div>
                )}

                {/* Upload Zone */}
                <div
                    className={`upload-zone ${dragover ? 'dragover' : ''}`}
                    onClick={() => fileInputRef.current?.click()}
                    onDragOver={handleDragOver}
                    onDragLeave={handleDragLeave}
                    onDrop={handleDrop}
                    id="upload-zone"
                >
                    <span className="upload-icon">{uploading ? '⏳' : '📤'}</span>
                    {uploading ? (
                        <p>Indexation en cours...</p>
                    ) : (
                        <>
                            <p>
                                <span className="upload-label">Cliquez ou glissez</span> un fichier ici
                            </p>
                            <p>Formats supportés : PDF, DOCX, TXT</p>
                        </>
                    )}
                    <input
                        ref={fileInputRef}
                        type="file"
                        accept=".pdf,.docx,.txt"
                        style={{ display: 'none' }}
                        onChange={(e) => handleUpload(e.target.files[0])}
                    />
                </div>

                {/* Actions */}
                <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: 'var(--space-6)' }}>
                    <button
                        className="btn btn-secondary"
                        onClick={handleReindex}
                        disabled={reindexing}
                        id="reindex-button"
                    >
                        {reindexing ? '⏳ Réindexation...' : '🔄 Réindexer tout'}
                    </button>
                </div>

                {/* Documents Grid */}
                {documents.length > 0 ? (
                    <div className="documents-grid">
                        {documents.map((doc) => {
                            const ext = getExtInfo(doc.filename)
                            return (
                                <div key={doc.filename} className="doc-card">
                                    <div className={`doc-icon ${ext.className}`}>
                                        {ext.icon}
                                    </div>
                                    <div className="doc-info">
                                        <div className="doc-name" title={doc.filename}>{doc.filename}</div>
                                        <div className="doc-size">{formatSize(doc.size_bytes)}</div>
                                    </div>
                                    <div className="doc-actions">
                                        <button
                                            className="btn btn-danger btn-icon"
                                            onClick={() => handleDelete(doc.filename)}
                                            title="Supprimer"
                                            style={{ width: '32px', height: '32px', fontSize: '0.75rem' }}
                                        >
                                            🗑
                                        </button>
                                    </div>
                                </div>
                            )
                        })}
                    </div>
                ) : (
                    <div style={{ textAlign: 'center', color: 'var(--text-muted)', padding: '3rem' }}>
                        <p>Aucun document indexé. Commencez par uploader un fichier.</p>
                    </div>
                )}
            </div>

            {/* Toast Notification */}
            {toast && (
                <div className={`toast ${toast.type}`}>
                    {toast.message}
                </div>
            )}
        </>
    )
}
